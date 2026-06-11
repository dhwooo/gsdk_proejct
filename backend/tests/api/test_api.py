from fastapi.testclient import TestClient

from app.main import app
from drivers import factory

client = TestClient(app)


def setup_function():
    factory.get_device_driver().reset()


def test_device_info():
    res = client.get("/api/device/info")
    assert res.status_code == 200
    body = res.json()
    assert body["mode"] == "mock"
    assert body["info"]["connected"] is True


def test_user_crud_via_api():
    res = client.post("/api/users", json={"user_id": "1001", "name": "홍길동"})
    assert res.status_code == 201

    res = client.get("/api/users")
    assert [u["user_id"] for u in res.json()["users"]] == ["1001"]

    res = client.delete("/api/users/1001")
    assert res.status_code == 204
    assert client.get("/api/users").json()["users"] == []


def test_duplicate_user_409():
    client.post("/api/users", json={"user_id": "1001", "name": "홍길동"})
    res = client.post("/api/users", json={"user_id": "1001", "name": "중복"})
    assert res.status_code == 409


def test_unknown_user_404():
    res = client.get("/api/users/nope")
    assert res.status_code == 404


def test_card_flow_via_api():
    client.post("/api/users", json={"user_id": "1001", "name": "홍길동"})

    res = client.post("/api/cards/scan")
    card_id = res.json()["card_id"]
    assert card_id.startswith("CARD-")

    res = client.post("/api/users/1001/cards", json={"card_id": card_id})
    assert res.status_code == 201
    assert card_id in res.json()["card_ids"]

    res = client.delete(f"/api/users/1001/cards/{card_id}")
    assert res.status_code == 200
    assert res.json()["card_ids"] == []


def test_face_flow_via_api():
    client.post("/api/users", json={"user_id": "1001", "name": "홍길동"})

    res = client.post("/api/users/1001/face")
    assert res.status_code == 201
    assert res.json()["has_face"] is True

    res = client.delete("/api/users/1001/face")
    assert res.status_code == 200
    assert res.json()["has_face"] is False
