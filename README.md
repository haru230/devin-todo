# Todo List API

A simple Todo List REST API built with **Python FastAPI** and **SQLite**.

## Team Workflow

This project was built using a 3-person team simulation:

| Role | Responsibilities |
|------|-----------------|
| **Architect** | Designed API endpoints, DB schema (`todos` table), and project structure |
| **Coder** | Implemented FastAPI app, SQLAlchemy models, Pydantic schemas, CRUD operations |
| **Tester** | Wrote and executed 16 test cases, performed integration testing via curl |

### Feedback Loop

1. **Round 1**: Tester ran all tests and integration tests against the live server. Found two issues:
   - Test database used file-based SQLite (`test_todos.db`) instead of in-memory — causes leftover files and test isolation issues.
   - `update_todo()` in `crud.py` did not explicitly set `updated_at` timestamp on updates.

2. **Coder Fix**: Applied fixes for both issues:
   - Switched test DB to `sqlite:///:memory:` with `StaticPool` for proper in-memory sharing.
   - Added explicit `updated_at` assignment in `update_todo()`.

3. **Round 2**: Tester re-ran all 16 tests — all passed. In-memory DB fix verified with `StaticPool`, and `updated_at` behavior confirmed correct.

## Project Structure

```
devin-todo/
├── app/
│   ├── __init__.py
│   ├── main.py        # FastAPI application entry point
│   ├── database.py    # SQLAlchemy engine & session configuration
│   ├── models.py      # ORM model (Todo)
│   ├── schemas.py     # Pydantic request/response schemas
│   └── crud.py        # CRUD operations
├── tests/
│   ├── __init__.py
│   └── test_todo.py   # 16 test cases covering all endpoints
├── requirements.txt
├── .gitignore
└── README.md
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `GET` | `/todos` | List all todos (supports `skip`, `limit`, `completed` query params) |
| `GET` | `/todos/{id}` | Get a specific todo by ID |
| `POST` | `/todos` | Create a new todo |
| `PUT` | `/todos/{id}` | Update an existing todo |
| `DELETE` | `/todos/{id}` | Delete a todo |

## Database Schema

**Table: `todos`**

| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer (PK) | Auto-increment primary key |
| `title` | String(200) | Todo title (required) |
| `description` | Text | Optional description |
| `completed` | Boolean | Completion status (default: `false`) |
| `created_at` | DateTime | Creation timestamp (UTC) |
| `updated_at` | DateTime | Last update timestamp (UTC) |

## Quick Start

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

### Run tests

```bash
pytest tests/ -v
```

## Example Usage

```bash
# Create a todo
curl -X POST http://localhost:8000/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy groceries", "description": "Milk, eggs, bread"}'

# List all todos
curl http://localhost:8000/todos

# Update a todo
curl -X PUT http://localhost:8000/todos/1 \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'

# Delete a todo
curl -X DELETE http://localhost:8000/todos/1
```
