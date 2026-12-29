"""Manda las peticiones del paso 8 del Reto 1.5 y las imprime con su código.

Se corre con el servidor levantado (uvicorn api:app --reload), en otra terminal:
    python probar_reto15.py
"""
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8000"


def pedir(metodo, ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    peticion = urllib.request.Request(BASE + ruta, data=datos, method=metodo)
    if datos is not None:
        peticion.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(peticion) as respuesta:
            codigo, texto = respuesta.status, respuesta.read().decode()
    except urllib.error.HTTPError as error:
        codigo, texto = error.code, error.read().decode()
    linea = f"{metodo} {ruta}"
    if cuerpo is not None:
        linea += " " + json.dumps(cuerpo, ensure_ascii=False)
    print(linea)
    print(f"{texto}  << {codigo}" if texto else f"(sin cuerpo)  << {codigo}")
    print()


for recurso, nombres in [
    ("autores", ["Rosario Castellanos", "Rosario Castellanos Figueroa", "Juan Rulfo"]),
    ("editoriales", ["Era", "Ediciones Era", "Fondo de Cultura Económica"]),
]:
    print(f"===== {recurso} =====")
    pedir("GET", f"/{recurso}")
    pedir("GET", f"/{recurso}/1")
    pedir("GET", f"/{recurso}/9")
    pedir("POST", f"/{recurso}", {"nombre": nombres[0]})
    pedir("POST", f"/{recurso}", {"nombre": nombres[0]})
    pedir("POST", f"/{recurso}", {"nombre": "R"})
    pedir("PUT", f"/{recurso}/3", {"nombre": nombres[1]})
    pedir("PUT", f"/{recurso}/3", {"nombre": nombres[2]})
    pedir("DELETE", f"/{recurso}/1")
    pedir("DELETE", f"/{recurso}/3")
    pedir("GET", f"/{recurso}")