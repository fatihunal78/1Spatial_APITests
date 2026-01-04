"""
Simple tests for authentication endpoints based on API documentation.
"""
import pytest
import logging
import json
from tests.helpers import (
    handle_response_status,
    validate_login_response,
    validate_register_response,
    validate_error_response
)

logger = logging.getLogger(__name__)


class TestLogin:
    """Tests for POST /login endpoint."""

    def test_login_success(self, api_client, base_url):
        """Test successful login.
        
        According to Swagger: Request body can include username, email, password.
        Response: {token: string}
        """
        request_data = {"email": "eve.holt@reqres.in", "password": "cityslicka"}
        logger.info(f"POST {base_url}/login - Creates a session")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = api_client.post(
            f"{base_url}/login",
            json=request_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=validate_login_response
        )

    def test_login_missing_password(self, api_client, base_url):
        """Test login with missing password."""
        request_data = {"email": "eve.holt@reqres.in"}
        logger.info(f"POST {base_url}/login - Creates a session (missing password)")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = api_client.post(
            f"{base_url}/login",
            json=request_data
        )
        
        custom_handlers = {
            400: lambda r: handle_response_status(
                r,
                expected_success_codes=[400],
                skip_404=False,
                skip_403=True,
                response_validator=validate_error_response
            )
        }
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[400],
            skip_404=False,
            custom_handlers=custom_handlers
        )


class TestRegister:
    """Tests for POST /register endpoint.
    
    Note: Create operations return valid responses, but created values will not
    be returned from a GET request. I verify only the registration response itself,
    not persistence. See README.md "API Limitation & Workaround" section.
    """

    def test_register_success(self, api_client, base_url):
        """Test successful registration.
        
        According to Swagger: Request body can include username, email, password.
        Response: {id: string, token: string}
        
        WORKAROUND: I only verify the registration response itself.
        The created user will NOT appear in GET /users list.
        See README.md "API Limitations" section for details.
        """
        request_data = {"email": "eve.holt@reqres.in", "password": "pistol"}
        logger.info(f"POST {base_url}/register - Creates a user")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = api_client.post(
            f"{base_url}/register",
            json=request_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 201],
            response_validator=validate_register_response
        )
        # Note: I do NOT verify this user exists via GET /users/{id}
        # because the test API doesn't persist created users.
        # See README.md "API Limitations" section for details.

    def test_register_missing_password(self, api_client, base_url):
        """Test registration with missing password."""
        request_data = {"email": "eve.holt@reqres.in"}
        logger.info(f"POST {base_url}/register - Creates a user (missing password)")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = api_client.post(
            f"{base_url}/register",
            json=request_data
        )
        
        custom_handlers = {
            400: lambda r: handle_response_status(
                r,
                expected_success_codes=[400],
                skip_404=False,
                skip_403=True,
                response_validator=validate_error_response
            )
        }
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[400],
            skip_404=False,
            custom_handlers=custom_handlers
        )


class TestLogout:
    """Tests for POST /logout endpoint."""

    def test_logout(self, api_client, base_url):
        """Test logout."""
        logger.info(f"POST {base_url}/logout - Ends a session")
        response = api_client.post(f"{base_url}/logout")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 204]
        )

