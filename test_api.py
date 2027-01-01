import pytest
from fastapi.testclient import TestClient

from api import app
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


# --- Cuatro pruebas de endpoint ---

def test_alta_de_libro_con_token_devuelve_201_y_el_nombre(token):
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