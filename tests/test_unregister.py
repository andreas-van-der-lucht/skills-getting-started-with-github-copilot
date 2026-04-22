"""Tests for DELETE /activities/{activity_name}/signup endpoint"""

import pytest


def test_student_unregisters_from_activity_successfully(client, sample_email):
    """
    Test a student successfully unregistering from an activity.
    
    Arrange: Sign up a student first, get initial participant count
    Act: DELETE from /activities/{activity_name}/signup?email={email}
    Assert: Status 200, success message, participant count decremented
    """
    # Arrange
    activity_name = "Soccer Club"
    email = sample_email
    
    # First, sign up the student
    signup_response = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert signup_response.status_code == 200
    
    # Get participant count after signup
    activities_before = client.get("/activities").json()
    count_before_unregister = len(activities_before[activity_name]["participants"])

    # Act
    response = client.delete(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert email in data["message"]
    assert activity_name in data["message"]
    
    # Verify participant count decremented
    activities_after = client.get("/activities").json()
    count_after_unregister = len(activities_after[activity_name]["participants"])
    assert count_after_unregister == count_before_unregister - 1
    assert email not in activities_after[activity_name]["participants"]


def test_unregister_from_nonexistent_activity_returns_404(client, sample_email):
    """
    Test attempting to unregister from a non-existent activity.
    
    Arrange: Invalid activity name
    Act: DELETE from /activities/NonExistent/signup?email={email}
    Assert: Status 404, error message indicates activity not found
    """
    # Arrange
    activity_name = "NonExistent Activity"
    email = sample_email

    # Act
    response = client.delete(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "not found" in data["detail"].lower()


def test_student_not_signed_up_returns_400(client, sample_email):
    """
    Test attempting to unregister a student who is not signed up.
    
    Arrange: No prior signup, student email was never registered
    Act: DELETE from /activities/{activity_name}/signup?email={email}
    Assert: Status 400, error message indicates student not signed up
    """
    # Arrange
    activity_name = "Drama Club"
    email = sample_email

    # Act
    response = client.delete(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "not signed up" in data["detail"].lower()


def test_student_can_signup_again_after_unregistering(client, sample_email):
    """
    Test that a student can sign up again for an activity after unregistering.
    
    Arrange: Sign up, then unregister
    Act: Sign up again
    Assert: All operations succeed
    """
    # Arrange
    activity_name = "Debate Club"
    email = sample_email

    # Act & Assert - First signup
    response1 = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert response1.status_code == 200
    
    # Act & Assert - Unregister
    response2 = client.delete(f"/activities/{activity_name}/signup?email={email}")
    assert response2.status_code == 200
    
    # Act & Assert - Sign up again
    response3 = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert response3.status_code == 200
    
    # Verify student is in participants
    activities = client.get("/activities").json()
    assert email in activities[activity_name]["participants"]


def test_unregister_preserves_other_participants(client):
    """
    Test that unregistering one student doesn't affect other participants.
    
    Arrange: Sign up multiple students for the same activity
    Act: Unregister one student
    Assert: Other students remain in the participants list
    """
    # Arrange
    activity_name = "Art Club"
    students = [
        "student_a@mergington.edu",
        "student_b@mergington.edu",
        "student_c@mergington.edu"
    ]
    
    # Sign up all students
    for email in students:
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert response.status_code == 200

    # Act - Unregister first student
    response = client.delete(f"/activities/{activity_name}/signup?email={students[0]}")
    assert response.status_code == 200

    # Assert - Verify other students remain
    activities = client.get("/activities").json()
    participants = activities[activity_name]["participants"]
    
    assert students[0] not in participants
    assert students[1] in participants
    assert students[2] in participants
