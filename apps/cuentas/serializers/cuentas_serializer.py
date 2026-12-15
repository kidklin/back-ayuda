"""Traducen entre el JSON de la app mÃ³vil y los datos de un usuario."""
from django.contrib.auth import get_user_model
from django.contrib.auth.validators import UnicodeUsernameValidator
from rest_framework import serializers


class RegistroSerializer(serializers.Serializer):
    """Valida la FORMA de los datos de registro (tipos, longitudes, formato de correo).

    Las reglas de NEGOCIO (nombre repetido, contraseÃ±a dÃ©bil) las aplica el servicio.
    """

    # Solo letras, nÃºmeros y @/./+/-/_ (misma regla que usa Django).
    username = serializers.CharField(max_length=150, validators=[UnicodeUsernameValidator()])
    email = serializers.EmailField()
    # write_only: la contraseÃ±a se recibe, pero JAMÃS se devuelve en ninguna respuesta.
    # trim_whitespace=False: los espacios de una contraseÃ±a son parte de ella.
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)


class UsuarioSerializer(serializers.ModelSerializer):
    """Datos pÃºblicos de un usuario (se devuelven al registrarse). Nunca incluye la contraseÃ±a."""

    class Meta:
        model = get_user_model()
        fields = ["id", "username", "email"]
        read_only_fields = fields