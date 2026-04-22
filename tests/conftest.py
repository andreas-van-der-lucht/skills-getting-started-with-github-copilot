"""Pytest configuration and shared fixtures for FastAPI tests"""

import pytest
from fastapi.testclient import TestClient
from copy import deepcopy
import sys
from pathlib import Path

# Add src directory to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from app import app, activities


@pytest.fixture
def original_activities():
    """Store a deep copy of the original activities state"""
    return deepcopy(activities)


@pytest.fixture
def client(original_activities):
    """
    Provide a TestClient for the FastAPI app.
    
    After each test, reset the activities dict to its original state
    to prevent test pollution from the in-memory database.
    Arrange: Initialize the test client and state.
    """
    yield TestClient(app)
    
    # Reset activities to original state after test completes
    activities.clear()
    activities.update(deepcopy(original_activities))


@pytest.fixture
def sample_email():
    """
    Arrange: Provide a standard test email for signup/unregister tests.
    """
    return "test@mergington.edu"


@pytest.fixture
def activity_names():
    """
    Arrange: Provide the list of valid activity names available in the app.
    """
    return list(activities.keys())
