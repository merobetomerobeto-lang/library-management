import pytest


def test_register_success(client):
    resp = client.post("/api/auth/register", json={
        "email": "newuser@test.com",
        "full_name": "New User",
        "password": "password123",
        "role": "member",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "newuser@test.com"
    assert data["role"] == "member"


def test_register_duplicate_email(client):
    payload = {"email": "dup@test.com", "full_name": "Dup", "password": "pass123", "role": "member"}
    client.post("/api/auth/register", json=payload)
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 400
    assert "already registered" in resp.json()["detail"]


def test_login_success(client):
    client.post("/api/auth/register", json={
        "email": "login@test.com", "full_name": "Login User",
        "password": "pass123", "role": "member",
    })
    resp = client.post("/api/auth/login", json={"email": "login@test.com", "password": "pass123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_wrong_password(client):
    resp = client.post("/api/auth/login", json={"email": "login@test.com", "password": "wrongpass"})
    assert resp.status_code == 401


def test_protected_route_no_token(client):
    resp = client.get("/api/books/")
    assert resp.status_code == 401


def test_get_me(client, member_token):
    resp = client.get("/api/users/me", headers={"Authorization": f"Bearer {member_token}"})
    assert resp.status_code == 200
    assert resp.json()["role"] == "member"
