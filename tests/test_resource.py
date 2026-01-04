"""
Simple tests for generic /{resource} endpoints.

Note: {resource} is a placeholder in the API documentation. I replace it with
actual resource names like "users", "products", or "orders" in my tests.

Examples:
  GET /api/users, GET /api/products, GET /api/orders
"""
import pytest
import logging
import json
from tests.helpers import (
    handle_response_status,
    validate_list,
    validate_pagination,
    validate_resource_by_id,
    validate_update,
    validate_patch
)

logger = logging.getLogger(__name__)


class TestListResources:
    """Tests for GET /{resource} endpoint - List resources."""

    def test_list_users_as_resource(self, api_client, base_url):
        """Test listing users using the generic resource endpoint.
        
        Example: GET /users can also be called as GET /{resource} where resource="users"
        """
        logger.info(f"GET {base_url}/users - Fetches a user list")
        response = api_client.get(f"{base_url}/users")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=validate_list
        )
        logger.info(f"✓ Users listed - Status: {status}, Count: {len(data.get('data', []))}")
        sample_data = {k: v if k != 'data' else v[:3] for k, v in data.items()}
        logger.info(f"Response data (sample): {json.dumps(sample_data, indent=2)}")

    def test_list_unknown_resource(self, api_client, base_url):
        """Test listing an unknown/arbitrary resource.
        
        The API accepts any resource name and returns a list structure.
        Example: GET /products, GET /orders, GET /anything
        
        Note: I use actual resource names like "products" or "orders", not the literal "{resource}" string.
        """
        resource = "products"
        logger.info(f"GET {base_url}/{resource} - Fetches a resource list")
        response = api_client.get(f"{base_url}/{resource}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=validate_list
        )
        logger.info(f"✓ Resource listed - Status: {status}, Resource: {resource}, Count: {len(data.get('data', []))}")
        sample_data = {k: v if k != 'data' else v[:2] for k, v in data.items()}
        logger.info(f"Response data (sample): {json.dumps(sample_data, indent=2)}")

    def test_list_resource_with_pagination(self, api_client, base_url):
        """Test listing a resource with pagination parameters."""
        resource = "orders"
        params = {"page": 1, "per_page": 5}
        logger.info(f"GET {base_url}/{resource} - Fetches a resource list")
        logger.info(f"Query parameters: {json.dumps(params, indent=2)}")
        response = api_client.get(
            f"{base_url}/{resource}",
            params=params
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=validate_pagination
        )
        logger.info(f"✓ Resource listed with pagination - Status: {status}, Resource: {resource}")
        sample_data = {k: v if k != 'data' else v[:2] for k, v in data.items()}
        logger.info(f"Response data (sample): {json.dumps(sample_data, indent=2)}")


class TestGetResource:
    """Tests for GET /{resource}/{id} endpoint - Get single resource."""

    def test_get_user_as_resource(self, api_client, base_url):
        """Test getting a user using the generic resource endpoint.
        
        Example: GET /users/1 can be called as GET /{resource}/{id} where resource="users", id=1
        """
        resource = "users"
        resource_id = 1
        logger.info(f"GET {base_url}/{resource}/{resource_id} - Fetches a user")
        response = api_client.get(f"{base_url}/{resource}/{resource_id}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=lambda d: validate_resource_by_id(d, resource_id)
        )
        logger.info(f"✓ Resource retrieved - Status: {status}, Resource: {resource}, ID: {resource_id}")

    def test_get_unknown_resource_by_id(self, api_client, base_url):
        """Test getting an unknown resource by ID.
        
        Example: GET /products/1, GET /orders/5, GET /anything/123
        """
        resource = "products"
        resource_id = 1
        logger.info(f"GET {base_url}/{resource}/{resource_id} - Fetches an unknown resource")
        response = api_client.get(f"{base_url}/{resource}/{resource_id}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=lambda d: validate_resource_by_id(d, resource_id)
        )
        logger.info(f"✓ Resource retrieved - Status: {status}, Resource: {resource}, ID: {resource_id}")
        logger.info(f"Response data: {json.dumps(data, indent=2)}")


class TestUpdateResource:
    """Tests for PUT and PATCH /{resource}/{id} endpoints - Update resources."""

    def test_update_resource_put(self, api_client, base_url):
        """Test updating a resource with PUT.
        
        WORKAROUND: I only verify the update response itself, not persistence.
        A GET request after this update would NOT return the updated values.
        See README.md "API Limitation & Workaround" section for details.
        
        Example: PUT /products/1 with JSON body
        """
        resource = "products"
        resource_id = 1
        update_data = {
            "name": "Updated Product",
            "price": 99.99
        }
        logger.info(f"PUT {base_url}/{resource}/{resource_id} - Updates an unknown resource")
        logger.info(f"Request data: {json.dumps(update_data, indent=2)}")
        response = api_client.put(
            f"{base_url}/{resource}/{resource_id}",
            json=update_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=validate_update
        )
        logger.info(f"✓ Resource updated - Status: {status}, Resource: {resource}, ID: {resource_id}")
        logger.info(f"Response data: {json.dumps(data, indent=2)}")
        # Note: Updates may not persist (API limitation)
        # See README.md "API Limitations" section for details.

    def test_update_resource_patch(self, api_client, base_url):
        """Test updating a resource with PATCH (partial update).
        
        WORKAROUND: I only verify the update response itself, not persistence.
        A GET request after this update would NOT return the updated values.
        See README.md "API Limitation & Workaround" section for details.
        
        Example: PATCH /orders/1 with partial JSON body
        """
        resource = "orders"
        resource_id = 1
        update_data = {
            "status": "shipped"
        }
        logger.info(f"PATCH {base_url}/{resource}/{resource_id} - Updates an unknown resource")
        logger.info(f"Request data: {json.dumps(update_data, indent=2)}")
        response = api_client.patch(
            f"{base_url}/{resource}/{resource_id}",
            json=update_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200],
            response_validator=validate_patch
        )
        logger.info(f"✓ Resource updated - Status: {status}, Resource: {resource}, ID: {resource_id}")
        logger.info(f"Response data: {json.dumps(data, indent=2)}")
        # Note: Updates may not persist (API limitation)
        # See README.md "API Limitations" section for details.


class TestDeleteResource:
    """Tests for DELETE /{resource}/{id} endpoint - Delete resources."""

    def test_delete_resource(self, api_client, base_url):
        """Test deleting a resource.
        
        Example: DELETE /products/1, DELETE /orders/5
        """
        resource = "products"
        resource_id = 1
        logger.info(f"DELETE {base_url}/{resource}/{resource_id} - Deletes an unknown resource")
        response = api_client.delete(f"{base_url}/{resource}/{resource_id}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[204]
        )
        logger.info(f"✓ Resource deleted - Status: {status} No Content, Resource: {resource}, ID: {resource_id}")
        # Note: Deletions may not persist (API limitation)
        # See README.md "API Limitations" section for details.

    def test_delete_unknown_resource(self, api_client, base_url):
        """Test deleting an unknown resource."""
        resource = "orders"
        resource_id = 999
        logger.info(f"DELETE {base_url}/{resource}/{resource_id} - Deletes an unknown resource")
        response = api_client.delete(f"{base_url}/{resource}/{resource_id}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[204]
        )
        logger.info(f"✓ Resource deleted - Status: {status} No Content, Resource: {resource}, ID: {resource_id}")

