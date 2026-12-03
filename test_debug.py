"""Debug test"""
import httpx
import pytest

@pytest.mark.asyncio
async def test_simple():
    async with httpx.AsyncClient(base_url="http://nlu:8000") as client:
        resp = await client.get("/health")
        assert resp.status_code == 200
        print(f"Response: {resp.json()}")