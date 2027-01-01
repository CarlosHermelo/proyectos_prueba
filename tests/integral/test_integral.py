import uuid

from playwright.sync_api import Page, expect


def test_cliente_cargado_queda_en_la_base(page: Page, servidor, db):
    nombre = f"Cliente integral {uuid.uuid4()}"

    page.goto(servidor)
    campo = page.get_by_label("Nombre del cliente")
    campo.fill(nombre)
    campo.press("Enter")
    expect(page.get_by_role("status")).to_have_text("Cliente guardado")

    filas = db.execute(
        "SELECT nombre FROM clientes WHERE nombre = %s", (nombre,)
    ).fetchall()
    assert filas == [(nombre,)]
