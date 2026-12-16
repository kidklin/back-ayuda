"""LÃ³gica de negocio del registro de usuarios.

El servicio no sabe de HTTP ni de SQL: recibe datos, aplica reglas y delega el guardado.
"""
from django.contrib.auth import get_user_model

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from apps.cuentas.interfaces import RepositorioUsuarios
from apps.nucleo.excepciones import ErrorValidacion


class ServicioCuentas:
    """Coordina el registro de una cuenta nueva."""

    def __init__(self, repositorio: RepositorioUsuarios, validar_contrasena=validate_password):
        # InyecciÃ³n de dependencias (principio D): ambas piezas llegan desde fuera.
        # La funciÃ³n que valida contraseÃ±as tambiÃ©n se inyecta, asÃ­ las pruebas pueden
        # reemplazarla sin tocar este cÃ³digo.
        self._repositorio = repositorio
        self._validar_contrasena = validar_contrasena

    def registrar(self, username, email, password):
        """Crea una cuenta si cumple TODAS las reglas; si no, informa de TODOS los problemas.

        Se juntan todos los errores antes de lanzar uno solo: asÃ­ la app puede mostrar
        cada mensaje junto a su casilla en una sola respuesta.
        """
        errores = {}

        # Regla 1: el nombre de usuario no puede repetirse.
        if self._repositorio.existe_username(username):
            errores["username"] = ["Ya existe un usuario con ese nombre."]

        # Regla 2: el correo no puede repetirse.
        if self._repositorio.existe_email(email):
            errores["email"] = ["Ya existe un usuario con ese correo."]

        # Regla 3: la contraseÃ±a debe pasar los validadores de settings.py
        # (mÃ­nimo 8 caracteres, no ser comÃºn, no ser solo nÃºmeros, no parecerse al usuario).
        # El validador de similitud necesita los datos del usuario; se le da un objeto simple.
        usuario_en_construccion = get_user_model()(
            username=username, email=email, first_name="", last_name=""
        )
        try:
            self._validar_contrasena(password, usuario_en_construccion)
        except ValidationError as error:
            errores["password"] = list(error.messages)

        if errores:
            raise ErrorValidacion(errores)

        return self._repositorio.crear(username, email, password)