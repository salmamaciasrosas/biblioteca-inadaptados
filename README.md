# Biblioteca Inadaptados · API v8 (Sprint 6)

API de la biblioteca con FastAPI, SQLAlchemy, Alembic y PostgreSQL: errores con su código
(404, 409, 400, 422), login de bibliotecarios con contraseña hasheada (bcrypt) y token JWT,
validación con Pydantic, listado paginado y suite de pruebas con pytest.

## Cómo levantarla desde cero

1. Crea y activa un entorno virtual, e instala:
   ```
   pip install -r requirements.txt
   pip install bcrypt python-jose python-multipart httpx2
   ```
   (`httpx2` lleva el 2 al final: es el que usa el cliente de pruebas sin llenar la salida de avisos.)
2. En `basedatos.py`, pon tu usuario y contraseña de PostgreSQL en `URL_BASE_DE_DATOS`.
3. Crea la base y siémbrala:
   ```
   python crear_base.py
   alembic upgrade head
   python main.py
   ```
4. Levanta la API: `uvicorn api:app --reload` y abre `http://127.0.0.1:8000/docs`.
   Para las rutas que escriben, usa **Authorize** con `ximena@inadaptados.mx` / `contrasena-de-ximena`.

## Cómo correr las pruebas

Precondiciones: la base migrada y sembrada (receta: `alembic downgrade base`,
`alembic upgrade head`, `python main.py`). No hace falta levantar el servidor.

```
pytest test_api.py
```

Salida esperada: `collected 7 items` y `7 passed`, sin avisos.

## Deudas declaradas

1. La clave de firma de los tokens está escrita en `seguridad.py`. Se mueve a un `.env` en el Sprint 7.
2. La suite corre contra la misma base de trabajo, no contra una base de pruebas aparte.

## Lo que la suite no cubre todavía

El 409 al borrar un libro con préstamos, los 400 de autor o editorial inexistentes, el token vencido
y las rutas de autores y editoriales. Se probaron a mano con scripts (`probar_reto15.py`,
`probar_reto21.py`), pero no están en la suite.