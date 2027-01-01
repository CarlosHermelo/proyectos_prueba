import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import psycopg
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://clientes:clientes@localhost:5432/clientes"
)

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS clientes (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                nombre TEXT NOT NULL,
                creado_en TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/", response_class=HTMLResponse)
def pagina(request: Request, guardado: bool = False):
    return templates.TemplateResponse(request, "index.html", {"guardado": guardado})


@app.post("/", response_class=HTMLResponse)
def guardar(request: Request, nombre: Annotated[str, Form()] = ""):
    nombre = nombre.strip()
    # Postgres no admite el carácter nulo en columnas de texto.
    if not nombre or "\x00" in nombre:
        return templates.TemplateResponse(
            request,
            "index.html",
            {"error": "Ingresá un nombre válido"},
            status_code=422,
        )
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("INSERT INTO clientes (nombre) VALUES (%s)", (nombre,))
    # Redirigir evita que recargar la página guarde el cliente dos veces.
    return RedirectResponse("/?guardado=true", status_code=303)
