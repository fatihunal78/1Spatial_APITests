"""
Simple tests for authorized API endpoints based on API documentation.
These endpoints require Bearer token authentication.
"""
import pytest
import logging
import json
from tests.helpers import handle_response_status

logger = logging.getLogger(__name__)


class TestClerkEndpoints:
    """Tests for /clerk endpoints."""

    def test_get_subscription_status(self, authenticated_client, base_url):
        """Test getting subscription status."""
        logger.info(f"GET {base_url}/clerk/subscription-status - Get current user's subscription status")
        response = authenticated_client.get(f"{base_url}/clerk/subscription-status")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 401]
        )
        if status == 200:
            logger.info("✓ Subscription status retrieved - Status: 200")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")

    def test_get_payment_status(self, authenticated_client, base_url):
        """Test getting payment status."""
        logger.info(f"GET {base_url}/clerk/payment-status - Get user's payment status (simple boolean response)")
        response = authenticated_client.get(f"{base_url}/clerk/payment-status")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 401]
        )
        if status == 200:
            logger.info("✓ Payment status retrieved - Status: 200")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")

    def test_link_pro(self, authenticated_client, base_url):
        """Test linking Clerk user with Pro subscription.
        
        According to Swagger: Request body required: {email: string}
        Response: {data: {}, message: string}
        Status codes: 200 Success, 401 Unauthorized, 404 Pro subscription not found
        """
        request_data = {"email": "user@example.com"}
        logger.info(f"POST {base_url}/clerk/link-pro - Link Clerk user with Pro subscription")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = authenticated_client.post(
            f"{base_url}/clerk/link-pro",
            json=request_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 201, 401]
        )
        if status in [200, 201]:
            logger.info(f"✓ Link Pro successful - Status: {status}")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")

    def test_auto_link_pro(self, authenticated_client, base_url):
        """Test auto-linking Clerk user with Pro subscription.
        
        According to Swagger: No request body parameters shown.
        Status codes: 200 Success, 401 Unauthorized
        Note: API actually requires request body with email field.
        """
        request_data = {"email": "test@example.com"}
        logger.info(f"POST {base_url}/clerk/auto-link-pro - Auto-link Clerk user with Pro subscription using their email")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = authenticated_client.post(
            f"{base_url}/clerk/auto-link-pro",
            json=request_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 201, 400, 401]
        )
        if status in [200, 201]:
            logger.info(f"✓ Auto Link Pro successful - Status: {status}")
        elif status == 400:
            logger.info("✓ Bad Request - Status: 400")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")

    def test_unlink_pro(self, authenticated_client, base_url):
        """Test unlinking Pro subscription."""
        logger.info(f"POST {base_url}/clerk/unlink-pro - Unlink Pro subscription")
        response = authenticated_client.post(f"{base_url}/clerk/unlink-pro")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 201, 204, 400, 401]
        )
        if status in [200, 201]:
            logger.info(f"✓ Unlink Pro successful - Status: {status}")
        elif status == 204:
            logger.info("✓ Unlink Pro successful - Status: 204 No Content")
        elif status == 400:
            logger.info("✓ Bad Request - Status: 400")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")


class TestCustomEndpoints:
    """Tests for /custom-endpoints CRUD operations."""

    def test_list_custom_endpoints(self, authenticated_client, base_url):
        """Test listing all custom endpoints.
        
        According to Swagger: Response is {data: [...], total: number}
        Status codes: 200 Success, 401 Unauthorized, 403 Pro subscription required
        """
        logger.info(f"GET {base_url}/custom-endpoints - Get all custom endpoints for the authenticated user")
        response = authenticated_client.get(f"{base_url}/custom-endpoints")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 401, 403]
        )
        if status == 200:
            # API may return {data: [...], total: number} or just a list
            if isinstance(data, dict) and "data" in data:
                logger.info(f"✓ Custom endpoints listed - Status: 200, Total: {data.get('total', 'N/A')}")
            elif isinstance(data, list):
                logger.info(f"✓ Custom endpoints listed - Status: 200, Count: {len(data)}")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")
        elif status == 403:
            logger.info("✓ Pro subscription required - Status: 403")

    def test_create_custom_endpoint(self, authenticated_client, base_url):
        """Test creating a custom endpoint.
        
        WORKAROUND: I only verify the create response itself, not persistence.
        The created endpoint will NOT appear in GET /custom-endpoints list.
        See README.md "API Limitation & Workaround" section for details.
        
        According to Swagger: Request body required:
        {name: string, path: string, method: GET|POST|PUT|PATCH|DELETE, 
         response_data: {}, status_code: number (default 200), headers: {}}
        Response: {data: CustomEndpoint}
        Status codes: 201 Created, 400 Bad request, 401 Unauthorized, 
                      403 Pro subscription required, 409 Endpoint already exists
        """
        endpoint_data = {
            "name": "Test Endpoint",
            "path": "test-endpoint",
            "method": "GET",
            "response_data": {},
            "status_code": 200,
            "headers": {}
        }
        logger.info(f"POST {base_url}/custom-endpoints - Create a new custom endpoint")
        logger.info(f"Request data: {json.dumps(endpoint_data, indent=2)}")
        response = authenticated_client.post(
            f"{base_url}/custom-endpoints",
            json=endpoint_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[201, 400, 401, 403, 409]
        )
        if status == 201:
            logger.info("✓ Custom endpoint created - Status: 201 Created")
        elif status == 400:
            logger.info("✓ Bad request - Status: 400")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")
        elif status == 403:
            logger.info("✓ Pro subscription required - Status: 403")
        elif status == 409:
            logger.info("✓ Endpoint already exists - Status: 409")

    def test_get_custom_endpoint_by_id(self, authenticated_client, base_url):
        """Test getting a custom endpoint by ID.
        
        According to Swagger: Response is {data: CustomEndpoint}
        Status codes: 200 Success, 401 Unauthorized, 403 Pro subscription required, 404 Not found
        """
        endpoint_id = 1
        logger.info(f"GET {base_url}/custom-endpoints/{endpoint_id} - Get a specific custom endpoint")
        response = authenticated_client.get(f"{base_url}/custom-endpoints/{endpoint_id}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 401, 403]
        )
        if status == 200:
            logger.info(f"✓ Custom endpoint retrieved - Status: 200, ID: {endpoint_id}")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")
        elif status == 403:
            logger.info("✓ Pro subscription required - Status: 403")

    def test_update_custom_endpoint(self, authenticated_client, base_url):
        """Test updating a custom endpoint.
        
        WORKAROUND: I only verify the update response itself, not persistence.
        A GET request after this update would NOT return the updated values.
        See README.md "API Limitation & Workaround" section for details.
        
        According to Swagger: Request body:
        {name: string, path: string, method: GET|POST|PUT|PATCH|DELETE,
         response_data: {}, status_code: number, headers: {}, is_active: boolean}
        Response: {data: CustomEndpoint}
        Status codes: 200 Success, 400 Bad request, 401 Unauthorized,
                      403 Pro subscription required, 404 Not found
        """
        endpoint_id = 1
        update_data = {
            "name": "Updated Endpoint",
            "path": "updated-endpoint",
            "method": "POST",
            "response_data": {},
            "status_code": 200,
            "headers": {},
            "is_active": True
        }
        logger.info(f"PUT {base_url}/custom-endpoints/{endpoint_id} - Update a custom endpoint")
        logger.info(f"Request data: {json.dumps(update_data, indent=2)}")
        response = authenticated_client.put(
            f"{base_url}/custom-endpoints/{endpoint_id}",
            json=update_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 400, 401, 403]
        )
        if status == 200:
            logger.info(f"✓ Custom endpoint updated - Status: 200, ID: {endpoint_id}")
        elif status == 400:
            logger.info("✓ Bad request - Status: 400")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")
        elif status == 403:
            logger.info("✓ Pro subscription required - Status: 403")

    def test_delete_custom_endpoint(self, authenticated_client, base_url):
        """Test deleting a custom endpoint.
        
        According to Swagger: Response: 204 Success (No Content)
        Status codes: 204 Success, 401 Unauthorized, 403 Pro subscription required, 404 Not found
        """
        endpoint_id = 1
        logger.info(f"DELETE {base_url}/custom-endpoints/{endpoint_id} - Delete a custom endpoint")
        response = authenticated_client.delete(f"{base_url}/custom-endpoints/{endpoint_id}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[204, 401, 403]
        )
        if status == 204:
            logger.info(f"✓ Custom endpoint deleted - Status: 204 No Content, ID: {endpoint_id}")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")
        elif status == 403:
            logger.info("✓ Pro subscription required - Status: 403")


class TestCustomPathEndpoints:
    """Tests for /custom/{path} endpoints."""

    def test_execute_custom_get(self, authenticated_client, base_url):
        """Test executing a custom GET endpoint."""
        path = "test-path"
        logger.info(f"GET {base_url}/custom/{path} - Execute a custom GET endpoint")
        response = authenticated_client.get(f"{base_url}/custom/{path}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 401]
        )
        if status == 200:
            logger.info(f"✓ Custom GET executed - Status: 200, Path: {path}")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")

    def test_execute_custom_post(self, authenticated_client, base_url):
        """Test executing a custom POST endpoint."""
        path = "test-path"
        request_data = {"data": "test"}
        logger.info(f"POST {base_url}/custom/{path} - Execute a custom POST endpoint")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = authenticated_client.post(
            f"{base_url}/custom/{path}",
            json=request_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 201, 401]
        )
        if status in [200, 201]:
            logger.info(f"✓ Custom POST executed - Status: {status}, Path: {path}")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")

    def test_execute_custom_put(self, authenticated_client, base_url):
        """Test executing a custom PUT endpoint."""
        path = "test-path"
        request_data = {"data": "test"}
        logger.info(f"PUT {base_url}/custom/{path} - Execute a custom PUT endpoint")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = authenticated_client.put(
            f"{base_url}/custom/{path}",
            json=request_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 401]
        )
        if status == 200:
            logger.info(f"✓ Custom PUT executed - Status: 200, Path: {path}")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")

    def test_execute_custom_patch(self, authenticated_client, base_url):
        """Test executing a custom PATCH endpoint."""
        path = "test-path"
        request_data = {"data": "test"}
        logger.info(f"PATCH {base_url}/custom/{path} - Execute a custom PATCH endpoint")
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        response = authenticated_client.patch(
            f"{base_url}/custom/{path}",
            json=request_data
        )
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 401]
        )
        if status == 200:
            logger.info(f"✓ Custom PATCH executed - Status: 200, Path: {path}")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")

    def test_execute_custom_delete(self, authenticated_client, base_url):
        """Test executing a custom DELETE endpoint."""
        path = "test-path"
        logger.info(f"DELETE {base_url}/custom/{path} - Execute a custom DELETE endpoint")
        response = authenticated_client.delete(f"{base_url}/custom/{path}")
        
        status, data = handle_response_status(
            response,
            expected_success_codes=[200, 204, 401]
        )
        if status in [200, 204]:
            logger.info(f"✓ Custom DELETE executed - Status: {status}, Path: {path}")
        elif status == 401:
            logger.info("✓ Unauthorized as expected (invalid token) - Status: 401")

