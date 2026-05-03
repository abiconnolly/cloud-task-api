# Cloud-Based Task API

A REST API built with Python, Flask and SQLAlchemy. It supports CRUD operations for tasks, input validation, structured JSON error responses and database-backed storage.

## Project Overview

This project is a small backend service that manages a list of tasks through API requests. It works like the server-side part of a to-do application: there is no frontend interface, but another app, website, or tool can send requests to create, view, update or delete tasks.

The API supports standard CRUD operations:

- Create a new task
- Read all tasks or a single task
- Update task details such as status or priority
- Delete a task

The project demonstrates core backend engineering concepts including REST API design, JSON request handling, input validation, structured error responses, database-backed storage and endpoint testing.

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
  -d '{"title":"Write API documentation","priority":"high","status":"todo"}'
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

The tests check the health endpoint, task creation, validation errors, listing tasks, updating tasks and deleting tasks.

## Deploy

For Render:

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Add a `DATABASE_URL` environment variable if using a managed PostgreSQL database.

## Notes

If deployed with local SQLite only, data may not persist after redeploys on some cloud platforms. For a genuinely persistent cloud database, connect a managed PostgreSQL database and set `DATABASE_URL`.

