import pytest
from fastapi.testclient import TestClient

from api import app
from basedatos import Sesion
from modelos import Libro
from seguridad import hashear, verificar_contrasena

cliente = TestClient(app)


# --- Dos pruebas de función pura ---

def test_la_contrasena_correcta_verifica_contra_su_huella():
    huella = hashear("contrasena-de-ximena")
    assert verificar_contrasena("contrasena-de-ximena", huella) is True


def test_otra_contrasena_no_verifica_contra_la_huella():
    huella = hashear("contrasena-de-ximena")
    assert verificar_contrasena("otra-cosa", huella) is False


# --- La preparación compartida ---

@pytest.fixture
def token():
    respuesta = cliente.post(
        "/login",
        data={"username": "ximena@inadaptados.mx", "password": "contrasena-de-ximena"},
    )
    assert respuesta.status_code == 200
    return respuesta.json()["access_token"]


@pytest.fixture
def deshacer_libros_nuevos():
    """Anota qué libros había, deja correr la prueba y borra los que ella dio de alta."""
    sesion = Sesion()
    antes = {libro.id for libro in sesion.query(Libro)}
    yield
    for libro in sesion.query(Libro).all():
        if libro.id not in antes:
            sesion.delete(libro)
    sesion.commit()
    sesion.close()


# --- Cuatro pruebas de endpoint ---

def test_alta_de_libro_con_token_devuelve_201_y_el_nombre(token, deshacer_libros_nuevos):
    respuesta = cliente.post(
        "/libros",
        headers={"Authorization": f"Bearer {token}"},
        json={"nombre": "Balún Canán", "autor_id": 1, "editorial_id": 1},
    )
    assert respuesta.status_code == 201
    assert respuesta.json()["nombre"] == "Balún Canán"


def test_libro_que_no_existe_devuelve_404_con_su_frase():
    respuesta = cliente.get("/libros/999999")
    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "No existe un libro con id 999999"


def test_alta_de_libro_sin_token_devuelve_401():
    respuesta = cliente.post(
        "/libros", json={"nombre": "Balún Canán", "autor_id": 1, "editorial_id": 1}
    )
    assert respuesta.status_code == 401


def test_la_primera_tanda_con_limite_dos_trae_dos_libros():
    respuesta = cliente.get("/libros", params={"skip": 0, "limit": 2})
    assert respuesta.status_code == 200
    assert len(respuesta.json()) == 2


def test_el_catalogo_sembrado_tiene_tres_libros():
    # Fernanda contó 4 en /docs porque ya había uno que dejó la prueba de alta; main.py siembra 3.
    respuesta = cliente.get("/libros", params={"skip": 0, "limit": 100})
    assert respuesta.status_code == 200
    assert len(respuesta.json()) == 3