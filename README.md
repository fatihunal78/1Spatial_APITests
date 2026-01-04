# 1Spatial Take-Home API Test

API test automation project for ReqRes.in REST API using pytest and requests.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest

# View HTML report
# Open report.html in your browser
```

## Test Coverage

**43 tests** covering **29 endpoints**:
- 14 Public endpoints (GET, POST, PUT, PATCH, DELETE)
- 15 Authorized endpoints (Clerk, Custom endpoints)
- Schema validation tests
- Error handling tests

See test files in `tests/` directory for complete coverage.

## API Limitation & Workaround

### The Limitation

> "Note that the Create and Update functionality will return a valid response, but those created/updated values will not be returned from a GET."

**What this means:**
- POST/PUT/PATCH return valid responses with IDs, timestamps, etc.
- GET requests will **NOT** return created/updated data
- Created resources won't appear in list endpoints
- Updated resources still show original values

### My Workaround Summary

**For CREATE operations (POST):**
- Verify response status code (201 Created)
- Verify response structure (has `id`, `name`, `job`, `createdAt`)
- Verify response data matches request data
- **Do NOT** verify resource exists via GET (it won't)

**For UPDATE operations (PUT/PATCH):**
- Verify response status code (200 OK)
- Verify response structure (has `updatedAt` timestamp)
- Verify response data matches request data
- **Do NOT** verify updated data persists via GET (it won't)

**Example:**
```python
# CORRECT: Verify only the response
response = api_client.post(f"{base_url}/users", json={"name": "John", "job": "Engineer"})
assert response.status_code == 201
assert response.json()["name"] == "John"
# Note: I do NOT verify this user exists via GET /users/{id}
# because the test API doesn't persist created users.

# WRONG: Don't verify persistence
user_id = response.json()["id"]
get_response = api_client.get(f"{base_url}/users/{user_id}")
assert get_response.status_code == 200  # This will fail!
```

**All relevant tests include comments explaining this workaround:**
- `test_create_user.py` - Create operations
- `test_users.py` - Update operations (PUT/PATCH)
- `test_resource.py` - Generic resource updates
- `test_auth.py` - Registration (create operation)

## Schema Validation

I've included dedicated schema validation tests in `test_schemas.py` to ensure API responses match the expected data structures defined in the API documentation.

**What I test:**
- **User Schema**: Validates user data structure (id, email, first_name, last_name, avatar)
- **UnknownResource Schema**: Validates generic resource structure (id, name, year, color, pantone_value)
- **CustomEndpoint Schema**: Validates custom endpoint structure (id, name, path, method, response_data, etc.)

**How it works:**
- Tests fetch data from relevant endpoints (e.g., GET /users, GET /products)
- Response data is validated against expected schema structure
- Field types and required fields are checked
- Tests handle cases where API may return different schemas (e.g., CustomEndpoint vs UnknownResource)

**Test files:**
- `test_schemas.py` - Contains all schema validation tests
- Tests validate responses from actual API calls, not just mock data

This ensures that the API responses conform to the documented schemas and helps catch any unexpected changes in the API structure.

## Project Structure

```
tests/
├── test_auth.py          # Authentication (login, register, logout)
├── test_users.py         # User CRUD operations
├── test_create_user.py   # User creation with workaround
├── test_resource.py      # Generic resource endpoints
├── test_authorized.py    # Authorized endpoints (Bearer token)
├── test_schemas.py       # Schema validation
└── helpers.py            # Shared helper functions
```

## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth.py -v

# Generate reports (automatic)
pytest  # Creates: report.html, report.xml, report.json
```

## Reports

- **HTML Report** (`report.html`) - Visual test results
- **JUnit XML** (`report.xml`) - CI/CD integration
- **JSON Report** (`report.json`) - Machine-readable format

## Skipped Tests

Some tests are intentionally skipped due to external factors or requirements:

### Cloudflare Blocking (403 Forbidden)

**5 tests skipped** - All authentication endpoints in `test_auth.py`:
- `test_login_success`
- `test_login_missing_password`
- `test_register_success`
- `test_register_missing_password`
- `test_logout`

**Reason**: Cloudflare's Web Application Firewall (WAF) sometimes blocks automated test requests, especially POST requests to authentication endpoints. The test suite handles this gracefully by skipping these tests when a 403 response is received.

**Mitigation**: I've added a User-Agent header to make requests appear more browser-like, but Cloudflare blocking can still occur intermittently.

### 404 Not Found Tests

**2 tests skipped** - Clerk endpoints in `test_authorized.py`:
- `test_get_subscription_status`
- `test_get_payment_status`

**Reason**: These endpoints return 404 responses, and per requirements, 404 return code tests are omitted. The tests skip gracefully when a 404 is received.

**Note**: These endpoints may require specific conditions or Pro subscription to work properly.

## Status Code Handling

| Status | Behavior | Notes |
|--------|----------|-------|
| 200, 201, 204 | Pass | Success codes |
| 400 | Pass | Expected for validation errors |
| 401 | Pass | Expected for unauthorized endpoints |
| 403 | Skip | Cloudflare blocking (graceful skip) |
| 404 | Skip | Omitted per requirements |

## Configuration

- **Pytest config**: `pytest.ini` - Test discovery, logging, reports
- **Fixtures**: `conftest.py` - API client, base URL, authentication
- **Headers**: User-Agent added to reduce Cloudflare blocking

## Dependencies

- `pytest==7.4.3`
- `requests==2.31.0`
- `pytest-html==4.1.1`
- `pytest-json-report==1.5.0`

## Notes

- **404 Tests**: Omitted per requirements
- **Cloudflare**: Some requests may be blocked (403) - tests skip gracefully
- **Non-Persistence**: Create/Update operations don't persist - see "API Limitation & Workaround" section

## Author

Created as part of the 1Spatial take-home technical test.
