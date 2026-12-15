"""Controladores del CRUD de sitios.

Su única tarea es: leer la petición, validar la entrada con el serializador,
pedir el trabajo al servicio y responder con el código HTTP adecuado.

SEGURIDAD: sin token válido, TODA la API responde 401 (IsAuthenticated). Con token válido,
solo se ven y modifican los sitios propios (filtro del repositorio + permiso EsPropietario).
"""
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.sitios.contenedor import construir_servicio_sitios
from apps.sitios.permisos import EsPropietario
from apps.sitios.serializers import FotoSerializer, SitioSerializer


class ControladorBaseSitios(GenericAPIView):
    """Elementos comunes a los controladores."""

    # Permisos: 1) IsAuthenticated exige un token JWT válido; 2) EsPropietario se consulta
    # por cada objeto concreto (has_object_permission). Se declaran aquí de forma explícita
    # para que se vea que la API es privada.
    permission_classes = [IsAuthenticated, EsPropietario]
    # Serializador usado para validar y para documentar la API en /api/docs/.
    serializer_class = SitioSerializer
    # Función que construye el servicio; las pruebas pueden reemplazarla.
    fabrica_servicio = staticmethod(construir_servicio_sitios)

    @property
    def servicio(self):
        """Entrega el servicio que ejecutará la operación."""
        return self.fabrica_servicio()

    def validar(self, parcial=False):
        """Revisa los datos enviados; si son incorrectos responde automáticamente con código 400."""
        serializador = self.get_serializer(data=self.request.data, partial=parcial)
        serializador.is_valid(raise_exception=True)
        return serializador.validated_data

    def obtener_sitio(self, sitio_id):
        """Busca el sitio del usuario y comprueba el permiso de dueño (capas 1 y 2)."""
        sitio = self.servicio.obtener(self.request.user, sitio_id)
        # Ejecuta EsPropietario.has_object_permission; si falla, DRF responde 403.
        self.check_object_permissions(self.request, sitio)
        return sitio


class ControladorColeccionSitios(ControladorBaseSitios):
    """Operaciones sobre el conjunto de sitios: listar (GET) y crear (POST)."""

    @extend_schema(
        parameters=[
            OpenApiParameter("search", OpenApiTypes.STR, description="Busca en nombre y descripción."),
            OpenApiParameter("categoria", OpenApiTypes.STR, description="iglesia, plaza, museo o mirador."),
            OpenApiParameter("page", OpenApiTypes.INT, description="Número de página (20 por página)."),
        ],
        operation_id="sitios_listar",
        tags=["Sitios"],
    )
    def get(self, request):
        """READ: devuelve una página de sitios del usuario con código 200.

        Formato: {"count": total, "next": url|null, "previous": url|null, "results": [...]}
        """
        sitios = self.servicio.listar(
            request.user,
            texto=request.query_params.get("search"),
            categoria=request.query_params.get("categoria"),
        )
        # paginate_queryset recorta la lista a la página pedida (?page=2).
        pagina = self.paginate_queryset(sitios)
        datos = self.get_serializer(pagina, many=True).data
        return self.get_paginated_response(datos)

    @extend_schema(tags=["Sitios"])
    def post(self, request):
        """CREATE: registra un sitio a nombre del usuario y responde con código 201."""
        sitio = self.servicio.crear(request.user, self.validar())
        return Response(self.get_serializer(sitio).data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["Sitios"])
class ControladorSitio(ControladorBaseSitios):
    """Operaciones sobre un sitio concreto, identificado por su id en la dirección."""

    def get(self, request, sitio_id):
        """READ: devuelve un sitio (200) o 404 si no existe o es de otro usuario."""
        return Response(self.get_serializer(self.obtener_sitio(sitio_id)).data)

    def put(self, request, sitio_id):
        """UPDATE completo: exige enviar todos los campos."""
        return self._actualizar(sitio_id, parcial=False)

    def patch(self, request, sitio_id):
        """UPDATE parcial: permite enviar solo los campos que cambian."""
        return self._actualizar(sitio_id, parcial=True)

    def delete(self, request, sitio_id):
        """DELETE: elimina el sitio y responde 204 (sin contenido)."""
        self.obtener_sitio(sitio_id)  # Comprueba existencia y dueño antes de borrar.
        self.servicio.eliminar(request.user, sitio_id)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def _actualizar(self, sitio_id, parcial):
        """Parte común de PUT y PATCH."""
        self.obtener_sitio(sitio_id)
        sitio = self.servicio.actualizar(self.request.user, sitio_id, self.validar(parcial))
        return Response(self.get_serializer(sitio).data)


@extend_schema(request={"multipart/form-data": FotoSerializer}, responses=SitioSerializer, tags=["Sitios"])
class ControladorFotoSitio(ControladorBaseSitios):
    """POST /api/sitios/<id>/foto/ -> sube la foto del sitio (multipart/form-data, campo "foto")."""

    serializer_class = FotoSerializer
    # Estos "parsers" permiten leer archivos enviados como formulario (no solo JSON).
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, sitio_id):
        # 1. Comprobar que el sitio existe y es del usuario ANTES de procesar el archivo.
        self.obtener_sitio(sitio_id)
        # 2. Validar la foto: imagen real, JPG/PNG, máximo 2 MB (si falla -> 400).
        archivo = self.validar()["foto"]
        # 3. Guardar y responder con el sitio actualizado (incluye la URL de la foto).
        sitio = self.servicio.subir_foto(request.user, sitio_id, archivo)
        # Se usa SitioSerializer para dibujar la respuesta (no el de la foto).
        return Response(SitioSerializer(sitio, context=self.get_serializer_context()).data)