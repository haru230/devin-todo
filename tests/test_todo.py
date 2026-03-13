"""
[Tester] Test suite for the Todo API.
Tests all CRUD endpoints and verifies correct behavior.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# [Coder] Round 2 fix: use in-memory SQLite with StaticPool so all connections
# share the same database (fixes "no such table" error from Round 1 feedback).
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    """Create tables before each test and drop them after."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


class TestRootEndpoint:
    """[Tester] Test the health check endpoint."""

    def test_root(self):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Todo List API is running" in data["message"]


class TestCreateTodo:
    """[Tester] Test POST /todos endpoint."""

    def test_create_todo_success(self):
        response = client.post("/todos", json={
            "title": "Buy groceries",
            "description": "Milk, eggs, bread",
        })
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Buy groceries"
        assert data["description"] == "Milk, eggs, bread"
        assert data["completed"] is False
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_todo_minimal(self):
        response = client.post("/todos", json={"title": "Simple task"})
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Simple task"
        assert data["description"] is None

    def test_create_todo_empty_title(self):
        response = client.post("/todos", json={"title": ""})
        assert response.status_code == 422

    def test_create_todo_no_title(self):
        response = client.post("/todos", json={"description": "No title given"})
        assert response.status_code == 422


class TestListTodos:
    """[Tester] Test GET /todos endpoint."""

    def test_list_empty(self):
        response = client.get("/todos")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_after_create(self):
        client.post("/todos", json={"title": "Task 1"})
        client.post("/todos", json={"title": "Task 2"})
        response = client.get("/todos")
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_list_filter_completed(self):
        client.post("/todos", json={"title": "Done", "completed": True})
        client.post("/todos", json={"title": "Not done", "completed": False})
        response = client.get("/todos?completed=true")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Done"


class TestGetTodo:
    """[Tester] Test GET /todos/{id} endpoint."""

    def test_get_existing(self):
        create_resp = client.post("/todos", json={"title": "Test item"})
        todo_id = create_resp.json()["id"]
        response = client.get(f"/todos/{todo_id}")
        assert response.status_code == 200
        assert response.json()["title"] == "Test item"

    def test_get_not_found(self):
        response = client.get("/todos/9999")
        assert response.status_code == 404


class TestUpdateTodo:
    """[Tester] Test PUT /todos/{id} endpoint."""

    def test_update_title(self):
        create_resp = client.post("/todos", json={"title": "Old title"})
        todo_id = create_resp.json()["id"]
        response = client.put(f"/todos/{todo_id}", json={"title": "New title"})
        assert response.status_code == 200
        assert response.json()["title"] == "New title"

    def test_update_completed(self):
        create_resp = client.post("/todos", json={"title": "Task"})
        todo_id = create_resp.json()["id"]
        response = client.put(f"/todos/{todo_id}", json={"completed": True})
        assert response.status_code == 200
        assert response.json()["completed"] is True

    def test_update_updates_timestamp(self):
        """[Tester] Verify that updated_at changes when a todo is modified."""
        import time
        create_resp = client.post("/todos", json={"title": "Timestamp test"})
        todo_id = create_resp.json()["id"]
        original_updated = create_resp.json()["updated_at"]
        time.sleep(1.1)  # Ensure time difference
        update_resp = client.put(f"/todos/{todo_id}", json={"title": "Updated title"})
        new_updated = update_resp.json()["updated_at"]
        assert new_updated != original_updated, (
            f"[Tester BUG REPORT] updated_at was NOT changed after update! "
            f"original={original_updated}, new={new_updated}"
        )

    def test_update_not_found(self):
        response = client.put("/todos/9999", json={"title": "Nope"})
        assert response.status_code == 404


class TestDeleteTodo:
    """[Tester] Test DELETE /todos/{id} endpoint."""

    def test_delete_existing(self):
        create_resp = client.post("/todos", json={"title": "To delete"})
        todo_id = create_resp.json()["id"]
        response = client.delete(f"/todos/{todo_id}")
        assert response.status_code == 204
        # Verify it's gone
        get_resp = client.get(f"/todos/{todo_id}")
        assert get_resp.status_code == 404

    def test_delete_not_found(self):
        response = client.delete("/todos/9999")
        assert response.status_code == 404
