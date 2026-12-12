"""Registro del módulo "nucleo" en Django y conexión de la seguridad RLS."""
from django.apps import AppConfig
from django.db.models.signals import post_migrate
class NucleoConfig(AppConfig):
 """Módulo con las piezas que comparten todos los demás módulos."""
 name = "apps.nucleo"
 verbose_name = "Núcleo compartido"
def ready(self):
 """Django llama a este método UNA vez cuando termina de cargar todas las aplicaciones.
 Aquí se "suscribe" la función activar_rls a la señal post_migrate: Django emite esa señal
 justo después de ejecutar "migrate". Así, cada vez que se crea una tabla nueva,
 queda protegida sin que nadie tenga que acordarse.
 """
 from apps.nucleo.seguridad_rls import activar_rls_en_todas_las_tablas
 # dispatch_uid evita que la función se registre dos veces por accidente.
 post_migrate.connect(
 activar_rls_en_todas_las_tablas,
 sender=self,
 dispatch_uid="nucleo_activar_rls",
 )
