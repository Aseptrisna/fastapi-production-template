import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code == 200

    body = response.json()
    assert body["success"] is True
    assert body["code"] == "SUCCESS"
    assert body["data"]["status"] == "healthy"
    assert "version" in body["data"]


@pytest.mark.asyncio
async def test_health_check_has_request_id(client: AsyncClient):
    response = await client.get("/health")
    assert "x-request-id" in response.headers
