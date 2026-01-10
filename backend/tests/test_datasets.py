import pytest
from httpx import AsyncClient

from backend.app.main import app


@pytest.mark.asyncio
async def test_dataset_crud():
    import httpx
    transport = httpx.ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # ensure user
        r = await ac.post("/auth/signup", json={"email": "dsuser@example.com", "password": "secret"})
        assert r.status_code == 200

        r = await ac.post("/auth/login", json={"email": "dsuser@example.com", "password": "secret"})
        assert r.status_code == 200
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # create dataset
        r = await ac.post("/datasets/", json={"name": "Test DS", "description": "A dataset"}, headers=headers)
        assert r.status_code == 200
        ds = r.json()
        assert ds["name"] == "Test DS"
        ds_id = ds["id"]

        # get dataset
        r = await ac.get(f"/datasets/{ds_id}", headers=headers)
        assert r.status_code == 200

        # list datasets
        r = await ac.get("/datasets/", headers=headers)
        assert r.status_code == 200
        arr = r.json()
        assert any(x["id"] == ds_id for x in arr)

        # update
        r = await ac.put(f"/datasets/{ds_id}", json={"name": "Updated", "description": "Updated desc"}, headers=headers)
        assert r.status_code == 200
        assert r.json()["name"] == "Updated"

        # delete
        r = await ac.delete(f"/datasets/{ds_id}", headers=headers)
        assert r.status_code == 200
        assert r.json()["ok"] is True
