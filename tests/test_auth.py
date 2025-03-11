import requests
import pytest

BASE_URL = "http://localhost:8000/api/v1"

def test_register_and_login():
    # Test registration
    register_data = {
        "email": "test@example.com",
        "password": "password123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    assert response.status_code == 200
    assert "access_token" in response.json()
    
    # Test login
    login_data = {
        "username": "test@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_register_duplicate_email():
    register_data = {
        "email": "test@example.com",
        "password": "password123"
    }
    
    # First registration should succeed
    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    assert response.status_code == 200
    
    # Second registration with same email should fail
    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    assert response.status_code == 400

def test_login_invalid_credentials():
    login_data = {
        "username": "wrong@example.com",
        "password": "wrongpassword",
        "grant_type": "password"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    assert response.status_code == 401 