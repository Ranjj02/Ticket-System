"""Auth: register, login, token protection, admin role."""
from tests.conftest import ADMIN_EMAIL


class TestRegister:
    def test_register_returns_token_and_user(self, client):
        res = client.post(
            "/api/auth/register",
            json={"name": "Asha", "email": "asha@test.com", "password": "secret123"},
        )
        assert res.status_code == 201
        body = res.json()
        assert body["token_type"] == "bearer"
        assert body["access_token"]
        assert body["user"]["email"] == "asha@test.com"
        assert body["user"]["name"] == "Asha"
        assert body["user"]["is_admin"] is False
        assert "password" not in body["user"]
        assert "password_hash" not in body["user"]

    def test_email_is_normalised_to_lowercase(self, client):
        res = client.post(
            "/api/auth/register",
            json={"name": "Asha", "email": "  Asha@Test.COM ", "password": "secret123"},
        )
        assert res.json()["user"]["email"] == "asha@test.com"

    def test_duplicate_email_is_rejected(self, client, register):
        register(email="dup@test.com")
        res = client.post(
            "/api/auth/register",
            json={"name": "Other", "email": "DUP@test.com", "password": "secret123"},
        )
        assert res.status_code == 409
        assert "already registered" in res.json()["detail"]

    def test_short_password_is_rejected(self, client):
        res = client.post(
            "/api/auth/register", json={"name": "A", "email": "a@test.com", "password": "123"}
        )
        assert res.status_code == 422

    def test_invalid_email_is_rejected(self, client):
        res = client.post(
            "/api/auth/register", json={"name": "A", "email": "not-an-email", "password": "secret123"}
        )
        assert res.status_code == 422

    def test_configured_admin_email_gets_admin_role(self, register):
        assert register(email=ADMIN_EMAIL)["user"]["is_admin"] is True


class TestLogin:
    def test_login_with_valid_credentials(self, client, register):
        register(email="log@test.com", password="secret123")
        res = client.post("/api/auth/login", json={"email": "log@test.com", "password": "secret123"})
        assert res.status_code == 200
        assert res.json()["access_token"]
        assert res.json()["user"]["email"] == "log@test.com"

    def test_login_with_wrong_password(self, client, register):
        register(email="log@test.com", password="secret123")
        res = client.post("/api/auth/login", json={"email": "log@test.com", "password": "wrong-pass"})
        assert res.status_code == 401
        assert res.json()["detail"] == "Invalid email or password"

    def test_login_with_unknown_email(self, client):
        res = client.post("/api/auth/login", json={"email": "ghost@test.com", "password": "secret123"})
        assert res.status_code == 401


class TestProtection:
    def test_me_requires_a_token(self, client):
        assert client.get("/api/auth/me").status_code == 401

    def test_me_rejects_a_garbage_token(self, client):
        res = client.get("/api/auth/me", headers={"Authorization": "Bearer not.a.jwt"})
        assert res.status_code == 401

    def test_me_returns_current_user(self, client, register):
        auth = register(email="me@test.com")
        res = client.get("/api/auth/me", headers=auth["headers"])
        assert res.status_code == 200
        assert res.json()["email"] == "me@test.com"
