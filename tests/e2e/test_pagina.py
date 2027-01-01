import uuid

from playwright.sync_api import Page, expect


def test_enter_guarda_el_cliente(page: Page, servidor):
    page.goto(servidor)
    campo = page.get_by_label("Nombre del cliente")
    campo.fill(f"Cliente e2e {uuid.uuid4()}")
    campo.press("Enter")
    expect(page.get_by_role("status")).to_have_text("Cliente guardado")
    expect(campo).to_have_value("")


def test_nombre_vacio_muestra_error(page: Page, servidor):
    page.goto(servidor)
    page.get_by_label("Nombre del cliente").press("Enter")
    expect(page.get_by_role("alert")).to_have_text("Ingresá un nombre válido")
