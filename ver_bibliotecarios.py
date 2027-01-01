"""Muestra la tabla bibliotecarios: el largo de cada huella y si se parece a la contraseña."""
from basedatos import Sesion
from modelos import Bibliotecario

sesion = Sesion()
for b in sesion.query(Bibliotecario).order_by(Bibliotecario.id):
    print(f"{b.id} | {b.nombre} | {b.turno} | {b.correo} | {b.contrasena_hash} | largo {len(b.contrasena_hash)}")
sesion.close()