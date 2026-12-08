"""Backend tests for the Mergington High School Activities API.

Uses the AAA (Arrange-Act-Assert) pattern and FastAPI TestClient.

Run with: pytest
"""

from fastapi.testclient import TestClient

from src.app import app


client = TestClient(app)


def test_root_serves_homepage():
    # Arrange - nothing to set up
    # Act
    response = client.get("/")
    # Assert
    assert response.status_code == 200


def test_get_activities_returns_all():
    # Arrange - the app starts with the seeded activities
    # Act
    response = client.get("/activities")
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 12
    assert "Chess Club" in data
    assert "Science Club" in data
    assert "Music Band" in data


def test_signup_success():
    # Arrange
    email = "test-signup@mergington.edu"
    activity = "Science Club"
    # Act
    response = client.post(f"/activities/{activity}/signup", params={"email": email})
def test_signup_duplicate_returns_400():
    # Arrange - michael is already signed up for Chess Club
    from fastapi import HTTPException
    from src.app import signup_for_activity
    # Act - try to sign up michael again
    raised = False
    try:
        signup_for_activity("Chess Club", "michael@mergington.edu")
    except HTTPException as exc:
        raised = True
        # Assert - duplicate signup is rejected with 400
        assert exc.status_code == 400
        assert exc.detail == "Student is already signed up"
    # Assert - the duplicate signup must raise 400
    assert raised


def test_unregister_success():
    # Arrange - sign up a fresh student first
    email = "test-unregister@mergington.edu"
    activity = "Math Club"
    signup = client.post(f"/activities/{activity}/signup", params={"email": email})
    assert signup.status_code == 200
    # Act
    response = client.delete(f"/activities/{activity}/unregister", params={"email": email})
    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from {activity}"}
    data = client.get("/activities").json()
    assert email not in data[activity]["participants"]


def test_unregister_not_signed_up_returns_404():
    # Arrange - this email is not signed up for Chess Club
    email = "nobody@mergington.edu"
    activity = "Chess Club"
    # Act
    response = client.delete(f"/activities/{activity}/unregister", params={"email": email})
    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Student is not signed up for this activity"}


def test_unregister_unknown_activity_returns_404():
    # Arrange
    email = "someone@mergington.edu"
    activity = "No Such Club"
    # Act
    response = client.delete(f"/activities/{activity}/unregister", params={"email": email})
    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
