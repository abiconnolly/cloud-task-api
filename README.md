# Cloud-Based Task API

A REST API built with Python, Flask and SQLAlchemy. It supports CRUD operations for tasks, input validation, structured JSON error responses and database-backed persistence.

## Tech stack

- Python
- Flask
- SQLAlchemy
- SQLite locally
- PostgreSQL-compatible deployment via `DATABASE_URL`
- Gunicorn for production serving
- Pytest for endpoint tests

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/tasks` | List all tasks |
| GET | `/tasks?status=todo` | Filter tasks by status |
| POST | `/tasks` | Create a task |
| GET | `/tasks/<id>` | Get a task |
| PATCH | `/tasks/<id>` | Update a task |
| DELETE | `/tasks/<id>` | Delete a task |

## Example request

```bash
curl -X POST http://localhost:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Prepare Amazon OA","priority":"high","status":"todo"}'
```

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open:

```text
http://localhost:5000/health
```

## Run tests

```bash
pytest
```

## Deploy

For Render:

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Add a `DATABASE_URL` environment variable if using a managed PostgreSQL database.

## Notes

If deployed with local SQLite only, data may not persist after redeploys on some cloud platforms. For a genuinely persistent cloud database, connect a managed PostgreSQL database and set `DATABASE_URL`.
