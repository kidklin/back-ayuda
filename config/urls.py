"""Rutas principales: reciben la dirección pedida y la envían al módulo correspondiente.

MAPA DE LA API
  /api/auth/registro/          crear una cuenta
  /api/auth/token/             iniciar sesión (devuelve access y refresh)
  /api/auth/token/refrescar/   pedir un access nuevo con el refresh
  /api/sitios/                 listar y crear sitios
  /api/sitios/<id>/            ver, actualizar y eliminar un sitio
  /api/sitios/<id>/foto/       subir la foto de un sitio
  /api/docs/                   documentación interactiva (Swagger)
  /admin/                      panel de administración
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    # path("api/auth/", include("apps.cuentas.urls")),  # se activa en el Paso 12
    path("api/sitios/", include("apps.sitios.urls")),
    # Esquema OpenAPI en formato máquina, y Swagger UI para probar la API desde el navegador.
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    # Al abrir la raíz del servidor se redirige a la documentación.
    path("", RedirectView.as_view(url="/api/docs/")),
    # En desarrollo (DEBUG) también se publican las fotos subidas en /media/.
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)