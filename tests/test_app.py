import pytest
from app import create_app, db

@pytest.fixture()
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.app_context():
        db.create_all()

    return app.test_client()

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"

def test_create_task(client):
    response = client.post("/tasks", json={
        "title": "Prepare Amazon application",
        "priority": "high",
        "status": "todo"
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data["title"] == "Prepare Amazon application"
    assert data["priority"] == "high"

def test_create_task_requires_title(client):
    response = client.post("/tasks", json={"priority": "high"})
    assert response.status_code == 400
    assert "error" in response.get_json()

def test_list_tasks(client):
    client.post("/tasks", json={"title": "Task one"})
    response = client.get("/tasks")
    assert response.status_code == 200
    assert len(response.get_json()) == 1

def test_update_task(client):
    created = client.post("/tasks", json={"title": "Task one"}).get_json()
    response = client.patch(f"/tasks/{created['id']}", json={"status": "done"})
    assert response.status_code == 200
    assert response.get_json()["status"] == "done"

def test_delete_task(client):
    created = client.post("/tasks", json={"title": "Task one"}).get_json()
    response = client.delete(f"/tasks/{created['id']}")
    assert response.status_code == 200
    assert response.get_json()["message"] == "Task deleted"
