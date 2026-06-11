from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_menu_has_all_categories():
    res = client.get("/api/menu")
    assert res.status_code == 200
    ids = [c["id"] for c in res.json()["menu"]]
    required = [
        "connect", "network", "user", "card", "face", "finger", "auth",
        "event", "access", "schedule", "tna", "display", "time",
        "wiegand", "trigger", "system", "biostar",
    ]
    assert ids == required


def test_card_and_face_panels_are_implemented():
    menu = client.get("/api/menu").json()["menu"]
    panels = {
        child["id"]: child.get("panel")
        for cat in menu
        for child in cat.get("children", [])
    }
    assert panels["card-auth"] == "card"
    assert panels["face-auth"] == "face"
    assert panels["users"] == "users"
