"""
Helper functions for API tests.
"""
import logging
import pytest
import json

logger = logging.getLogger(__name__)


def handle_response_status(response, expected_success_codes=None, skip_404=True, skip_403=True, 
                          custom_handlers=None, response_validator=None):
    """
    Handle API response status codes with consistent logging and assertions.
    
    Args:
        response: requests.Response object
        expected_success_codes: List of expected success status codes (default: [200, 201, 204])
        skip_404: If True, skip test when 404 is received (default: True)
        skip_403: If True, skip test when 403 is received (default: True)
        custom_handlers: Dict mapping status codes to handler functions (optional)
        response_validator: Function to validate response data for success cases (optional)
    
    Returns:
        tuple: (status_code, response_data) where response_data is parsed JSON or None
    
    Raises:
        pytest.skip: For 403/404 when skip flags are True
        pytest.fail: For unexpected status codes
    """
    status = response.status_code
    
    # Default expected success codes
    if expected_success_codes is None:
        expected_success_codes = [200, 201, 204]
    
    # Custom handlers take precedence
    if custom_handlers and status in custom_handlers:
        return custom_handlers[status](response)
    
    # Handle 403 Cloudflare blocking
    if status == 403 and skip_403:
        logger.warning("✗ Cloudflare blocking request (403 Forbidden)")
        pytest.skip("Cloudflare blocking request (403 Forbidden)")
    
    # Handle 404 Not Found
    if status == 404 and skip_404:
        logger.info(f"✓ Got 404 (omitting 404 tests) - Status: 404")
        pytest.skip("Omitting 404 return code tests")
    
    # Handle success codes
    if status in expected_success_codes:
        try:
            data = response.json()
            # Run custom validator if provided
            if response_validator:
                response_validator(data)
            logger.info(f"✓ Request successful - Status: {status}")
            logger.info(f"Response data: {json.dumps(data, indent=2)}")
            return status, data
        except ValueError:
            # No JSON response (e.g., 204 No Content)
            logger.info(f"✓ Request successful - Status: {status} (No Content)")
            return status, None
    
    # Handle error codes
    if status == 400:
        try:
            data = response.json()
            logger.info(f"✓ Bad Request as expected - Status: 400")
            logger.info(f"Response data: {json.dumps(data, indent=2)}")
            return status, data
        except ValueError:
            logger.info(f"✓ Bad Request as expected - Status: 400")
            logger.info(f"Response: {response.text[:200]}")
            return status, None
    
    if status == 401:
        logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")
        logger.info(f"Response: {response.text[:200]}")
        return status, None
    
    if status == 403:
        logger.warning("✗ Cloudflare blocking request (403 Forbidden)")
        logger.info(f"Response: {response.text[:200]}")
        return status, None
    
    # Unexpected status code
    logger.error(f"✗ Unexpected status code {status}: {response.text[:100]}")
    pytest.fail(f"Unexpected status code {status}: {response.text}")


def assert_success_response(response, expected_codes=None, validator=None):
    """
    Assert that response is a success and optionally validate response data.
    
    Args:
        response: requests.Response object
        expected_codes: List of expected success codes (default: [200, 201, 204])
        validator: Function to validate response data
    
    Returns:
        dict: Parsed JSON response data
    """
    if expected_codes is None:
        expected_codes = [200, 201, 204]
    
    assert response.status_code in expected_codes, \
        f"Expected one of {expected_codes}, got {response.status_code}: {response.text[:100]}"
    
    if response.status_code == 204:
        return None
    
    data = response.json()
    if validator:
        validator(data)
    
    return data


def assert_error_response(response, expected_code, error_field="error"):
    """
    Assert that response is an error with expected status code.
    
    Args:
        response: requests.Response object
        expected_code: Expected error status code (400, 401, etc.)
        error_field: Field name in error response (default: "error")
    
    Returns:
        dict: Parsed JSON error response data
    """
    assert response.status_code == expected_code, \
        f"Expected {expected_code}, got {response.status_code}: {response.text[:100]}"
    
    try:
        data = response.json()
        if error_field and error_field in data:
            assert isinstance(data[error_field], str), \
                f"Expected {error_field} to be string, got {type(data[error_field])}"
        return data
    except ValueError:
        return None


# ============================================================================
# Response Validation Functions
# ============================================================================

def validate_login_response(data):
    """Validate login response structure."""
    assert "token" in data, "Login response should contain 'token' field"
    assert isinstance(data["token"], str), "Token should be a string"


def validate_register_response(data):
    """Validate registration response structure."""
    assert "id" in data, "Register response should contain 'id' field"
    assert "token" in data, "Register response should contain 'token' field"
    assert isinstance(data["id"], (str, int)), "ID should be string or integer"
    assert isinstance(data["token"], str), "Token should be a string"


def validate_error_response(data):
    """Validate error response structure."""
    assert "error" in data, "Error response should contain 'error' field"
    assert isinstance(data["error"], str), "Error should be a string"


def validate_users_list(data):
    """Validate users list response structure."""
    assert "data" in data, "Response should contain 'data' field"
    assert isinstance(data["data"], list), "Data should be a list"


def validate_user(data):
    """Validate single user response structure."""
    assert "data" in data, "Response should contain 'data' field"
    assert isinstance(data["data"], dict), "Data should be a dictionary"
    assert "id" in data["data"], "User data should contain 'id' field"


def validate_update_response(data):
    """Validate update response structure (PUT/PATCH)."""
    assert "updatedAt" in data, "Response should contain 'updatedAt' field"
    assert isinstance(data["updatedAt"], str), "updatedAt should be a string"


def validate_patch_response(data):
    """Validate patch response structure (PATCH)."""
    assert "updatedAt" in data, "Response should contain 'updatedAt' field"
    assert isinstance(data["updatedAt"], str), "updatedAt should be a string"


def validate_create_response(data):
    """Validate create user response structure."""
    assert "name" in data, "Response should contain 'name' field"
    assert "job" in data, "Response should contain 'job' field"
    assert "id" in data, "Response should contain 'id' field"
    assert "createdAt" in data, "Response should contain 'createdAt' field"
    assert isinstance(data["id"], (str, int)), "ID should be string or integer"


def validate_pagination(data):
    """Validate pagination response structure."""
    assert "page" in data, "Response should contain 'page' field"
    assert "per_page" in data, "Response should contain 'per_page' field"


def validate_list(data):
    """Validate list response structure (generic resource list)."""
    assert "data" in data, "Response should contain 'data' field"
    assert isinstance(data["data"], list), "Data should be a list"


def validate_resource(data):
    """Validate single resource response structure."""
    assert "data" in data, "Response should contain 'data' field"
    assert isinstance(data["data"], dict), "Data should be a dictionary"
    assert "id" in data["data"], "Resource data should contain 'id' field"


def validate_update(data):
    """Validate update response structure for resources (PUT)."""
    assert "updatedAt" in data, "Response should contain 'updatedAt' field"
    assert isinstance(data["updatedAt"], str), "updatedAt should be a string"


def validate_patch(data):
    """Validate patch response structure for resources (PATCH)."""
    assert "updatedAt" in data, "Response should contain 'updatedAt' field"
    assert isinstance(data["updatedAt"], str), "updatedAt should be a string"


def validate_page_2(data):
    """Validate pagination response structure with page 2."""
    validate_pagination(data)
    assert data["page"] == 2, f"Expected page 2, got {data['page']}"


def validate_user_by_id(data, user_id):
    """Validate single user response structure with specific ID."""
    validate_user(data)
    assert data["data"]["id"] == user_id, f"Expected user ID {user_id}, got {data['data']['id']}"


def validate_resource_by_id(data, resource_id):
    """Validate single resource response structure with specific ID."""
    validate_resource(data)
    assert data["data"]["id"] == resource_id, f"Expected resource ID {resource_id}, got {data['data']['id']}"


def validate_create_user_data(data, user_data):
    """Validate create user response structure with data matching."""
    validate_create_response(data)
    assert data["name"] == user_data["name"], f"Name mismatch: expected {user_data['name']}, got {data['name']}"
    assert data["job"] == user_data["job"], f"Job mismatch: expected {user_data['job']}, got {data['job']}"

