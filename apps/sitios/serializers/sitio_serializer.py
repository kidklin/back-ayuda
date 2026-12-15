"""Traduce entre el JSON que usa la app móvil y el modelo Sitio."""
from django.conf import settings
from rest_framework import serializers

from apps.sitios.models import Sitio

# Tipos de imagen aceptados (el servidor los detecta leyendo el CONTENIDO real del archivo).
TIPOS_FOTO_PERMITIDOS = ("image/jpeg", "image/png")


class CoordenadaSerializer(serializers.Serializer):
    """Agrupa latitud y longitud en el objeto "coordenada", igual que la interfaz de la app."""

    # Los límites impiden guardar ubicaciones imposibles.
    latitud = serializers.FloatField(min_value=-90, max_value=90)
    longitud = serializers.FloatField(min_value=-180, max_value=180)


class SitioSerializer(serializers.ModelSerializer):
    """Valida los datos al crear o actualizar y arma la respuesta al consultar."""

    # source="*" indica que latitud y longitud pertenecen directamente al sitio,
    # aunque en el JSON viajen dentro de "coordenada".
    coordenada = CoordenadaSerializer(source="*")
    # Solo lectura: la foto NO se sube por aquí, sino por /sitios/<id>/foto/.
    # Se devuelve como URL completa, o null si el sitio no tiene foto.
    foto = serializers.ImageField(read_only=True)

    class Meta:
        model = Sitio
        # "propietario" NO está en esta lista a propósito: el cliente jamás puede
        # elegir ni cambiar el dueño (PRIVACIDAD capa 3: se asigna en el servidor).
        fields = ["id", "nombre", "descripcion", "categoria", "coordenada", "foto"]
        # El identificador lo genera el servidor; el cliente no puede cambiarlo.
        read_only_fields = ["id"]


class FotoSerializer(serializers.Serializer):
    """Valida la foto que sube la app móvil (multipart/form-data, campo "foto").

    El servidor NO confía en que la app ya redujo la imagen: vuelve a comprobar peso y tipo.
    """

    # ImageField de DRF usa Pillow para abrir el archivo: si no es una imagen real
    # (por ejemplo un PDF renombrado a .jpg) responde 400 automáticamente.
    foto = serializers.ImageField()

    def validate_foto(self, archivo):
        """Reglas extra: máximo 2 MB y solo JPG o PNG."""
        if archivo.size > settings.FOTO_MAX_BYTES:
            limite_mb = settings.FOTO_MAX_BYTES // (1024 * 1024)
            raise serializers.ValidationError(f"La foto no puede superar {limite_mb} MB.")
        # content_type lo calcula Django a partir del contenido real (no del nombre del archivo).
        if getattr(archivo, "content_type", None) not in TIPOS_FOTO_PERMITIDOS:
            raise serializers.ValidationError("Solo se aceptan fotos JPG o PNG.")
        return archivo