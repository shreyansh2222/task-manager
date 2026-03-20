# Task Manager API + UI (Full Stack Python)

## Project Overview
This is a simple production-ready task manager system with:
- A FastAPI backend (async) using SQLAlchemy ORM + SQLite
- A vanilla HTML/CSS/JavaScript frontend that calls the backend API

It includes strict input validation, consistent error responses, CORS support, and robust handling of common edge cases (invalid JSON, missing fields, invalid IDs, DB failures, and unexpected server errors).

## Tech Stack
- Backend: `FastAPI` (async), `SQLAlchemy` ORM (async), `SQLite` (file-based), `Pydantic` (validation)
- Frontend: `HTML`, `CSS`, `Vanilla JavaScript` (no frameworks)

## Project Structure
```
task-manager/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   ├── routes/
│   │   └── task_routes.py
│   ├── core/
│   │   └── config.py
│   └── utils/
│       └── validators.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
└── README.md
```

## Backend Setup (FastAPI)
1. Prerequisite: Python 3.10+ recommended
2. Install dependencies (local):
   ```powershell
   py -m pip install fastapi "uvicorn[standard]" sqlalchemy aiosqlite
   ```
   (For deployment, use `requirements.txt` at the project root.)
3. Run the backend (from the project root):
   ```powershell
   py -m uvicorn backend.main:app --reload --port 8000
   ```
4. On startup, the backend auto-creates the SQLite database/tables if they do not exist.

Environment variables (optional):
- `SQLITE_DB_PATH` (default: `task_manager.db`)

## Frontend Run Steps (Vanilla JS)
1. Run a local static server (so the browser treats it as HTTP and allows CORS requests):
   ```powershell
   cd .\frontend
   py -m http.server 5500
   ```
2. Open: `http://localhost:5500`

The frontend defaults to calling the backend at:
- `http://localhost:8000`

If needed, override in your browser console before loading the app:
- `window.TASK_MANAGER_API_BASE_URL = "http://localhost:8000"`

## API Documentation

### Error Response Shape
All error responses are consistent:
```json
{
  "success": false,
  "error": "message"
}
```

### POST `/tasks`
Create a task.

Request body:
```json
{
  "title": "string (required, max 255, cannot be empty/whitespace)",
  "description": "string (optional, max 1000)"
}
```

Response: created task object.

### GET `/tasks`
Returns all tasks sorted by `created_at DESC`.

Response: `TaskResponse[]`

### PUT `/tasks/{id}`
Update task status.

Request body:
```json
{
  "status": "pending | completed"
}
```

Behavior:
- Returns `404` if the task does not exist (including negative IDs).

### DELETE `/tasks/{id}`
Delete a task.

Behavior:
- Returns `404` if the task does not exist (including negative IDs).

## Example Requests

Create:
```powershell
curl -X POST http://localhost:8000/tasks `
  -H "Content-Type: application/json" `
  -d "{\"title\":\"Buy milk\",\"description\":\"2%\"}"
```

List:
```powershell
curl http://localhost:8000/tasks
```

Mark complete (id = 1):
```powershell
curl -X PUT http://localhost:8000/tasks/1 `
  -H "Content-Type: application/json" `
  -d "{\"status\":\"completed\"}"
```

Delete (id = 1):
```powershell
curl -X DELETE http://localhost:8000/tasks/1
```

