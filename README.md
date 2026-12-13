# Microservices Monitoring Platform

A portfolio project using Python 3.11+, FastAPI, SQLAlchemy, SQLite, HTTPX, Jinja2 and JavaScript.

## Features
- Register HTTP microservices and configure health-check path, expected status and timeout.
- Run individual or bulk health checks.
- Record status, HTTP code, response latency and errors.
- Dashboard KPIs, uptime from recorded probes, service status and incident timeline.
- State-change incident history, service pause/resume and delete.
- Demo health endpoints, Swagger docs, Docker and pytest.

## Windows / PowerShell
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```
Dashboard: http://127.0.0.1:8000 | Swagger: http://127.0.0.1:8000/docs

Two demo services are seeded on first startup. Select **Run all checks** to test them.

## Tests
```powershell
pytest -v
```

## Docker
```powershell
docker compose up --build
```

## API
- `GET /api/dashboard`
- `GET, POST /api/services`
- `GET /api/services/{id}`
- `GET /api/services/{id}/checks`
- `POST /api/services/{id}/check`
- `POST /api/checks/run`
- `GET /api/incidents`
- `PATCH /api/services/{id}/toggle`
- `DELETE /api/services/{id}`

## Registration example
```json
{"name":"Inventory API","base_url":"http://127.0.0.1:9001","health_path":"/health","expected_status":200,"timeout_seconds":3}
```

## Notes and production hardening
This demo probes URLs synchronously when a user triggers a check; it does not run a periodic scheduler. Uptime is calculated from stored checks, not a formal SLA window. Before production use, add authentication/RBAC, target-host allow-listing and SSRF protections, HTTPS, background scheduling, alert delivery, OpenTelemetry/Prometheus integration, PostgreSQL, migrations, retention policies and multi-instance coordination. Do not expose the dashboard publicly without access controls.


