import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_activity(client: AsyncClient):
    response = await client.post("/api/v1/activities", json={"name": "Running"})
    assert response.status_code == 201

    body = response.json()
    assert body["success"] is True
    assert body["code"] == "CREATED"
    assert body["data"]["name"] == "Running"
    assert "id" in body["data"]
    assert "created_at" in body["data"]


@pytest.mark.asyncio
async def test_list_activities(client: AsyncClient):
    # Create two activities
    await client.post("/api/v1/activities", json={"name": "Activity A"})
    await client.post("/api/v1/activities", json={"name": "Activity B"})

    response = await client.get("/api/v1/activities")
    assert response.status_code == 200

    body = response.json()
    assert body["success"] is True
    assert isinstance(body["data"], list)
    assert body["meta"] is not None
    assert body["meta"]["total"] >= 2


@pytest.mark.asyncio
async def test_get_activity_by_id(client: AsyncClient):
    # Create one
    create_resp = await client.post("/api/v1/activities", json={"name": "Reading"})
    activity_id = create_resp.json()["data"]["id"]

    # Fetch it
    response = await client.get(f"/api/v1/activities/{activity_id}")
    assert response.status_code == 200
    assert response.json()["data"]["id"] == activity_id


@pytest.mark.asyncio
async def test_get_activity_not_found(client: AsyncClient):
    response = await client.get("/api/v1/activities/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


@pytest.mark.asyncio
async def test_update_activity(client: AsyncClient):
    create_resp = await client.post("/api/v1/activities", json={"name": "Old Name"})
    activity_id = create_resp.json()["data"]["id"]

    response = await client.patch(f"/api/v1/activities/{activity_id}", json={"name": "New Name"})
    assert response.status_code == 200
    assert response.json()["data"]["name"] == "New Name"


@pytest.mark.asyncio
async def test_delete_activity(client: AsyncClient):
    create_resp = await client.post("/api/v1/activities", json={"name": "To Delete"})
    activity_id = create_resp.json()["data"]["id"]

    response = await client.delete(f"/api/v1/activities/{activity_id}")
    assert response.status_code == 200

    # Verify it's gone
    get_resp = await client.get(f"/api/v1/activities/{activity_id}")
    assert get_resp.status_code == 404
