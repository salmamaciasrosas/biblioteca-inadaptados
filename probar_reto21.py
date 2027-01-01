"""Manda las peticiones de los pasos 8, 10 y 11 del Reto 2.1 y las imprime con su código.

Se corre con el servidor levantado (uvicorn api:app --reload), en otra terminal:
    python probar_reto21.py
Tarda poco más de dos minutos: en el paso 10 espera a que el token se venza de verdad.
"""
import json
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:8000"


def pedir(titulo, metodo, ruta, cuerpo=None, token=None, formulario=None):
    datos, encabezados = None, {}
    if cuerpo is not None:
        datos = json.dumps(cuerpo).encode()
        encabezados["Content-Type"] = "application/json"
    if formulario is not None:
        datos = urllib.parse.urlencode(formulario).encode()
        encabezados["Content-Type"] = "application/x-www-form-urlencoded"
    if token is not None:
        encabezados["Authorization"] = f"Bearer {token}"
    peticion = urllib.request.Request(BASE + ruta, data=datos, method=metodo, headers=encabezados)
    try:
        with urllib.request.urlopen(peticion) as respuesta:
            codigo, texto = respuesta.status, respuesta.read().decode()
    except urllib.error.HTTPError as error:
        codigo, texto = error.code, error.read().decode()
    print(f"# {titulo}")
    print(f"{texto}  << {codigo}\n")
    return codigo, texto


def login(correo, contrasena, titulo):
    codigo, texto = pedir(titulo, "POST", "/login",
                          formulario={"username": correo, "password": contrasena})
    return json.loads(texto).get("access_token") if codigo == 200 else None


LIBRO = {"nombre": "La semana de colores", "autor_id": 2, "editorial_id": 2}

print("===== PASO 8 =====")
pedir("1. Alta de un libro sin token", "POST", "/libros", LIBRO)
login("ximena@inadaptados.mx", "no-es-esa", "2. Token con la contraseña equivocada de Ximena")
login("nadie@inadaptados.mx", "contrasena-de-ximena", "3. Token con un correo que no existe")
token_ximena = login("ximena@inadaptados.mx", "contrasena-de-ximena",
                     "4. Token con la contraseña correcta de Ximena")
print(f"   El token tiene {len(token_ximena.split('.'))} partes separadas por punto.\n")
pedir("5. Alta de un libro con ese token", "POST", "/libros", LIBRO, token=token_ximena)
pedir("Extra: el mismo token con dos letras cambiadas", "POST", "/libros", LIBRO,
      token=token_ximena[:-2] + "xx")
pedir("Extra: el listado sin token sigue abierto", "GET", "/libros")

print("===== PASO 10 (esperando 2 minutos...) =====")
time.sleep(125)
pedir("El token de Ximena después de dos minutos", "POST", "/libros", LIBRO, token=token_ximena)

print("===== PASO 11 (autores) =====")
autor = {"nombre": "Rosario Castellanos"}
pedir("Alta de autor sin token", "POST", "/autores", autor)
token_nuevo = login("ximena@inadaptados.mx", "contrasena-de-ximena", "Token nuevo de Ximena")
pedir("Alta de autor con token", "POST", "/autores", autor, token=token_nuevo)
pedir("Lista de autores sin token", "GET", "/autores")