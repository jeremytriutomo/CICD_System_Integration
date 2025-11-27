# test.py

import pytest
from main import app, logout_user


@pytest.fixture
def client():
    """
    Flask test client fixture.
    Ensures a clean login state before each test.
    """
    app.config["TESTING"] = True
    with app.test_client() as client:
        logout_user()  # reset current_user before each test
        yield client


def test_login_valid_account(client):
    """
    Login should succeed with a valid username and password.
    """
    response = client.post(
        "/login",
        json={"username": "admin", "password": "password123"},
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["user"] == "admin"


def test_login_invalid_account_wrong_password(client):
    """
    Login should fail with an incorrect password.
    """
    response = client.post(
        "/login",
        json={"username": "admin", "password": "wrongpassword"},
    )

    assert response.status_code == 401
    data = response.get_json()
    assert data["success"] is False
    assert "invalid" in data["message"].lower()


def test_login_invalid_account_unknown_user(client):
    """
    Login should fail for a non-existent user.
    """
    response = client.post(
        "/login",
        json={"username": "unknown", "password": "password123"},
    )

    assert response.status_code == 401
    data = response.get_json()
    assert data["success"] is False
    assert "invalid" in data["message"].lower()


def test_subtract_with_login(client):
    """
    Subtract endpoint should work correctly AFTER successful login.
    """
    # First, login
    login_resp = client.post(
        "/login",
        json={"username": "admin", "password": "password123"},
    )
    assert login_resp.status_code == 200

    # Then call subtract
    resp = client.get("/subtract/10/4")
    assert resp.status_code == 200

    data = resp.get_json()
    assert data["result"] == 6
    assert data["user"] == "admin"


def test_subtract_without_login(client):
    """
    Subtract endpoint should return 401 if user is NOT logged in.
    """
    resp = client.get("/subtract/5/2")
    assert resp.status_code == 401

    data = resp.get_json()
    assert data["error"] == "unauthorized"
    assert "login" in data["message"].lower()
