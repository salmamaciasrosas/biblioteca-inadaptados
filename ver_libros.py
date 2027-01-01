"""Experimento mínimo: muestra las filas guardadas en la tabla libros, tal como están."""
from sqlalchemy import text

from basedatos import motor

with motor.connect() as conexion:
    filas = conexion.execute(text("SELECT id, nombre FROM libros ORDER BY id")).all()
for id_, nombre in filas:
    print(f"{id_:3} | {nombre}")
print(f"Filas en libros: {len(filas)}")