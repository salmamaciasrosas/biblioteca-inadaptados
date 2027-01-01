"""Manda las peticiones del Reto 2.2 y las imprime con su código.

Se corre con el servidor levantado (uvicorn api:app --reload), en otra terminal:
    python probar_reto22.py
"""
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8000"


def pedir(titulo, ruta):
    try:
        with urllib.request.urlopen(BASE + ruta) as respuesta:
            codigo, texto = respuesta.status, respuesta.read().decode()
    except urllib.error.HTTPError as error:
        codigo, texto = error.code, error.read().decode()
    print(f"# {titulo}: GET {ruta}")
    print(f"{texto}  << {codigo}")
    return codigo, json.loads(texto)


print("===== RECORRIDO EN TANDAS DE CUATRO =====")
titulos = []
for numero, skip in enumerate([0, 4, 8, 12], start=1):
    codigo, tanda = pedir(f"{numero}. Tanda", f"/libros?skip={skip}&limit=4")
    print(f"   -> {len(tanda)} elementos\n")
    titulos += [libro["nombre"] for libro in tanda]

print("===== LOS TÍTULOS JUNTANDO LAS TANDAS =====")
for i, titulo in enumerate(titulos, start=1):
    print(f"{i:2}. {titulo}")
print(f"Total: {len(titulos)} · distintos: {len(set(titulos))}\n")

print("===== LAS RAYAS =====")
pedir("Límite de cero", "/libros?limit=0")
print()
pedir("Límite de mil", "/libros?limit=1000")
print()

print("===== SIN PARÁMETROS =====")
codigo, lista = pedir("Listado sin parámetros", "/libros")
print(f"   -> {len(lista)} elementos")