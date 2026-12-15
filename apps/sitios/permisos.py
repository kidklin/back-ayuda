"""Permisos propios de la API de sitios."""
from rest_framework.permissions import BasePermission
class EsPropietario(BasePermission):
    """PRIVACIDAD (capa 2 de 3): solo el dueño puede operar sobre un sitio concreto.
    DRF llama a has_object_permission cuando el controlador ejecuta check_object_permissions().
    Es una segunda barrera: aunque algún día alguien se equivocara en el repositorio y
    devolviera un sitio ajeno, este permiso lo detendría con 403.
    """
    def has_object_permission(self, request, view, obj):
       # obj es el Sitio; request.user es el usuario que el token identificó.
       return obj.propietario_id == request.user.id