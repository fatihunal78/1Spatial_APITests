"""
Pytest configuration and shared fixtures for API tests.
"""
import pytest
import requests

# Base URL for the ReqRes API
BASE_URL = "https://reqres.in/api"


@pytest.fixture(scope="session")
def api_client():
    """
    Provides a requests session for API calls.
    """
    session = requests.Session()
    session.base_url = BASE_URL
    # Add User-Agent header to avoid Cloudflare blocking
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
        "Content-Type": "application/json"
    })
    return session


@pytest.fixture
def base_url():
    """
    Returns the base URL for the API.
    """
    return BASE_URL


@pytest.fixture
def authenticated_client(api_client):
    """
    Provides an authenticated API client with Bearer token.
    Note: For testing purposes, we'll use a test token.
    In real scenarios, you would login first to get a token.
    """
    # For reqres.in test API, we can use a test token
    # In practice, you'd get this from /login or /register endpoint
    test_token = "test_token_12345"
    api_client.headers.update({"Authorization": f"Bearer {test_token}"})
    return api_client


