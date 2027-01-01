# Biblioteca Inadaptados v8 · la API endurecida
# Se levanta con: uvicorn api:app --reload   (contra PostgreSQL local, base biblioteca_sprint6)
#
# DEUDAS DECLARADAS (están mal a propósito y tienen fecha de pago):
# 1. La clave con la que se firman los tokens (CLAVE_SECRETA en seguridad.py) está escrita dentro
#    del código y viaja al repositorio. Cualquiera que lo lea podría firmar tokens. Se corrige en el
#    Sprint 7 sacándola a un archivo .env que no se sube.
# 2. La suite de pruebas (test_api.py) corre contra la misma base con la que trabajo, no contra una
#    base aparte solo para pruebas. Por eso necesita la receta antes de correr y una fixture que
#    borre lo que crean las pruebas. La base aparte llega en el Cuatrimestre 3.
#
# Protegido con token: las 9 rutas que escriben (alta, cambio y borrado de libros, autores y
# editoriales). Abierto: las que solo leen, porque consultar el catálogo no cambia nada.
# api.py · Reto 1.2 · Regina pide un libro que nadie dio de alta nunca
#
# Se levanta con:  uvicorn api:app --reload

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from basedatos import obtener_sesion
from catalogo import Catalogo
from esquemas import (
    AutorCrear,
    AutorLeer,
    EditorialCrear,
    EditorialLeer,
    LibroActualizar,
    LibroCrear,
    LibroLeer,
    Token,
    UsuarioCrear,
    UsuarioLeer,
)
# TODO: trae LibroNoEncontradoError desde excepciones, y Autor y Editorial desde modelos.
from excepciones import LibroNoEncontradoError
from modelos import Autor, Bibliotecario, Editorial, Usuario
from seguridad import bibliotecario_actual, crear_token, verificar_contrasena

app = FastAPI(title="Biblioteca Inadaptados", version="8")

@app.get("/")
def raiz():
    return {"mensaje": "Biblioteca Inadaptados, en línea"}


@app.post("/login", response_model=Token)
def login(
    formulario: OAuth2PasswordRequestForm = Depends(),
    sesion: Session = Depends(obtener_sesion),
):
    bibliotecario = sesion.query(Bibliotecario).filter_by(correo=formulario.username).first()
    if bibliotecario is None or not verificar_contrasena(
        formulario.password, bibliotecario.contrasena_hash
    ):
        raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos")
    return Token(access_token=crear_token(bibliotecario.correo))


@app.get("/libros", response_model=list[LibroLeer])
def listar_libros(
    autor_id: int | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    sesion: Session = Depends(obtener_sesion),
):
    return Catalogo(sesion).listar_libros(autor_id, skip, limit)


@app.get("/libros/{libro_id}", response_model=LibroLeer)
def ver_libro(libro_id: int, sesion: Session = Depends(obtener_sesion)):
    # TODO: la llamada a buscar va dentro de un try. En el except LibroNoEncontradoError as error,
    #       lanza HTTPException con el 404 y str(error) como detail. La frase la escribe el Catalogo.
    try:
        return Catalogo(sesion).buscar(libro_id)
    except LibroNoEncontradoError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.post("/libros", response_model=LibroLeer, status_code=201)
def crear_libro(
    datos: LibroCrear,
    sesion: Session = Depends(obtener_sesion),
    quien: Bibliotecario = Depends(bibliotecario_actual),
):
    # TODO: antes de guardar, pregúntale a la sesión por el autor con sesion.get(Autor, datos.autor_id).
    #       Si vuelve None: 400 con una frase que nombre ese número. Lo mismo con la editorial.
    if sesion.get(Autor, datos.autor_id) is None:
        raise HTTPException(
            status_code=400, detail=f"No existe un autor con id {datos.autor_id}"
        )
    if sesion.get(Editorial, datos.editorial_id) is None:
        raise HTTPException(
            status_code=400, detail=f"No existe una editorial con id {datos.editorial_id}"
        )
    return Catalogo(sesion).agregar_libro(datos.nombre, datos.autor_id, datos.editorial_id)


@app.put("/libros/{libro_id}", response_model=LibroLeer)
def actualizar_libro(
    libro_id: int,
    datos: LibroActualizar,
    sesion: Session = Depends(obtener_sesion),
    quien: Bibliotecario = Depends(bibliotecario_actual),
):
    # TODO: las mismas dos comprobaciones del 400 (autor y editorial), ANTES del try.
    if sesion.get(Autor, datos.autor_id) is None:
        raise HTTPException(
            status_code=400, detail=f"No existe un autor con id {datos.autor_id}"
        )
    if sesion.get(Editorial, datos.editorial_id) is None:
        raise HTTPException(
            status_code=400, detail=f"No existe una editorial con id {datos.editorial_id}"
        )
    # TODO: la llamada a actualizar_libro dentro de un try, con el mismo 404.
    try:
        return Catalogo(sesion).actualizar_libro(
            libro_id, datos.nombre, datos.autor_id, datos.editorial_id
        )
    except LibroNoEncontradoError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.delete("/libros/{libro_id}", status_code=204)
def borrar_libro(
    libro_id: int,
    sesion: Session = Depends(obtener_sesion),
    quien: Bibliotecario = Depends(bibliotecario_actual),
):
    # TODO: separa los dos pasos. Primero trae el libro con buscar, dentro de un try, con el mismo 404.
    catalogo = Catalogo(sesion)
    try:
        libro = catalogo.buscar(libro_id)
    except LibroNoEncontradoError as error:
        raise HTTPException(status_code=404, detail=str(error))
    # TODO: entre traer el libro y borrarlo, revisa libro.prestamos: si la lista no está vacía,
    #       409 con una frase que NOMBRE el libro que no se pudo borrar.
    if libro.prestamos:
        raise HTTPException(
            status_code=409,
            detail=f"No se puede borrar «{libro.nombre}»: tiene préstamos registrados",
        )
    catalogo.borrar_libro(libro_id)
    return None


@app.post("/usuarios", response_model=UsuarioLeer, status_code=201)
def crear_usuario(datos: UsuarioCrear, sesion: Session = Depends(obtener_sesion)):
    usuario = Usuario(nombre=datos.nombre, edad=datos.edad, direccion=datos.direccion)
    sesion.add(usuario)
    sesion.commit()
    return usuario


# ---------- Autores ----------

def buscar_autor(sesion: Session, autor_id: int) -> Autor:
    autor = sesion.get(Autor, autor_id)
    if autor is None:
        raise HTTPException(status_code=404, detail=f"No existe un autor con id {autor_id}")
    return autor


@app.get("/autores", response_model=list[AutorLeer])
def listar_autores(sesion: Session = Depends(obtener_sesion)):
    return sesion.query(Autor).order_by(Autor.id).all()


@app.get("/autores/{autor_id}", response_model=AutorLeer)
def ver_autor(autor_id: int, sesion: Session = Depends(obtener_sesion)):
    return buscar_autor(sesion, autor_id)


@app.post("/autores", response_model=AutorLeer, status_code=201)
def crear_autor(
    datos: AutorCrear,
    sesion: Session = Depends(obtener_sesion),
    quien: Bibliotecario = Depends(bibliotecario_actual),
):
    if sesion.query(Autor).filter_by(nombre=datos.nombre).first() is not None:
        raise HTTPException(status_code=409, detail=f"Ya existe un autor llamado {datos.nombre}")
    autor = Autor(nombre=datos.nombre)
    sesion.add(autor)
    sesion.commit()
    return autor


@app.put("/autores/{autor_id}", response_model=AutorLeer)
def actualizar_autor(
    autor_id: int,
    datos: AutorCrear,
    sesion: Session = Depends(obtener_sesion),
    quien: Bibliotecario = Depends(bibliotecario_actual),
):
    autor = buscar_autor(sesion, autor_id)
    otro = sesion.query(Autor).filter_by(nombre=datos.nombre).first()
    if otro is not None and otro.id != autor.id:
        raise HTTPException(status_code=409, detail=f"Ya existe un autor llamado {datos.nombre}")
    autor.nombre = datos.nombre
    sesion.commit()
    return autor


@app.delete("/autores/{autor_id}", status_code=204)
def borrar_autor(
    autor_id: int,
    sesion: Session = Depends(obtener_sesion),
    quien: Bibliotecario = Depends(bibliotecario_actual),
):
    autor = buscar_autor(sesion, autor_id)
    if autor.libros:
        raise HTTPException(
            status_code=409,
            detail=f"No se puede borrar a {autor.nombre}: tiene libros en el catálogo",
        )
    sesion.delete(autor)
    sesion.commit()
    return None


# ---------- Editoriales ----------

def buscar_editorial(sesion: Session, editorial_id: int) -> Editorial:
    editorial = sesion.get(Editorial, editorial_id)
    if editorial is None:
        raise HTTPException(
            status_code=404, detail=f"No existe una editorial con id {editorial_id}"
        )
    return editorial


@app.get("/editoriales", response_model=list[EditorialLeer])
def listar_editoriales(sesion: Session = Depends(obtener_sesion)):
    return sesion.query(Editorial).order_by(Editorial.id).all()


@app.get("/editoriales/{editorial_id}", response_model=EditorialLeer)
def ver_editorial(editorial_id: int, sesion: Session = Depends(obtener_sesion)):
    return buscar_editorial(sesion, editorial_id)


@app.post("/editoriales", response_model=EditorialLeer, status_code=201)
def crear_editorial(
    datos: EditorialCrear,
    sesion: Session = Depends(obtener_sesion),
    quien: Bibliotecario = Depends(bibliotecario_actual),
):
    if sesion.query(Editorial).filter_by(nombre=datos.nombre).first() is not None:
        raise HTTPException(
            status_code=409, detail=f"Ya existe una editorial llamada {datos.nombre}"
        )
    editorial = Editorial(nombre=datos.nombre)
    sesion.add(editorial)
    sesion.commit()
    return editorial


@app.put("/editoriales/{editorial_id}", response_model=EditorialLeer)
def actualizar_editorial(
    editorial_id: int,
    datos: EditorialCrear,
    sesion: Session = Depends(obtener_sesion),
    quien: Bibliotecario = Depends(bibliotecario_actual),
):
    editorial = buscar_editorial(sesion, editorial_id)
    otra = sesion.query(Editorial).filter_by(nombre=datos.nombre).first()
    if otra is not None and otra.id != editorial.id:
        raise HTTPException(
            status_code=409, detail=f"Ya existe una editorial llamada {datos.nombre}"
        )
    editorial.nombre = datos.nombre
    sesion.commit()
    return editorial


@app.delete("/editoriales/{editorial_id}", status_code=204)
def borrar_editorial(
    editorial_id: int,
    sesion: Session = Depends(obtener_sesion),
    quien: Bibliotecario = Depends(bibliotecario_actual),
):
    editorial = buscar_editorial(sesion, editorial_id)
    if editorial.libros:
        raise HTTPException(
            status_code=409,
            detail=f"No se puede borrar {editorial.nombre}: tiene libros en el catálogo",
        )
    sesion.delete(editorial)
    sesion.commit()
    return None