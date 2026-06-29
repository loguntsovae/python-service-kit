import pytest
from unittest.mock import patch


@pytest.mark.asyncio
async def test_liveness(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_readiness_healthy(client):
    with patch("app.health.check_db_connection", return_value=True):
        response = await client.get("/ready")
    assert response.status_code == 200
    assert response.json()["checks"]["database"] == "ok"


@pytest.mark.asyncio
async def test_readiness_degraded(client):
    with patch("app.health.check_db_connection", return_value=False):
        response = await client.get("/ready")
    assert response.status_code == 503
