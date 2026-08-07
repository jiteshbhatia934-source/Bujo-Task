from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_task_lifecycle():
    # 1. Create a project first (tasks require a valid project_id)
    proj_res = client.post("/api/v1/projects/", json={
        "name": "Project for Task Tests",
        "description": "Temporary project",
        "status": "In Progress"
    })
    assert proj_res.status_code == 201
    project_id = proj_res.json()["id"]

    # 2. Create a task with valid schema values ("High", "Pending")
    task_payload = {
        "title": "Automated Test Task",
        "description": "Testing task CRUD workflow",
        "priority": "High",
        "status": "Pending",
        "project_id": project_id
    }
    task_res = client.post("/api/v1/tasks/", json=task_payload)
    assert task_res.status_code == 201
    created_task = task_res.json()
    assert created_task["title"] == task_payload["title"]
    task_id = created_task["id"]

    # 3. List tasks
    list_res = client.get(f"/api/v1/tasks/?project_id={project_id}")
    assert list_res.status_code == 200
    assert any(t["id"] == task_id for t in list_res.json())

    # 4. Clean up
    client.delete(f"/api/v1/tasks/{task_id}")
    client.delete(f"/api/v1/projects/{project_id}")
