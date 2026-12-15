"""Rutas del mÃ³dulo de cuentas. Se montan bajo /api/auth/ (ver config/urls.py)."""
from django.urls import path

from apps.cuentas.controllers import ControladorLogin, ControladorRefrescar, ControladorRegistro

urlpatterns = [
    path("registro/", ControladorRegistro.as_view(), name="registro"),
    path("token/", ControladorLogin.as_view(), name="login"),
    path("token/refrescar/", ControladorRefrescar.as_view(), name="token-refrescar"),
]