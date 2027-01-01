# proyectos_prueba
para probar proyects y hilos

## Alta de clientes

Una página con el campo "Nombre del cliente". Al apretar Enter se guarda en Postgres.

```bash
docker compose up -d --wait
pip install -r requirements-dev.txt
uvicorn app.main:app --reload      # http://localhost:8000
```

La conexión se cambia con la variable `DATABASE_URL`.

### Tests

```bash
playwright install chromium
pytest tests/unit
pytest tests/e2e --video on        # videos en test-results/
pytest tests/integral
```

- **Pull request:** `pr.yml` corre `tests/unit` y `tests/e2e`.
- **Main:** `main.yml` corre `tests/integral`.
