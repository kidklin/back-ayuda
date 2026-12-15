"""Controladores de cuentas: registro, inicio de sesiÃ³n y renovaciÃ³n del token.

Los tres son PÃšBLICOS (no exigen token, porque quien llega aÃºn no tiene uno).
Por eso cada uno declara permission_classes = [AllowAny].
"""
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.cuentas.contenedor import construir_servicio_cuentas
from apps.cuentas.serializers import RegistroSerializer, UsuarioSerializer


class ControladorRegistro(GenericAPIView):
    """POST /api/auth/registro/ -> crea una cuenta y responde 201."""

    serializer_class = RegistroSerializer
    # Un registro es pÃºblico: se abre la puerta a propÃ³sito (la API es privada por defecto).
    permission_classes = [AllowAny]
    # authentication_classes vacÃ­o: si el cliente envÃ­a un token vencido, no debe fallar el registro.
    authentication_classes = []
    # LÃMITE DE INTENTOS: ScopedRateThrottle busca el "scope" en
    # REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]. Pasado el lÃ­mite responde 429.
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "registro"
    # FunciÃ³n que construye el servicio; las pruebas pueden reemplazarla.
    fabrica_servicio = staticmethod(construir_servicio_cuentas)

    @extend_schema(responses={201: UsuarioSerializer}, tags=["Cuentas"])
    def post(self, request):
        # 1. Validar la forma de los datos (si falla, DRF responde 400 solo).
        serializador = self.get_serializer(data=request.data)
        serializador.is_valid(raise_exception=True)
        # 2. Pedir al servicio que aplique las reglas de negocio y cree la cuenta.
        usuario = self.fabrica_servicio().registrar(**serializador.validated_data)
        # 3. Responder con los datos pÃºblicos del usuario (sin contraseÃ±a).
        return Response(UsuarioSerializer(usuario).data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["Cuentas"])
class ControladorLogin(TokenObtainPairView):
    """POST /api/auth/token/ -> con usuario y contraseÃ±a correctos devuelve {access, refresh}.

    access = token de vida corta (15 min): se envÃ­a en cada peticiÃ³n.
    refresh = token de vida larga (7 dÃ­as): solo sirve para pedir un access nuevo.
    """

    permission_classes = [AllowAny]
    # Freno contra fuerza bruta: mÃ¡s de 5 intentos por minuto -> 429.
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


@extend_schema(tags=["Cuentas"])
class ControladorRefrescar(TokenRefreshView):
    """POST /api/auth/token/refrescar/ -> con un refresh vÃ¡lido devuelve un access nuevo.

    Como ROTATE_REFRESH_TOKENS estÃ¡ activo, tambiÃ©n devuelve un refresh nuevo.
    """

    permission_classes = [AllowAny]