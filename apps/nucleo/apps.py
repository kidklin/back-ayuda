from django.apps import AppConfig
from django.db.models.signals import post_migrate


class NucleoConfig(AppConfig):
    """Módulo con las piezas que comparten todos los demás módulos."""

    name = "apps.nucleo"
    verbose_name = "Núcleo compartido"

    def ready(self):
        """Django llama a este método UNA vez cuando termina de cargar las aplicaciones.

        Suscribe la función a la señal post_migrate: se emite justo después de "migrate",
        así cada tabla nueva queda protegida sin que nadie tenga que acordarse.
        """
        from apps.nucleo.seguridad_rls import activar_rls_en_todas_las_tablas

        # dispatch_uid evita que la función se registre dos veces por accidente.
        post_migrate.connect(
            activar_rls_en_todas_las_tablas,
            sender=self,
            dispatch_uid="nucleo_activar_rls",
        )