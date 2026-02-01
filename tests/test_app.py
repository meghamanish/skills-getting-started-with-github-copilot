import copy

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities


@pytest.fixture(autouse=True)
def restore_activities():
    """Backup and restore the in-memory activities dict for each test."""
    backup = copy.deepcopy(activities)
    try:
        yield
    finally:
        activities.clear()
        activities.update(backup)


def test_get_activities_returns_activities():
    client = TestClient(app)
    resp = client.get("/activities")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data


def test_signup_adds_participant():
    client = TestClient(app)
    resp = client.post("/activities/Chess%20Club/signup?email=tester@example.com")
    assert resp.status_code == 200
    assert resp.json()["message"].startswith("Signed up tester@example.com")
    # Confirm participant exists in activities
    assert "tester@example.com" in activities["Chess Club"]["participants"]


def test_signup_duplicate_returns_400():
    client = TestClient(app)
    # First signup
    resp1 = client.post("/activities/Chess%20Club/signup?email=dup@example.com")
    assert resp1.status_code == 200
    # Second signup should fail
    resp2 = client.post("/activities/Chess%20Club/signup?email=dup@example.com")
    assert resp2.status_code == 400
    assert resp2.json()["detail"] == "Student already signed up for this activity"


def test_signup_nonexistent_activity_404():
    client = TestClient(app)
    resp = client.post("/activities/Nope/signup?email=ghost@example.com")
    assert resp.status_code == 404


def test_unregister_removes_participant():
    client = TestClient(app)
    # Ensure added participant
    client.post("/activities/Chess%20Club/signup?email=remove_me@example.com")
    assert "remove_me@example.com" in activities["Chess Club"]["participants"]
    # Unregister
    resp = client.delete(
        "/activities/Chess%20Club/participants?email=remove_me@example.com"
    )
    assert resp.status_code == 200
    assert "Unregistered remove_me@example.com" in resp.json()["message"]
    assert "remove_me@example.com" not in activities["Chess Club"]["participants"]


def test_unregister_nonexistent_returns_404():
    client = TestClient(app)
    resp = client.delete(
        "/activities/Chess%20Club/participants?email=nope@example.com"
    )
    assert resp.status_code == 404


def test_delete_nonexistent_activity_404():
    client = TestClient(app)
    resp = client.delete(
        "/activities/Nope/participants?email=someone@example.com"
    )
    assert resp.status_code == 404
