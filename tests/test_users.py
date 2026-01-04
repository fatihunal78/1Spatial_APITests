"""
Simple tests for /users endpoints based on API documentation.
"""
import pytest
import logging
import json
from tests.helpers import (
    handle_response_status,
    validate_users_list,
    validate_page_2,
    validate_user_by_id,
    validate_update_response,
    validate_patch_response
)

logger = logging.getLogger(__name__)


class TestGetUsers:
    """Tests for GET /users endpoint."""

    def test_list_users(self, api_client, base_url):
        """Test listing users."""
        logger.info(f"GET {base_url}/users - Fetches a user list")
        response = api_client.get(f"{base_url}/users")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=validate_users_list
        )
        logger.info(f"✓ Users listed - Status: {status}, Count: {len(data.get('data', []))}")
        logger.info(f"Response data (first 3 users): {json.dumps({k: v if k != 'data' else v[:3] for k, v in data.items()}, indent=2)}")

    def test_list_users_with_page(self, api_client, base_url):
        """Test listing users with page parameter."""
        params = {"page": 2}
        logger.info(f"GET {base_url}/users - Fetches a user list")
        logger.info(f"Query parameters: {json.dumps(params, indent=2)}")
        response = api_client.get(f"{base_url}/users", params=params)
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=validate_page_2
        )
        logger.info(f"✓ Users listed with pagination - Status: {status}, Page: {data.get('page', 'N/A')}")
        logger.info(f"Response data: {json.dumps({k: v if k != 'data' else v[:2] for k, v in data.items()}, indent=2)}")

    def test_get_user_by_id(self, api_client, base_url):
        """Test getting a user by ID."""
        user_id = 1
        logger.info(f"GET {base_url}/users/{user_id} - Fetches a user")
        response = api_client.get(f"{base_url}/users/{user_id}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=lambda d: validate_user_by_id(d, user_id)
        )
        logger.info(f"✓ User retrieved - Status: {status}, ID: {user_id}")
        logger.info(f"Response data: {json.dumps(data, indent=2)}")


class TestUpdateUsers:
    """Tests for PUT and PATCH /users/{id} endpoints.
    
    Note: Update operations return valid responses, but updated values will not
    be returned from a GET request. I verify only the update response itself,
    not persistence. See README.md "API Limitation & Workaround" section.
    """

    def test_update_user_put(self, api_client, base_url):
        """Test updating a user with PUT.
        
        WORKAROUND: I only verify the update response itself, not persistence.
        A GET request after this update would NOT return the updated values.
        See README.md "API Limitations" section for details.
        """
        user_id = 2
        request_data = {"name": "Updated Name", "job": "Updated Job"}
        logger.info(f"PUT {base_url}/users/{user_id} - Updates a user")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = api_client.put(
            f"{base_url}/users/{user_id}",
            json=request_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=validate_update_response
        )
        logger.info(f"✓ User updated - Status: {status}, ID: {user_id}")
        logger.info(f"Response data: {json.dumps(data, indent=2)}")
        # Note: I do NOT verify this update persists via GET /users/{id}
        # because the test API doesn't persist updated users.
        # See README.md "API Limitations" section for details.

    def test_update_user_patch(self, api_client, base_url):
        """Test updating a user with PATCH.
        
        WORKAROUND: I only verify the update response itself, not persistence.
        A GET request after this update would NOT return the updated values.
        See README.md "API Limitations" section for details.
        """
        user_id = 2
        request_data = {"name": "Patched Name"}
        logger.info(f"PATCH {base_url}/users/{user_id} - Updates a user")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = api_client.patch(
            f"{base_url}/users/{user_id}",
            json=request_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=validate_patch_response
        )
        logger.info(f"✓ User patched - Status: {status}, ID: {user_id}")
        logger.info(f"Response data: {json.dumps(data, indent=2)}")
        # Note: I do NOT verify this update persists via GET /users/{id}
        # because the test API doesn't persist updated users.
        # See README.md "API Limitations" section for details.

    def test_update_not_persisted(self, api_client, base_url):
        """Demonstrate that updates do not persist.
        
        This test shows the API limitation: updates return valid responses
        but do not persist. A GET after update returns original data.
        See README.md "API Limitation & Workaround" section for details.
        """
        user_id = 2
        
        # Get original user data
        original_response = api_client.get(f"{base_url}/users/{user_id}")
        assert original_response.status_code == 200
        original_data = original_response.json()["data"]
        
        # Update the user
        update_response = api_client.put(
            f"{base_url}/users/{user_id}",
            json={"name": "This Will Not Persist", "job": "This Job Will Not Persist"}
        )
        assert update_response.status_code == 200
        
        # WORKAROUND: Verify update response contains updatedAt field
        # According to Swagger: PUT /users/{id} returns {updatedAt: string}
        # See README.md "API Limitations" section for details.
        update_data = update_response.json()
        assert "updatedAt" in update_data
        
        # Verify that GET still returns original data (update didn't persist)
        get_after_update = api_client.get(f"{base_url}/users/{user_id}")
        assert get_after_update.status_code == 200
        retrieved_data = get_after_update.json()["data"]
        
        # The retrieved user should have original data, NOT the updated data
        # This demonstrates the API limitation mentioned in the requirements
        assert retrieved_data["first_name"] == original_data["first_name"]
        assert retrieved_data["last_name"] == original_data["last_name"]


class TestDeleteUser:
    """Tests for DELETE /users/{id} endpoint."""

    def test_delete_user(self, api_client, base_url):
        """Test deleting a user."""
        user_id = 2
        logger.info(f"DELETE {base_url}/users/{user_id} - Deletes a user")
        response = api_client.delete(f"{base_url}/users/{user_id}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[204]
        )
        logger.info(f"✓ User deleted - Status: {status} No Content, ID: {user_id}")

