import subprocess
import sys
import time
import urllib.request

import psycopg
import pytest

from app.main import DATABASE_URL

PUERTO = 8123


@pytest.fixture
def db():
    with psycopg.connect(DATABASE_URL, autocommit=True) as conn:
        yield conn


@pytest.fixture(scope="session")
def servidor():
    """Levanta la app real con uvicorn y devuelve su URL."""
    url = f"http://127.0.0.1:{PUERTO}"
    proceso = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(PUERTO)]
    )
    try:
        for _ in range(60):
            if proceso.poll() is not None:
                pytest.fail("La app terminó antes de responder")
            try:
                urllib.request.urlopen(url, timeout=1)
                break
            except OSError:
                time.sleep(0.5)
        else:
            pytest.fail("La app no respondió a tiempo")
        yield url
    finally:
        proceso.terminate()
        proceso.wait(timeout=10)
