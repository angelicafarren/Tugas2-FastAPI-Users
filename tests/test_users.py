from fastapi.testclient import TestClient
from main import app, users_db

client = TestClient(app)

def test_crud_flow():
    users_db.clear()

    res = client.post("/users", json={
        "username": "admin01",
        "email": "admin@mail.com",
        "password": "Admin@123",
        "role": "admin"
    })
    assert res.status_code == 201
    admin_id = res.json()["id"]

    res = client.post("/users", json={
        "username": "staff01",
        "email": "staff@mail.com",
        "password": "Staff@123",
        "role": "staff"
    })
    assert res.status_code == 201
    staff_id = res.json()["id"]

    res = client.get("/users", auth=("admin01", "Admin@123"))
    assert res.status_code == 200
    assert len(res.json()) == 2

    res = client.get("/users", auth=("staff01", "Staff@123"))
    assert res.status_code == 403
