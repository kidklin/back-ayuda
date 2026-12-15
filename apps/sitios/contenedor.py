"""Punto de ensamblaje (Composition Root) del módulo de sitios.

Es el ÚNICO lugar donde se decide qué repositorio concreto usa el servicio.
Para cambiar el origen de los datos solo se modifica este archivo (principio O).
"""
from apps.sitios.repositories import RepositorioSitiosDjango
from apps.sitios.services import ServicioSitios


def construir_servicio_sitios():
    """Arma el servicio con el repositorio real (ORM de Django sobre Supabase)."""
    return ServicioSitios(RepositorioSitiosDjango())