import pytest
from fastapi.testclient import TestClient

from src.app import app, activities


client = TestClient(app)


@pytest.fixture(autouse=True)
def restore_activity_participants():
    original_participants = {
        name: list(activity["participants"])
        for name, activity in activities.items()
    }
    yield
    for name, participants in original_participants.items():
        activities[name]["participants"][:] = participants


def test_get_activities():
    # Arrange: no setup is needed.

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert len(response.json()) >= 6


def test_signup_rejects_duplicate_participant():
    # Arrange
    email = "student@mergington.edu"

    # Act
    first = client.post(
        "/activities/Chess Club/signup",
        params={"email": email},
    )
    duplicate = client.post(
        "/activities/Chess Club/signup",
        params={"email": email},
    )

    # Assert
    assert first.status_code == 200
    assert duplicate.status_code == 400
    assert duplicate.json()["detail"] == "Student is already signed up"


def test_signup_rejects_full_activity():
    # Arrange
    activity = activities["Chess Club"]
    activity["participants"][:] = [
        f"student-{index}@mergington.edu"
        for index in range(activity["max_participants"])
    ]

    # Act
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "new-student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Activity is full"


def test_unregister_removes_participant():
    # Arrange
    email = "student@mergington.edu"
    client.post(
        "/activities/Chess Club/signup",
        params={"email": email},
    )

    # Act
    response = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert email not in activities["Chess Club"]["participants"]


def test_unregister_rejects_unknown_participant():
    # Arrange
    email = "unknown@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up"
