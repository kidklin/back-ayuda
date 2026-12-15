"""Contrato del repositorio de usuarios: el servicio depende de esto, no del ORM."""
from abc import ABC, abstractmethod


class RepositorioUsuarios(ABC):
    """Operaciones que el servicio de cuentas necesita de la capa de datos."""

    @abstractmethod
    def existe_username(self, username):
        """Devuelve True si ya hay un usuario con ese nombre."""

    @abstractmethod
    def existe_email(self, email):
        """Devuelve True si ya hay un usuario con ese correo."""

    @abstractmethod
    def crear(self, username, email, password):
        """Crea el usuario (guardando la contraseÃ±a cifrada) y lo devuelve."""