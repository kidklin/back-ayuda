"""Errores del negocio compartidos por todos los módulos.
IDEA CENTRAL (principio S de SOLID)
El servicio y el repositorio NO saben qué es HTTP. Cuando algo sale mal lanzan uno de
estos errores con un mensaje claro. Más adelante, UNA sola función (manejador_errores.py)
traduce cada error a un código HTTP. Así, si mañana el sistema se usa por consola o por
otra API, los errores del negocio siguen siendo los mismos.
JERARQUÍA (de lo general a lo particular)
 ErrorAplicacion
 ├── ErrorValidacion -> HTTP 400 (los datos no cumplen una regla)
 ├── NoEncontrado -> HTTP 404 (el recurso no existe o no es tuyo)
 ├── Conflicto -> HTTP 409 (choca con algo que ya existe)
 └── ErrorPersistencia -> HTTP 503 (la base de datos no responde)
"""
class ErrorAplicacion(Exception):
   """Error base: todos los demás heredan de él."""
   mensaje = "Ocurrio un error."
   def __init__(self, mensaje=None):
 # Si no se indica un mensaje, se usa el mensaje por defecto de la clase.
    super().__init__(mensaje or self.mensaje)
class ErrorValidacion(ErrorAplicacion):
   """Los datos recibidos incumplen una regla de negocio (por ejemplo, contraseña débil).
   "campos" es un diccionario {campo: [mensajes]} con el MISMO formato que usa DRF al validar,
   para que la app móvil pinte cada mensaje junto a su casilla.
 """
   def __init__(self, campos):
    super().__init__("Datos no válidos.")
    self.campos = campos
class NoEncontrado(ErrorAplicacion):
  """El recurso pedido no existe, o existe pero pertenece a otro usuario."""
  mensaje = "El recurso solicitado no existe."
class Conflicto(ErrorAplicacion):
 """La operación choca con algo que ya existe (por ejemplo, un nombre repetido)."""
 mensaje = "La operación entra en conflicto con un dato existente."
class ErrorPersistencia(ErrorAplicacion):
 """La base de datos (o el disco de fotos) no respondió o rechazó la operación."""
 mensaje = "No fue posible acceder a la base de datos."