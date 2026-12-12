"""Seguridad a nivel de fila (RLS) en Supabase.
PROBLEMA QUE RESUELVE
Supabase expone TODAS las tablas del esquema "public" mediante una API REST pública
(PostgREST) que se puede consultar con la llave "anon". Si una tabla no tiene RLS activado,
cualquier persona con esa llave podría leer o modificar los datos sin pasar por Django.
SOLUCIÓN
Activar RLS (Row Level Security) en cada tabla SIN crear políticas: la llave "anon" queda
sin acceso a nada. Django no se ve afectado porque se conecta con el usuario dueño de las
tablas ("postgres"), y ese usuario ignora RLS.
CONCEPTO CLAVE: toda la seguridad de los datos pasa por la API de Django (JWT + dueño),
nunca por la API directa de Supabase.
"""
from django.db import connections
def activar_rls_en_todas_las_tablas(sender, using="default", **kwargs):
 """Se ejecuta automáticamente después de cada "migrate" (señal post_migrate).
 Parámetros:
 sender: la aplicación que emitió la señal (no se usa).
 using: nombre de la conexión a la base de datos que se acaba de migrar.
 """
 conexion = connections[using]
 # Las pruebas usan SQLite en memoria, que no conoce RLS: no hay nada que hacer.
 if conexion.vendor != "postgresql":
  return
 with conexion.cursor() as cursor:
 # Lista de tablas que existen hoy en el esquema "public".
  for tabla in conexion.introspection.table_names(cursor):
   # quote_name protege el nombre de la tabla (evita errores y inyección SQL).
   # ENABLE ROW LEVEL SECURITY es idempotente: repetirlo no causa problemas.
   cursor.execute(
   f"ALTER TABLE {conexion.ops.quote_name(tabla)} ENABLE ROW LEVEL SECURITY"
 )
