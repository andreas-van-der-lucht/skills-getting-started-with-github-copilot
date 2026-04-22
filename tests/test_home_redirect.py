"""Tests for GET / endpoint"""

import pytest


def test_home_page_redirects_to_static_interface(client):
    """
    Test that the home page redirects to the static interface.
    
    Arrange: Initialize test client, set follow_redirects=False to capture redirect
    Act: GET request to /
    Assert: Status 307 or 302 (redirect), location header points to /static/index.html
    """
    # Arrange
    # follow_redirects=False is default for TestClient, so redirect responses are not followed

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code in (307, 302), f"Expected redirect status (307 or 302), got {response.status_code}"
    
    # Check redirect location
    assert "location" in response.headers or "Location" in response.headers
    location = response.headers.get("location") or response.headers.get("Location")
    
    assert location == "/static/index.html", f"Expected redirect to /static/index.html, got {location}"


def test_following_redirect_leads_to_static_files(client):
    """
    Test that following the redirect from / successfully reaches the static interface.
    
    Arrange: Initialize test client
    Act: GET request to / with follow_redirects=True
    Assert: Final response status is 200 (or successful), content is HTML
    """
    # Arrange
    # follow_redirects=True means the client will follow the redirect

    # Act
    response = client.get("/", follow_redirects=True)

    # Assert
    # The redirect should lead to a successful response
    assert response.status_code == 200
    
    # Verify it's HTML content (index.html)
    assert "text/html" in response.headers.get("content-type", "").lower()
