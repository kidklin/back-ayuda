"""Configuración central del backend de Ruta Patrimonial.
CONCEPTO: "settings.py" es el único archivo donde Django aprende cómo funciona el proyecto:
qué aplicaciones están activas, a qué base de datos se conecta, cómo se autentica la gente
y cómo se comporta la API REST.
REGLA DE ORO: los secretos (clave de Django, contraseña de la base) NO se escriben aquí.
Se leen del archivo .env, que nunca se sube a git.
"""
import os
import socket
import sys
from datetime import timedelta
from pathlib import Path
import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv
# Carpeta raíz del backend; sirve para construir rutas sin depender del computador de cada persona.
BASE_DIR = Path(__file__).resolve().parent.parent
# Carga las variables del archivo .env para que os.getenv pueda leerlas.
load_dotenv(BASE_DIR / ".env")
def leer_lista(nombre):
    """Convierte una variable como "a,b,c" en la lista ["a", "b", "c"]."""
    return [valor.strip() for valor in os.getenv(nombre, "").split(",") if valor.strip()]
def ip_red_local():
    """Averigua la dirección IP de esta computadora en la red Wi-Fi (la que usa el celular)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as conexion:
        try:
            # No envía datos: solo pregunta al sistema qué dirección usaría para salir a la red.
            conexion.connect(("192.0.2.1", 80))
            return conexion.getsockname()[0]
        except OSError:
            return "127.0.0.1" # Sin red solo se puede usar la propia computadora.
# Seguridad básica
# ---------------------------------------------------------------------------
# Clave que Django usa para firmar información (también firma los tokens JWT).
# SIN valor por defecto a propósito: si falta, el proyecto no arranca y no queda una clave débil.
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
# En True muestra el detalle de los errores (solo para desarrollo, nunca en producción).
DEBUG = os.getenv("DJANGO_DEBUG", "False") == "True"
# Direcciones desde las que se acepta llamar al servidor.
ALLOWED_HOSTS = leer_lista("DJANGO_ALLOWED_HOSTS")
# En desarrollo se aceptan además la IP local (celular físico) y 10.0.2.2 (emulador de Android),
# para que la aplicación móvil pueda ejecutar el CRUD.
if DEBUG:
 ALLOWED_HOSTS += [ip_red_local(), "10.0.2.2"]
# ---------------------------------------------------------------------------
# Aplicaciones, filtros y rutas
# ---------------------------------------------------------------------------
# Aplicaciones activas. Cada una aporta una pieza del sistema.
INSTALLED_APPS = [
# --- Incluidas con Django ---
"django.contrib.admin", # Panel /admin/ para ver y editar datos.
"django.contrib.auth", # Usuarios, contraseñas cifradas y permisos.
"django.contrib.contenttypes", # Requerida por auth y admin.
"django.contrib.sessions", # Requerida por el panel /admin/.
"django.contrib.messages", # Requerida por el panel /admin/.
"django.contrib.staticfiles", # Estilos del panel /admin/ y de la página de pruebas de la API.
# --- Paquetes de terceros ---
"rest_framework", # Django REST Framework: permite crear la API REST.
"rest_framework_simplejwt", # Tokens JWT (login sin guardar sesiones en el servidor).
"drf_spectacular", # Documentación OpenAPI automática.
"drf_spectacular_sidecar", # Swagger UI incluido localmente (sin internet).
"corsheaders", # Permite que una app web de otro puerto consuma la API.
# --- Nuestras aplicaciones (una por función del sistema) ---
"apps.nucleo", # Piezas compartidas: errores, traducción de fallos, seguridad RLS.
"apps.cuentas", # Registro e inicio de sesión.
"apps.sitios", # El CRUD de sitios patrimoniales.
]
# Filtros por los que pasa cada petición HTTP antes de llegar al controlador (el orden importa).
MIDDLEWARE = [
"django.middleware.security.SecurityMiddleware",
"corsheaders.middleware.CorsMiddleware", # Debe ir antes de CommonMiddleware.
"django.contrib.sessions.middleware.SessionMiddleware",
"django.middleware.common.CommonMiddleware",
"django.middleware.csrf.CsrfViewMiddleware",
"django.contrib.auth.middleware.AuthenticationMiddleware",
"django.contrib.messages.middleware.MessageMiddleware",
"django.middleware.clickjacking.XFrameOptionsMiddleware",
]
# Archivo que contiene las rutas principales (las direcciones URL del sistema).
ROOT_URLCONF = "config.urls"
# Motor de plantillas: lo usan el panel /admin/ y la página de pruebas de la API.
TEMPLATES = [
 {
"BACKEND": "django.template.backends.django.DjangoTemplates",
"DIRS": [],
"APP_DIRS": True,
"OPTIONS": {
"context_processors": [
"django.template.context_processors.request",
"django.contrib.auth.context_processors.auth",
"django.contrib.messages.context_processors.messages",
 ]
 },
 },
]
# Punto de entrada que usan los servidores web para ejecutar el proyecto.
WSGI_APPLICATION = "config.wsgi.application"
# ---------------------------------------------------------------------------
# Base de datos
# ---------------------------------------------------------------------------
# True cuando se ejecuta "python manage.py test".
EJECUTANDO_PRUEBAS = len(sys.argv) > 1 and sys.argv[1] == "test"
if EJECUTANDO_PRUEBAS:
   # Las pruebas usan una base temporal en memoria: así nunca tocan los datos reales de Supabase.
   DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
   # Cifrar contraseñas es lento a propósito; en las pruebas se usa un método rápido.
   PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
else:
   URL_BASE_DATOS = os.getenv("DATABASE_URL", "")
   # Si todavía está el texto de ejemplo, se avisa con un mensaje claro en lugar de fallar sin
#explicación.
   if not URL_BASE_DATOS or "PROJECT_REF" in URL_BASE_DATOS or "[YOUR" in URL_BASE_DATOS:
      raise ImproperlyConfigured(
         "Falta la conexión a Supabase. Ejecuta: python scripts/configurar_supabase.py"
        )
# Aquí se guardan y leen los registros. La conexión viaja cifrada (SSL).
   DATABASES = {
   "default": dj_database_url.parse(URL_BASE_DATOS, ssl_require=True, conn_health_checks=True)
   }
# Tipo de clave primaria por defecto (el modelo Sitio define la suya como UUID).
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
# Reglas que debe cumplir una contraseña nueva (las usa el servicio de cuentas al registrar).
AUTH_PASSWORD_VALIDATORS = [
 {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
 {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}
},
 {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
 {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
# ---------------------------------------------------------------------------
# Idioma, archivos estáticos y fotos
# ---------------------------------------------------------------------------
# Idioma de los mensajes de validación y zona horaria de las fechas.
LANGUAGE_CODE = "es-ec"
TIME_ZONE = "America/Guayaquil"
USE_I18N = True
USE_TZ = True
# Dirección desde la que se sirven los archivos estáticos (CSS del panel /admin/).
STATIC_URL = "static/"
# Fotos de los sitios: se guardan en la carpeta "media/" y se publican bajo /media/.
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
# Tamaño máximo permitido para una foto (2 MB). El servidor NO confía en que la app ya la comprimió.
FOTO_MAX_BYTES = 2 * 1024 * 1024
# Orígenes web autorizados (por ejemplo Expo web). La app nativa del celular no depende de CORS.
CORS_ALLOWED_ORIGINS = leer_lista("CORS_ALLOWED_ORIGINS")
# ---------------------------------------------------------------------------
# API REST
# ---------------------------------------------------------------------------
REST_FRAMEWORK = {
# QUIÉN ERES (autenticación): se lee el token JWT de la cabecera "Authorization: Bearer <token>".
"DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework_simplejwt.authentication.JWTAuthentication"],
# QUÉ PUEDES HACER (autorización): por defecto TODA la API exige un usuario autenticado.
# Solo registro y login se abren a propósito (permission_classes = AllowAny en sus controladores).
"DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
# Las listas se entregan por páginas de 20: { count, next, previous, results }.
"DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
"PAGE_SIZE": 20,
# LÍMITE DE INTENTOS: frena a quien prueba contraseñas. Al pasarse, la API responde 429.
"DEFAULT_THROTTLE_RATES": {
"login": os.getenv("THROTTLE_LOGIN", "5/min"),
"registro": os.getenv("THROTTLE_REGISTRO", "10/min"),
 },
# Genera la documentación OpenAPI a partir del código.
"DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
# Convierte los errores del negocio en respuestas HTTP (400, 404, 409, 503).
"EXCEPTION_HANDLER": "apps.nucleo.manejador_errores.manejar_errores",
}
# Duración de los tokens: el "access" vive poco (si lo roban sirve poco tiempo);
# el "refresh" vive más y solo sirve para pedir un "access" nuevo.
SIMPLE_JWT = {
"ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
"REFRESH_TOKEN_LIFETIME": timedelta(days=7),
# Cada renovación entrega también un "refresh" nuevo.
"ROTATE_REFRESH_TOKENS": True,
}
# Datos de la documentación que se ve en /api/docs/.
SPECTACULAR_SETTINGS = {
"TITLE": "API Ruta Patrimonial",
"DESCRIPTION": "Backend de la app móvil: cuentas con JWT y CRUD de sitios patrimoniales por usuario.",
"VERSION": "1.0.0",
"SERVE_INCLUDE_SCHEMA": False,
"SWAGGER_UI_DIST": "SIDECAR",
"SWAGGER_UI_FAVICON_HREF": "SIDECAR",
"REDOC_DIST": "SIDECAR",
# Separa el esquema de entrada y de salida (necesario para documentar la subida de fotos).
"COMPONENT_SPLIT_REQUEST": True,
}