import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.database import Base, get_db
from app.models import user, book, borrow_record  # noqa: F401

TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def admin_token(client):
    client.post("/api/auth/register", json={
        "email": "admin@test.com",
        "full_name": "Admin User",
        "password": "adminpass123",
        "role": "admin",
    })
    resp = client.post("/api/auth/login", json={"email": "admin@test.com", "password": "adminpass123"})
    return resp.json()["access_token"]


@pytest.fixture()
def member_token(client):
    client.post("/api/auth/register", json={
        "email": "member@test.com",
        "full_name": "Member User",
        "password": "memberpass123",
        "role": "member",
    })
    resp = client.post("/api/auth/login", json={"email": "member@test.com", "password": "memberpass123"})
    return resp.json()["access_token"]
