"""Punto de ensamblaje (Composition Root) del mÃ³dulo de cuentas."""
from apps.cuentas.repositories import RepositorioUsuariosDjango
from apps.cuentas.services import ServicioCuentas


def construir_servicio_cuentas():
    """Arma el servicio con el repositorio real (ORM de Django sobre Supabase)."""
    return ServicioCuentas(RepositorioUsuariosDjango())