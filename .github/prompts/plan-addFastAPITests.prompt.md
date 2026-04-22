# Plan: Add Backend FastAPI Tests

## TL;DR
Add comprehensive pytest-based tests for the FastAPI High School Management System API. Organize tests by endpoint (one file per feature), use fixtures in `conftest.py` for reusable test utilities, and ensure pytest dependencies are in requirements.txt. Tests will cover both happy paths and error cases for all 4 endpoints.

## Steps

### Phase 1: Setup & Dependencies
1. Update `requirements.txt` to include testing dependencies: `pytest`, `pytest-asyncio` (if async tests needed), and `httpx` (already listed but confirm)
   - *Note: httpx already in requirements.txt, but pytest needs to be added*

### Phase 2: Create Fixtures (conftest.py)
2. Create `tests/conftest.py` with:
   - `app` fixture: FastAPI test app instance
   - `client` fixture: TestClient for making requests
   - `sample_email` fixture: Standard test email
   - `activity_names` fixture: List of valid activity names from the app
   - Setup/teardown to reset app state between tests (important since app uses in-memory storage)

### Phase 3: Endpoint-Specific Test Files
3. **`tests/test_list_activities.py`** — GET /activities endpoint
   - **Test: Retrieve all activities successfully**
     - *Arrange*: Initialize the test client
     - *Act*: GET request to `/activities`
     - *Assert*: Status 200, response contains 9 activities, each has required fields (name, description, schedule, max_participants, current_participants)
   
4. **`tests/test_signup.py`** — POST /activities/{activity_name}/signup endpoint
   - **Test: Student signs up for activity (happy path)**
     - *Arrange*: Set up test client and sample email
     - *Act*: POST to `/activities/{activity_name}/signup?email={email}`
     - *Assert*: Status 200, success message, participant count incremented
   - **Test: Activity not found**
     - *Arrange*: Invalid activity name
     - *Act*: POST to `/activities/NonExistent/signup?email={email}`
     - *Assert*: Status 404/400, error message
   - **Test: Student already signed up**
     - *Arrange*: Sign up student once, attempt signup again
     - *Act*: POST twice to same activity with same email
     - *Assert*: First request succeeds (200), second request fails (400), error message indicates already signed up
   
5. **`tests/test_unregister.py`** — DELETE /activities/{activity_name}/signup endpoint
   - **Test: Student unregisters from activity (happy path)**
     - *Arrange*: Sign up a student first via POST, get initial participant count
     - *Act*: DELETE from `/activities/{activity_name}/signup?email={email}`
     - *Assert*: Status 200, success message, participant count decremented
   - **Test: Activity not found**
     - *Arrange*: Invalid activity name
     - *Act*: DELETE from `/activities/NonExistent/signup?email={email}`
     - *Assert*: Status 404/400, error message
   - **Test: Student not signed up**
     - *Arrange*: Set up test client with email that was never signed up
     - *Act*: DELETE from `/activities/{activity_name}/signup?email={email}`
     - *Assert*: Status 400, error message indicates student not signed up
   
6. **`tests/test_home_redirect.py`** — GET / endpoint
   - **Test: Home page redirects to static interface**
     - *Arrange*: Initialize test client, follow_redirects=False
     - *Act*: GET request to `/`
     - *Assert*: Status 307/302, redirect location points to `/static/index.html`

### Phase 4: Verification
7. Run all tests: `pytest tests/ -v` to ensure all tests pass
8. Check test coverage (optional but recommended): `pytest tests/ --cov=src`
9. Verify tests handle in-memory state properly (no pollution between tests)

## Relevant Files

- `requirements.txt` — Add `pytest` to dev/test dependencies
- `tests/conftest.py` — Create with fixtures for TestClient, sample data, and state reset
- `tests/test_list_activities.py` — GET /activities tests
- `tests/test_signup.py` — POST /activities/{activity_name}/signup tests
- `tests/test_unregister.py` — DELETE /activities/{activity_name}/signup tests
- `tests/test_home_redirect.py` — GET / redirect tests
- `src/app.py` — Reference only, understand app structure and in-memory database initialization

## Verification

1. Run `pytest tests/ -v` — all tests should pass (currently 0 baseline tests → +15-20 tests)
2. Run `pytest tests/test_list_activities.py -v` — verify GET /activities works
3. Run `pytest tests/test_signup.py -v` — verify signup logic and error handling
4. Run `pytest tests/test_unregister.py -v` — verify unregister logic and error handling
5. Run `pytest tests/test_home_redirect.py -v` — verify redirect functionality
6. Verify state isolation: Run `pytest tests/ -v` twice consecutively — results should be identical (app state reset between test runs)

## Testing Pattern: AAA (Arrange-Act-Assert)

All tests will follow the AAA pattern for clear, readable test structure:

- **Arrange**: Set up test data, fixtures, and preconditions (e.g., create a test client, prepare test email)
- **Act**: Execute the code being tested (e.g., call the endpoint)
- **Assert**: Verify the results (e.g., check status code, response data, side effects)

### Example Test Structure (Pseudocode)

```python
def test_signup_success(client, sample_email):
    # Arrange: Set up data
    activity_name = "Chess Club"
    email = sample_email
    
    # Act: Make the signup request
    response = client.post(f"/activities/{activity_name}/signup?email={email}")
    
    # Assert: Verify success
    assert response.status_code == 200
    assert response.json()["message"] == "Successfully signed up"
```

Benefits:
- Clear separation of setup, execution, and verification
- Easy to understand test intent
- Simplifies debugging when tests fail
- Each section has a single responsibility

## Decisions

- **Framework**: FastAPI TestClient with pytest (already have httpx in dependencies)
- **Organization**: One test file per endpoint/feature for clarity
- **Scope**: Comprehensive coverage — all happy paths + error cases
- **Testing Pattern**: AAA (Arrange-Act-Assert) for clear, maintainable test structure
- **In-memory state**: Fixtures must reset app state between tests to prevent test pollution
- **Dependencies**: Add `pytest` to requirements.txt (httpx and FastAPI already present)

## Further Considerations

1. **Async testing** — Check if `app.py` uses async endpoints. If so, may need `pytest-asyncio` marker. Recommendation: Use `@pytest.mark.asyncio` if endpoints are async, or rely on TestClient's synchronous wrapper if not.

2. **Status codes** — The app's actual error handling status codes weren't fully reviewed. During implementation, check `src/app.py` to confirm whether signup errors return 400 (bad request) or custom status codes.

3. **Email validation** — Consider edge cases like empty email, special characters, very long emails. Check if app validates these or if tests should assume valid input.
