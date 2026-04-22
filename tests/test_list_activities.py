"""Tests for GET /activities endpoint"""

import pytest


def test_retrieve_all_activities_successfully(client):
    """
    Test retrieving all activities from the API.
    
    Arrange: Initialize the test client (provided by fixture)
    Act: GET request to /activities
    Assert: Status 200, response contains 9 activities, each has required fields
    """
    # Arrange
    expected_activity_count = 9
    required_fields = {"description", "schedule", "max_participants", "participants"}

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    
    activities_data = response.json()
    assert isinstance(activities_data, dict)
    assert len(activities_data) == expected_activity_count
    
    # Verify each activity has required fields
    for activity_name, activity_details in activities_data.items():
        assert isinstance(activity_name, str)
        assert activity_name  # name should not be empty
        assert isinstance(activity_details, dict)
        
        # Check all required fields are present
        for field in required_fields:
            assert field in activity_details, f"Activity {activity_name} missing field: {field}"
        
        # Verify field types
        assert isinstance(activity_details["description"], str)
        assert isinstance(activity_details["schedule"], str)
        assert isinstance(activity_details["max_participants"], int)
        assert isinstance(activity_details["participants"], list)


def test_activities_response_includes_known_activities(client):
    """
    Test that the response includes the expected activities.
    
    Arrange: Initialize the test client
    Act: GET request to /activities
    Assert: Response includes specific known activities like Chess Club, Programming Class, etc.
    """
    # Arrange
    expected_activities = {
        "Chess Club",
        "Programming Class",
        "Gym Class",
        "Basketball Team",
        "Soccer Club",
        "Drama Club",
        "Art Club",
        "Debate Club",
        "Science Club"
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    activities_data = response.json()
    actual_activities = set(activities_data.keys())
    
    assert actual_activities == expected_activities
