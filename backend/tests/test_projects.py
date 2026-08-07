from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_and_list_projects():
    # 1. Create a project
    payload = {
        "name": "Test Capstone Project",
        "description": "Project created during automated pytest validation",
        "status": "In Progress"
    }
    create_res = client.post("/api/v1/projects/", json=payload)
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["name"] == payload["name"]
    assert "id" in created

    project_id = created["id"]

    # 2. Get list of projects
    list_res = client.get("/api/v1/projects/")
    assert list_res.status_code == 200
    projects = list_res.json()
    assert any(p["id"] == project_id for p in projects)

    # 3. Get single project
    get_res = client.get(f"/api/v1/projects/{project_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == project_id

    # 4. Clean up / Delete project
    del_res = client.delete(f"/api/v1/projects/{project_id}")
    assert del_res.status_code == 204
