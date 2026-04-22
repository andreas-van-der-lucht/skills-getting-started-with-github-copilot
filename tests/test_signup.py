"""Tests for POST /activities/{activity_name}/signup endpoint"""

import pytest


def test_student_signs_up_for_activity_successfully(client, sample_email):
    """
    Test a student successfully signing up for an activity.
    
    Arrange: Set up test client and sample email
    Act: POST to /activities/{activity_name}/signup?email={email}
    Assert: Status 200, success message, participant count incremented
    """
    # Arrange
    activity_name = "Chess Club"
    email = sample_email
    
    # Get initial participant count
    activities_before = client.get("/activities").json()
    initial_count = len(activities_before[activity_name]["participants"])

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert email in data["message"]
    assert activity_name in data["message"]
    
    # Verify participant count incremented
    activities_after = client.get("/activities").json()
    final_count = len(activities_after[activity_name]["participants"])
    assert final_count == initial_count + 1
    assert email in activities_after[activity_name]["participants"]


def test_signup_for_nonexistent_activity_returns_404(client, sample_email):
    """
    Test attempting to sign up for a non-existent activity.
    
    Arrange: Invalid activity name
    Act: POST to /activities/NonExistent/signup?email={email}
    Assert: Status 404, error message indicates activity not found
    """
    # Arrange
    activity_name = "NonExistent Activity"
    email = sample_email

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "not found" in data["detail"].lower()


def test_student_already_signed_up_returns_400(client, sample_email):
    """
    Test attempting to sign up a student who is already signed up.
    
    Arrange: Sign up a student once, prepare for second signup
    Act: POST twice to the same activity with the same email
    Assert: First request succeeds (200), second request fails (400) with appropriate error message
    """
    # Arrange
    activity_name = "Chess Club"
    email = sample_email

    # Act - First signup (should succeed)
    response1 = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert first signup succeeds
    assert response1.status_code == 200

    # Act - Second signup (should fail)
    response2 = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert second signup fails
    assert response2.status_code == 400
    data = response2.json()
    assert "detail" in data
    assert "already signed up" in data["detail"].lower()


def test_multiple_students_can_sign_up_for_same_activity(client):
    """
    Test that multiple different students can sign up for the same activity.
    
    Arrange: Prepare multiple distinct emails
    Act: POST signup requests from different students for the same activity
    Assert: All requests succeed and participants list contains all emails
    """
    # Arrange
    activity_name = "Programming Class"
    emails = ["student1@mergington.edu", "student2@mergington.edu", "student3@mergington.edu"]
    
    initial_activities = client.get("/activities").json()
    initial_count = len(initial_activities[activity_name]["participants"])

    # Act & Assert
    for email in emails:
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert response.status_code == 200

    # Verify all students are now signed up
    final_activities = client.get("/activities").json()
    final_participants = final_activities[activity_name]["participants"]
    
    assert len(final_participants) == initial_count + len(emails)
    for email in emails:
        assert email in final_participants
