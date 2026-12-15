"""Rutas del módulo de sitios. Se montan bajo /api/sitios/ (ver config/urls.py)."""
from django.urls import path

from apps.sitios.controllers import (
    ControladorColeccionSitios,
    ControladorFotoSitio,
    ControladorSitio,
)

urlpatterns = [
    # /api/sitios/                -> listar (GET) y crear (POST)
    path("", ControladorColeccionSitios.as_view(), name="sitios-coleccion"),
    # /api/sitios/<uuid>/         -> ver (GET), reemplazar (PUT), modificar (PATCH), borrar (DELETE)
    # <uuid:...> solo acepta UUID válidos; cualquier otra cosa responde 404 sin llegar al código.
    path("<uuid:sitio_id>/", ControladorSitio.as_view(), name="sitios-detalle"),
    # /api/sitios/<uuid>/foto/    -> subir la foto (POST multipart)
    path("<uuid:sitio_id>/foto/", ControladorFotoSitio.as_view(), name="sitios-foto"),
]