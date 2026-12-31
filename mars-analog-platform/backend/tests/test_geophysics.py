import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_geophysical_sources_are_traceable_and_scoped():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/geophysics/sources")

    assert response.status_code == 200
    sources = response.json()
    assert {source["planet"] for source in sources} == {"Earth", "Mars"}
    assert {source["modality"] for source in sources} == {"magnetic", "electric"}
    assert all(source["archive_url"].startswith("https://") for source in sources)
    assert all(source["measured_parameters"] and source["units"] for source in sources)
    assert any("not a static electrostatic potential" in source["comparison_note"] for source in sources)
    assert not any("value" in source or "score" in source for source in sources)


@pytest.mark.asyncio
async def test_geophysical_sources_do_not_change_terrain_model_features():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/models")

    assert response.status_code == 200
    assert all(len(model["features"]) == 10 for model in response.json())
