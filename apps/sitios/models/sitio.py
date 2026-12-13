"""Capa de modelos: define cómo se guarda un sitio patrimonial en la base de datos."""
import os
import uuid
from django.conf import settings
from django.db import models
def ruta_foto(instancia, nombre_archivo):
  """Decide en qué carpeta y con qué nombre se guarda la foto de un sitio.
 NUNCA se usa el nombre que envía el usuario (podría traer rutas peligrosas como "../").
 Se construye uno propio: sitios/<id-del-sitio>-<código-aleatorio>.<extensión>
 El código aleatorio evita que el celular muestre una foto vieja guardada en caché.
 """
  extension = os.path.splitext(nombre_archivo)[1].lower() or ".jpg"
  return f"sitios/{instancia.id}-{uuid.uuid4().hex[:8]}{extension}"
class Sitio(models.Model):
    """Cada objeto de esta clase equivale a una fila de la tabla "sitios_sitio" en Supabase."""
    class Categoria(models.TextChoices):
       """Valores permitidos; son los mismos del tipo CategoriaSitio de la app móvil."""
       IGLESIA = "iglesia", "Iglesia"
       PLAZA = "plaza", "Plaza"
       MUSEO = "museo", "Museo"
       MIRADOR = "mirador", "Mirador"
    # Identificador único generado automáticamente; se usa para consultar, actualizar y eliminar.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # DUEÑO del sitio. Es la base de la privacidad: cada usuario solo ve los suyos.
    # on_delete=CASCADE: si se elimina al usuario, se eliminan sus sitios.
    # related_name="sitios": permite escribir usuario.sitios.all().
    propietario = models.ForeignKey(
    settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sitios"
    )
    # Nombre visible del sitio (máximo 120 caracteres).
    nombre = models.CharField(max_length=120)
    # Texto libre que describe el sitio.
    descripcion = models.TextField()
    # Solo admite una de las categorías definidas arriba.
    categoria = models.CharField(max_length=20, choices=Categoria.choices)
    # Ubicación geográfica en grados decimales.
    latitud = models.FloatField()
    longitud = models.FloatField()
    # Foto opcional (semana 7: cámara). Se guarda en la carpeta "media/"; la base solo
    # almacena la RUTA del archivo, no la imagen.
    foto = models.ImageField(upload_to=ruta_foto, null=True, blank=True)
    # Fechas que la base completa sola: cuándo se creó y cuándo se modificó por última vez.
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)
    class Meta:
       # El listado del CRUD se devuelve ordenado alfabéticamente.
       ordering = ["nombre"]
def __str__(self):
    """Texto que representa al objeto cuando se imprime (y en el panel /admin/)."""
    return self.nombre
