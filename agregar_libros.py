"""Suma ocho libros al catálogo para tener once. Se corre una sola vez, después de python main.py."""
from basedatos import Sesion
from catalogo import Catalogo

sesion = Sesion()
catalogo = Catalogo(sesion)
nuevos = [
    ("El gallo de oro", 1, 1),
    ("Aire de las colinas", 1, 1),
    ("Los cuadernos de Juan Rulfo", 1, 1),
    ("La semana de colores", 2, 2),
    ("Andamos huyendo Lola", 2, 2),
    ("Testimonios sobre Mariana", 2, 2),
    ("Reencuentro de personajes", 2, 2),
    ("Un hogar sólido", 2, 2),
]
for nombre, autor_id, editorial_id in nuevos:
    catalogo.agregar_libro(nombre, autor_id, editorial_id)
print("Libros en el catálogo:", catalogo.total_libros())
sesion.close()