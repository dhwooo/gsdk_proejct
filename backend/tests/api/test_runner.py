from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_list_tests():
    res = client.get("/api/tests")
    assert res.status_code == 200
    tests = res.json()["tests"]
    assert any("test_card.py" in t for t in tests)
    assert any("test_face.py" in t for t in tests)


def test_run_single_test():
    res = client.post(
        "/api/tests/run",
        json={"node_ids": ["tests/unit/test_card.py::test_scan_card_returns_card_id"]},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["summary"]["passed"] == 1
    assert body["results"][0]["outcome"] == "passed"


def test_run_by_marker():
    res = client.post("/api/tests/run", json={"node_ids": [], "marker": "face"})
    assert res.status_code == 200
    assert res.json()["summary"]["passed"] >= 6


def test_run_returns_returncode_zero_on_success():
    res = client.post(
        "/api/tests/run",
        json={"node_ids": ["tests/unit/test_card.py::test_scan_card_returns_card_id"]},
    )
    assert res.status_code == 200
    assert res.json()["returncode"] == 0


def test_run_rejects_node_ids_outside_unit():
    res = client.post(
        "/api/tests/run",
        json={"node_ids": ["tests/api/test_health.py::test_health"]},
    )
    assert res.status_code == 400
    assert "tests/unit" in res.json()["detail"]
