import pytest

BOOK_PAYLOAD = {
    "title": "The Pragmatic Programmer",
    "author": "David Thomas",
    "isbn": "9780135957059",
    "total_copies": 2,
}


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def create_book(client, admin_token, isbn_suffix="0"):
    payload = {**BOOK_PAYLOAD, "isbn": f"978013595705{isbn_suffix}"}
    resp = client.post("/api/books/", json=payload, headers=auth_header(admin_token))
    assert resp.status_code == 201
    return resp.json()["id"]


def test_borrow_book(client, admin_token, member_token):
    book_id = create_book(client, admin_token, "1")
    resp = client.post("/api/borrows/borrow", json={"book_id": book_id}, headers=auth_header(member_token))
    assert resp.status_code == 201
    assert resp.json()["status"] == "borrowed"


def test_borrow_unavailable_book(client, admin_token, member_token):
    # Create a book with only 1 copy
    resp = client.post("/api/books/", json={**BOOK_PAYLOAD, "isbn": "0000000001", "total_copies": 1},
                       headers=auth_header(admin_token))
    book_id = resp.json()["id"]
    # First borrow
    client.post("/api/borrows/borrow", json={"book_id": book_id}, headers=auth_header(member_token))
    # Register second member
    client.post("/api/auth/register", json={
        "email": "member2@test.com", "full_name": "Member 2",
        "password": "pass123", "role": "member",
    })
    token2 = client.post("/api/auth/login", json={"email": "member2@test.com", "password": "pass123"}).json()["access_token"]
    # Second borrow should fail
    resp2 = client.post("/api/borrows/borrow", json={"book_id": book_id}, headers=auth_header(token2))
    assert resp2.status_code == 400
    assert "available" in resp2.json()["detail"].lower()


def test_return_book(client, admin_token, member_token):
    book_id = create_book(client, admin_token, "2")
    borrow_resp = client.post("/api/borrows/borrow", json={"book_id": book_id}, headers=auth_header(member_token))
    record_id = borrow_resp.json()["id"]
    return_resp = client.post(f"/api/borrows/return/{record_id}", headers=auth_header(member_token))
    assert return_resp.status_code == 200
    assert return_resp.json()["status"] == "returned"


def test_get_my_history(client, member_token):
    resp = client.get("/api/borrows/my-history", headers=auth_header(member_token))
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_all_records_admin_only(client, admin_token, member_token):
    admin_resp = client.get("/api/borrows/all", headers=auth_header(admin_token))
    assert admin_resp.status_code == 200

    member_resp = client.get("/api/borrows/all", headers=auth_header(member_token))
    assert member_resp.status_code == 403


def test_duplicate_borrow_blocked(client, admin_token, member_token):
    book_id = create_book(client, admin_token, "3")
    client.post("/api/borrows/borrow", json={"book_id": book_id}, headers=auth_header(member_token))
    resp = client.post("/api/borrows/borrow", json={"book_id": book_id}, headers=auth_header(member_token))
    assert resp.status_code == 400
    assert "already have" in resp.json()["detail"].lower()
