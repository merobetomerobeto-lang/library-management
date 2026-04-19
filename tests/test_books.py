import pytest

BOOK_PAYLOAD = {
    "title": "Clean Code",
    "author": "Robert C. Martin",
    "isbn": "9780132350884",
    "description": "A handbook of agile software craftsmanship",
    "total_copies": 3,
}


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_create_book_admin(client, admin_token):
    resp = client.post("/api/books/", json=BOOK_PAYLOAD, headers=auth_header(admin_token))
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Clean Code"
    assert data["available_copies"] == 3


def test_create_book_member_forbidden(client, member_token):
    payload = {**BOOK_PAYLOAD, "isbn": "9780132350885"}
    resp = client.post("/api/books/", json=payload, headers=auth_header(member_token))
    assert resp.status_code == 403


def test_list_books(client, member_token):
    resp = client.get("/api/books/", headers=auth_header(member_token))
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_get_book_by_id(client, admin_token, member_token):
    create_resp = client.post("/api/books/", json={**BOOK_PAYLOAD, "isbn": "1111111111"}, headers=auth_header(admin_token))
    book_id = create_resp.json()["id"]
    resp = client.get(f"/api/books/{book_id}", headers=auth_header(member_token))
    assert resp.status_code == 200
    assert resp.json()["id"] == book_id


def test_get_book_not_found(client, member_token):
    resp = client.get("/api/books/99999", headers=auth_header(member_token))
    assert resp.status_code == 404


def test_update_book_admin(client, admin_token):
    create_resp = client.post("/api/books/", json={**BOOK_PAYLOAD, "isbn": "2222222222"}, headers=auth_header(admin_token))
    book_id = create_resp.json()["id"]
    resp = client.put(f"/api/books/{book_id}", json={"title": "Clean Code 2nd Ed"}, headers=auth_header(admin_token))
    assert resp.status_code == 200
    assert resp.json()["title"] == "Clean Code 2nd Ed"


def test_delete_book_admin(client, admin_token):
    create_resp = client.post("/api/books/", json={**BOOK_PAYLOAD, "isbn": "3333333333"}, headers=auth_header(admin_token))
    book_id = create_resp.json()["id"]
    resp = client.delete(f"/api/books/{book_id}", headers=auth_header(admin_token))
    assert resp.status_code == 200
    # Confirm it's gone
    get_resp = client.get(f"/api/books/{book_id}", headers=auth_header(admin_token))
    assert get_resp.status_code == 404


def test_delete_book_member_forbidden(client, admin_token, member_token):
    create_resp = client.post("/api/books/", json={**BOOK_PAYLOAD, "isbn": "4444444444"}, headers=auth_header(admin_token))
    book_id = create_resp.json()["id"]
    resp = client.delete(f"/api/books/{book_id}", headers=auth_header(member_token))
    assert resp.status_code == 403
