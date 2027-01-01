from modelos import Libro
from excepciones import LibroNoEncontradoError


class Catalogo:
    def __init__(self, sesion):
        self._sesion = sesion

    def agregar_libro(self, nombre, autor_id, editorial_id):
        libro = Libro(nombre=nombre, autor_id=autor_id, editorial_id=editorial_id)
        self._sesion.add(libro)
        self._sesion.commit()
        return libro

    def listar_libros(self, autor_id=None, skip=0, limit=None):
        consulta = self._sesion.query(Libro)
        if autor_id is not None:
            consulta = consulta.filter_by(autor_id=autor_id)
        consulta = consulta.order_by(Libro.id).offset(skip)
        if limit is not None:
            consulta = consulta.limit(limit)
        return consulta.all()

    def buscar(self, libro_id):
        libro = self._sesion.get(Libro, libro_id)
        if libro is None:
            raise LibroNoEncontradoError(f"No existe un libro con id {libro_id}")
        return libro

    def actualizar_libro(self, libro_id, nombre, autor_id, editorial_id):
        libro = self.buscar(libro_id)
        libro.nombre = nombre
        libro.autor_id = autor_id
        libro.editorial_id = editorial_id
        self._sesion.commit()
        return libro

    def borrar_libro(self, libro_id):
        libro = self.buscar(libro_id)
        self._sesion.delete(libro)
        self._sesion.commit()

    def total_libros(self):
        return self._sesion.query(Libro).count()