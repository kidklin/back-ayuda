"""Repositorio real: cumple el contrato usando el ORM de Django sobre Supabase PostgreSQL."""
from django.db.models import Q

from apps.nucleo.persistencia import traducir_errores
from apps.sitios.interfaces import RepositorioSitios
from apps.sitios.models import Sitio


class RepositorioSitiosDjango(RepositorioSitios):
    """Ejecuta las consultas del CRUD. No contiene reglas de negocio."""

    def listar(self, propietario, texto=None, categoria=None):
        """READ: trae los sitios del propietario, con búsqueda y filtro opcionales."""
        with traducir_errores():
            # PRIVACIDAD capa 1: la consulta SIEMPRE parte de filter(propietario=...).
            consulta = Sitio.objects.filter(propietario=propietario)
            if texto:
                # icontains = "contiene", sin distinguir mayúsculas. Q permite combinar con OR (|).
                consulta = consulta.filter(
                    Q(nombre__icontains=texto) | Q(descripcion__icontains=texto)
                )
            if categoria:
                consulta = consulta.filter(categoria=categoria)
            # list() obliga a ejecutar la consulta aquí, dentro del control de errores.
            return list(consulta)

    def obtener_por_id(self, propietario, sitio_id):
        """READ: busca un sitio por id SOLO entre los del propietario; devuelve None si no está."""
        with traducir_errores():
            return Sitio.objects.filter(propietario=propietario, id=sitio_id).first()

    def existe_nombre(self, propietario, nombre, excluir_id=None):
        """Consulta de apoyo para evitar nombres repetidos DEL MISMO usuario."""
        with traducir_errores():
            # iexact compara sin distinguir mayúsculas de minúsculas.
            consulta = Sitio.objects.filter(propietario=propietario, nombre__iexact=nombre)
            if excluir_id:
                consulta = consulta.exclude(id=excluir_id)
            return consulta.exists()

    def crear(self, propietario, datos):
        """CREATE: inserta una fila nueva y devuelve el sitio con su id generado."""
        with traducir_errores():
            return Sitio.objects.create(propietario=propietario, **datos)  # INSERT.

    def actualizar(self, sitio, datos):
        """UPDATE: guarda en la base los cambios de un sitio existente."""
        with traducir_errores():
            # Solo se reemplazan los campos recibidos; los demás conservan su valor.
            for campo, valor in datos.items():
                setattr(sitio, campo, valor)
            sitio.save()  # UPDATE del registro.
            return sitio

    def eliminar(self, sitio):
        """DELETE: borra definitivamente la fila del sitio (y su foto del disco)."""
        with traducir_errores():
            if sitio.foto:
                # save=False: el sitio se va a borrar, no hace falta guardarlo antes.
                sitio.foto.delete(save=False)
            sitio.delete()  # DELETE del registro.

    def guardar_foto(self, sitio, archivo):
        """Guarda la foto nueva y borra la anterior para no acumular archivos huérfanos."""
        with traducir_errores():
            if sitio.foto:
                sitio.foto.delete(save=False)
            # save=True: además de escribir el archivo, actualiza la fila en la base.
            sitio.foto.save(archivo.name, archivo, save=True)
            return sitio