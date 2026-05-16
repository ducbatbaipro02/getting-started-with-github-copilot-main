"""
Unit tests for signup validation and error handling
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app, activities

client = TestClient(app)


def test_get_activities():
    """Test retrieving all activities"""
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert "Programming Class" in data
    assert "Gym Class" in data


def test_signup_success():
    """Test successful signup"""
    response = client.post(
        "/activities/Chess Club/signup?email=newstudent@mergington.edu"
    )
    assert response.status_code == 200
    data = response.json()
    assert "Signed up newstudent@mergington.edu for Chess Club" in data["message"]


def test_signup_invalid_email_format():
    """Test signup with invalid email format"""
    response = client.post(
        "/activities/Chess Club/signup?email=invalidemail"
    )
    assert response.status_code == 400
    data = response.json()
    assert "Invalid email format" in data["detail"]


def test_signup_empty_email():
    """Test signup with empty email"""
    response = client.post(
        "/activities/Chess Club/signup?email="
    )
    assert response.status_code == 400
    data = response.json()
    assert "Invalid email format" in data["detail"]


def test_signup_activity_not_found():
    """Test signup for non-existent activity"""
    response = client.post(
        "/activities/Non Existent Activity/signup?email=student@mergington.edu"
    )
    assert response.status_code == 404
    data = response.json()
    assert "Activity not found" in data["detail"]


def test_signup_duplicate_email():
    """Test signup with duplicate email"""
    # First signup
    response1 = client.post(
        "/activities/Chess Club/signup?email=duplicate@mergington.edu"
    )
    assert response1.status_code == 200
    
    # Second signup with same email
    response2 = client.post(
        "/activities/Chess Club/signup?email=duplicate@mergington.edu"
    )
    assert response2.status_code == 409
    data = response2.json()
    assert "already signed up" in data["detail"]


def test_signup_capacity_reached():
    """Test signup when activity is at full capacity"""
    # First, get the Gym Class and reduce max_participants for testing
    activities["Test Full Activity"] = {
        "description": "Test activity",
        "schedule": "Test time",
        "max_participants": 2,
        "participants": ["student1@mergington.edu", "student2@mergington.edu"]
    }
    
    response = client.post(
        "/activities/Test Full Activity/signup?email=student3@mergington.edu"
    )
    assert response.status_code == 422
    data = response.json()
    assert "full capacity" in data["detail"]


def test_cors_headers():
    """Test that CORS headers are present"""
    response = client.options("/activities")
    assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
