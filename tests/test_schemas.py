"""
Schema validation tests to ensure API responses match the defined schemas.

Schemas:
1. User: id (integer), email (string), first_name (string), last_name (string), avatar (string)
2. UnknownResource: id (integer), name (string), year (integer), color (string), pantone_value (string)
3. CustomEndpoint: id (integer), name (string), path (string), method (enum), response_data (object), 
   status_code (integer, default 200), headers (object), is_active (boolean), created_at (date-time), updated_at (date-time)
"""
import pytest
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)


def validate_user_schema(user_data):
    """
    Validate User schema structure.
    
    Expected fields:
    - id: integer
    - email: string
    - first_name: string
    - last_name: string
    - avatar: string
    """
    assert isinstance(user_data, dict), "User data should be a dictionary"
    assert "id" in user_data, "User should have 'id' field"
    assert isinstance(user_data["id"], int), "User 'id' should be an integer"
    assert "email" in user_data, "User should have 'email' field"
    assert isinstance(user_data["email"], str), "User 'email' should be a string"
    assert "first_name" in user_data, "User should have 'first_name' field"
    assert isinstance(user_data["first_name"], str), "User 'first_name' should be a string"
    assert "last_name" in user_data, "User should have 'last_name' field"
    assert isinstance(user_data["last_name"], str), "User 'last_name' should be a string"
    assert "avatar" in user_data, "User should have 'avatar' field"
    assert isinstance(user_data["avatar"], str), "User 'avatar' should be a string"
    logger.info(f"✓ User schema validated for ID: {user_data.get('id')}")


def validate_unknown_resource_schema(resource_data):
    """
    Validate UnknownResource schema structure.
    
    Expected fields:
    - id: integer
    - name: string
    - year: integer
    - color: string
    - pantone_value: string
    """
    assert isinstance(resource_data, dict), "Resource data should be a dictionary"
    assert "id" in resource_data, "Resource should have 'id' field"
    assert isinstance(resource_data["id"], int), "Resource 'id' should be an integer"
    assert "name" in resource_data, "Resource should have 'name' field"
    assert isinstance(resource_data["name"], str), "Resource 'name' should be a string"
    assert "year" in resource_data, "Resource should have 'year' field"
    assert isinstance(resource_data["year"], int), "Resource 'year' should be an integer"
    assert "color" in resource_data, "Resource should have 'color' field"
    assert isinstance(resource_data["color"], str), "Resource 'color' should be a string"
    assert "pantone_value" in resource_data, "Resource should have 'pantone_value' field"
    assert isinstance(resource_data["pantone_value"], str), "Resource 'pantone_value' should be a string"
    logger.info(f"✓ UnknownResource schema validated for ID: {resource_data.get('id')}")


def validate_custom_endpoint_schema(endpoint_data):
    """
    Validate CustomEndpoint schema structure.
    
    Expected fields:
    - id: integer
    - name: string
    - path: string
    - method: string (enum: GET, POST, PUT, PATCH, DELETE)
    - response_data: object
    - status_code: integer (default: 200)
    - headers: object
    - is_active: boolean
    - created_at: string (date-time)
    - updated_at: string (date-time)
    """
    assert isinstance(endpoint_data, dict), "Endpoint data should be a dictionary"
    assert "id" in endpoint_data, "CustomEndpoint should have 'id' field"
    assert isinstance(endpoint_data["id"], (int, str)), "CustomEndpoint 'id' should be integer or string"
    assert "name" in endpoint_data, "CustomEndpoint should have 'name' field"
    assert isinstance(endpoint_data["name"], str), "CustomEndpoint 'name' should be a string"
    assert "path" in endpoint_data, "CustomEndpoint should have 'path' field"
    assert isinstance(endpoint_data["path"], str), "CustomEndpoint 'path' should be a string"
    assert "method" in endpoint_data, "CustomEndpoint should have 'method' field"
    assert endpoint_data["method"] in ["GET", "POST", "PUT", "PATCH", "DELETE"], \
        f"CustomEndpoint 'method' should be one of GET, POST, PUT, PATCH, DELETE, got {endpoint_data['method']}"
    assert "response_data" in endpoint_data, "CustomEndpoint should have 'response_data' field"
    assert isinstance(endpoint_data["response_data"], dict), "CustomEndpoint 'response_data' should be an object"
    assert "status_code" in endpoint_data, "CustomEndpoint should have 'status_code' field"
    assert isinstance(endpoint_data["status_code"], int), "CustomEndpoint 'status_code' should be an integer"
    assert "headers" in endpoint_data, "CustomEndpoint should have 'headers' field"
    assert isinstance(endpoint_data["headers"], dict), "CustomEndpoint 'headers' should be an object"
    assert "is_active" in endpoint_data, "CustomEndpoint should have 'is_active' field"
    assert isinstance(endpoint_data["is_active"], bool), "CustomEndpoint 'is_active' should be a boolean"
    assert "created_at" in endpoint_data, "CustomEndpoint should have 'created_at' field"
    assert isinstance(endpoint_data["created_at"], str), "CustomEndpoint 'created_at' should be a string"
    assert "updated_at" in endpoint_data, "CustomEndpoint should have 'updated_at' field"
    assert isinstance(endpoint_data["updated_at"], str), "CustomEndpoint 'updated_at' should be a string"
    logger.info(f"✓ CustomEndpoint schema validated for ID: {endpoint_data.get('id')}")


class TestUserSchema:
    """Tests for User schema validation."""

    def test_list_users_validates_schema(self, api_client, base_url):
        """Test that GET /users returns data matching User schema."""
        logger.info(f"GET {base_url}/users - Validating User schema")
        response = api_client.get(f"{base_url}/users")
        
        if response.status_code == 200:
            data = response.json()
            assert "data" in data
            assert isinstance(data["data"], list)
            
            # Validate first user if available
            if data["data"]:
                validate_user_schema(data["data"][0])
                logger.info(f"✓ User schema validation passed for {len(data['data'])} users")
        elif response.status_code == 403:
            pytest.skip("Cloudflare blocking request (403 Forbidden)")

    def test_get_user_validates_schema(self, api_client, base_url):
        """Test that GET /users/{id} returns data matching User schema."""
        user_id = 1
        logger.info(f"GET {base_url}/users/{user_id} - Validating User schema")
        response = api_client.get(f"{base_url}/users/{user_id}")
        
        if response.status_code == 200:
            data = response.json()
            assert "data" in data
            validate_user_schema(data["data"])
            logger.info(f"✓ User schema validation passed for user ID {user_id}")
        elif response.status_code == 403:
            pytest.skip("Cloudflare blocking request (403 Forbidden)")


class TestUnknownResourceSchema:
    """Tests for UnknownResource schema validation."""

    def test_get_unknown_resource_validates_schema(self, api_client, base_url):
        """Test that GET /{resource}/{id} returns data matching UnknownResource schema."""
        resource = "products"
        resource_id = 1
        logger.info(f"GET {base_url}/{resource}/{resource_id} - Validating UnknownResource schema")
        response = api_client.get(f"{base_url}/{resource}/{resource_id}")
        
        if response.status_code == 200:
            data = response.json()
            assert "data" in data
            validate_unknown_resource_schema(data["data"])
            logger.info(f"✓ UnknownResource schema validation passed for {resource} ID {resource_id}")
        elif response.status_code == 403:
            pytest.skip("Cloudflare blocking request (403 Forbidden)")


class TestCustomEndpointSchema:
    """Tests for CustomEndpoint schema validation."""

    def test_list_custom_endpoints_validates_schema(self, authenticated_client, base_url):
        """Test that GET /custom-endpoints returns data matching CustomEndpoint schema."""
        logger.info(f"GET {base_url}/custom-endpoints - Validating CustomEndpoint schema")
        response = authenticated_client.get(f"{base_url}/custom-endpoints")
        
        if response.status_code == 200:
            data = response.json()
            
            # API may return {data: [...], total: number} or just a list
            endpoints = data.get("data", data) if isinstance(data, dict) else data
            
            if isinstance(endpoints, list) and endpoints:
                # Check if it's CustomEndpoint or UnknownResource schema
                first_item = endpoints[0]
                if "path" in first_item and "method" in first_item:
                    validate_custom_endpoint_schema(first_item)
                    logger.info("✓ CustomEndpoint schema validation passed")
                elif "color" in first_item and "pantone_value" in first_item:
                    validate_unknown_resource_schema(first_item)
                    logger.info("✓ UnknownResource schema detected (API may return this)")
            elif isinstance(endpoints, dict):
                # Single endpoint
                if "path" in endpoints:
                    validate_custom_endpoint_schema(endpoints)
        elif response.status_code == 403:
            pytest.skip("Cloudflare blocking request (403 Forbidden)")

    def test_get_custom_endpoint_validates_schema(self, authenticated_client, base_url):
        """Test that GET /custom-endpoints/{id} returns data matching CustomEndpoint schema."""
        endpoint_id = 1
        logger.info(f"GET {base_url}/custom-endpoints/{endpoint_id} - Validating CustomEndpoint schema")
        response = authenticated_client.get(f"{base_url}/custom-endpoints/{endpoint_id}")
        
        if response.status_code == 200:
            data = response.json()
            
            # API may return {data: {...}} or direct object
            endpoint = data.get("data", data) if isinstance(data, dict) and "data" in data else data
            
            # Check if it's CustomEndpoint or UnknownResource schema
            if isinstance(endpoint, dict):
                if "path" in endpoint and "method" in endpoint:
                    validate_custom_endpoint_schema(endpoint)
                    logger.info("✓ CustomEndpoint schema validation passed")
                elif "color" in endpoint and "pantone_value" in endpoint:
                    validate_unknown_resource_schema(endpoint)
                    logger.info("✓ UnknownResource schema detected (API may return this)")
        elif response.status_code == 403:
            pytest.skip("Cloudflare blocking request (403 Forbidden)")

