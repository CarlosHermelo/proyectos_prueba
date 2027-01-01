import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def cliente_http():
    with TestClient(app) as c:
        yield c


def contar(db, nombre):
    return db.execute(
        "SELECT count(*) FROM clientes WHERE nombre = %s", (nombre,)
    ).fetchone()[0]


def total(db):
    return db.execute("SELECT count(*) FROM clientes").fetchone()[0]


def test_muestra_el_campo(cliente_http):
    r = cliente_http.get("/")
    assert r.status_code == 200
    assert "Nombre del cliente" in r.text
    assert "Cliente guardado" not in r.text


def test_guarda_sin_espacios_sobrantes(cliente_http, db):
    nombre = f"Ana O'Brien {uuid.uuid4()}"
    r = cliente_http.post("/", data={"nombre": f"  {nombre}  "})
    assert r.status_code == 200
    assert "Cliente guardado" in r.text
    assert contar(db, nombre) == 1


@pytest.mark.parametrize("datos", [{"nombre": ""}, {"nombre": "   "}, {}, {"nombre": "a\x00b"}])
def test_rechaza_nombre_invalido(cliente_http, db, datos):
    antes = total(db)
    r = cliente_http.post("/", data=datos)
    assert r.status_code == 422
    assert "Ingresá un nombre válido" in r.text
    assert total(db) == antes


def test_permite_repetidos(cliente_http, db):
    nombre = f"Repetido {uuid.uuid4()}"
    for _ in range(2):
        cliente_http.post("/", data={"nombre": nombre})
    assert contar(db, nombre) == 2
