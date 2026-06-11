from fastapi.testclient import TestClient

from app.main import app
from drivers import factory

client = TestClient(app)


def setup_function():
    factory.get_device_driver().reset()


def test_simulate_card_success():
    client.post("/api/users", json={"user_id": "1001", "name": "홍길동"})
    client.post("/api/users/1001/cards", json={"card_id": "CARD-0001"})

    res = client.post("/api/events/simulate/card", json={"card_id": "CARD-0001"})
    assert res.status_code == 200
    assert res.json()["type"] == "AUTH_SUCCESS_CARD"
    assert res.json()["user_id"] == "1001"


def test_simulate_card_fail_unregistered():
    res = client.post("/api/events/simulate/card", json={"card_id": "CARD-9999"})
    assert res.json()["type"] == "AUTH_FAIL_CARD"


def test_simulate_face():
    client.post("/api/users", json={"user_id": "1001", "name": "홍길동"})
    client.post("/api/users/1001/face")

    res = client.post("/api/events/simulate/face", json={"user_id": "1001"})
    assert res.json()["type"] == "AUTH_SUCCESS_FACE"


def test_event_history():
    client.post("/api/events/simulate/card", json={"card_id": "CARD-9999"})
    res = client.get("/api/events/history")
    assert res.status_code == 200
    assert len(res.json()["events"]) == 1
