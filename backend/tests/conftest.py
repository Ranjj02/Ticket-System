"""Shared fixtures: every test gets a fresh SQLite database file and an API client."""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app import security
from app.config import Settings
from app.main import create_app

ADMIN_EMAIL = "admin@test.com"


@pytest.fixture(autouse=True)
def _fast_hashing(monkeypatch):
    """Minimum bcrypt cost in tests; production keeps the default."""
    monkeypatch.setattr(security, "BCRYPT_ROUNDS", 4)


@pytest.fixture
def app(tmp_path):
    settings = Settings(
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        secret_key="test-secret-key-that-is-long-enough-for-hs256",
        admin_emails=frozenset({ADMIN_EMAIL}),
    )
    application = create_app(settings)
    yield application
    application.state.engine.dispose()


@pytest.fixture
def client(app) -> TestClient:
    return TestClient(app)


def future(days: int = 30) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).replace(microsecond=0).isoformat()


def past(days: int = 1) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).replace(microsecond=0).isoformat()


@pytest.fixture
def register(client) -> Callable[..., dict]:
    """Register a user and return {"token", "user", "headers"}."""

    def _register(email: str = "user@test.com", password: str = "secret123", name: str = "Test User"):
        res = client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
        assert res.status_code == 201, res.text
        body = res.json()
        return {**body, "headers": {"Authorization": f"Bearer {body['access_token']}"}}

    return _register


@pytest.fixture
def user_headers(register) -> dict:
    return register()["headers"]


@pytest.fixture
def admin_headers(register) -> dict:
    return register(email=ADMIN_EMAIL, name="Admin")["headers"]


def event_payload(**overrides) -> dict:
    payload = {
        "code": "CONC-001",
        "name": "Summer Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": future(30),
        "price": 49.99,
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


@pytest.fixture
def create_event(client, admin_headers) -> Callable[..., dict]:
    def _create(**overrides):
        res = client.post("/api/events", json=event_payload(**overrides), headers=admin_headers)
        assert res.status_code == 201, res.text
        return res.json()

    return _create
