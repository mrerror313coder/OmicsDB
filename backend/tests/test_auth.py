import pytest
from httpx import AsyncClient

from backend.app.main import app


@pytest.mark.asyncio
async def test_signup_and_login(tmp_path):
    import httpx
    transport = httpx.ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # Signup
        r = await ac.post(
            "/auth/signup",
            json={
                "email": "test@example.com",
                "password": "secret",
                "full_name": "Test User",
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert data["email"] == "test@example.com"

        # Login
        r = await ac.post("/auth/login", json={"email": "test@example.com", "password": "secret"})
        assert r.status_code == 200
        data = r.json()
        assert "access_token" in data

        token = data["access_token"]
        # Me
        headers = {"Authorization": f"Bearer {token}"}
        r = await ac.get("/auth/me", headers=headers)
        assert r.status_code == 200
        data = r.json()
        assert data["email"] == "test@example.com"
