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


@pytest.mark.asyncio
async def test_maven_measurements_distinguish_derived_and_direct_attributes():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/geophysics/measurements")

    assert response.status_code == 200
    measurements = {item["source_id"]: item for item in response.json()}
    assert set(measurements) == {"earth_mms_fields", "mars_maven_mag", "mars_maven_sc_potential"}

    earth = measurements["earth_mms_fields"]
    assert earth["planet"] == "Earth" and earth["units"] == "nT"
    assert len(earth["hourly_averages"]) == 24
    assert sum(p["sample_count"] for p in earth["hourly_averages"]) == 1082182
    magnetic = measurements["mars_maven_mag"]
    assert magnetic["measurement_basis"] == "derived_attribute"
    assert magnetic["source_parameters"] == ["Bx", "By", "Bz"]
    assert "sqrt(Bx^2 + By^2 + Bz^2)" in magnetic["derivation"]
    assert magnetic["sample_count"] == 86399
    assert magnetic["summary"]["mean"] == pytest.approx(11.007572)
    assert sum(point["sample_count"] for point in magnetic["hourly_averages"]) == 86399

    potential = measurements["mars_maven_sc_potential"]
    assert potential["measurement_basis"] == "direct_measurement"
    assert potential["units"] == "V"
    assert potential["sample_count"] == 2939
    assert "greater than 50" in potential["quality_filter"]
    assert potential["checksum_origin"] == "computed locally"
    assert sum(point["sample_count"] for point in potential["hourly_averages"]) == 2939


@pytest.mark.asyncio
async def test_geophysical_catalogue_marks_only_ingested_sources_as_loaded():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/geophysics/sources")

    assert response.status_code == 200
    loaded = {item["source_id"] for item in response.json() if item["data_status"] == "sample_loaded"}
    assert loaded == {"earth_mms_fields", "mars_maven_mag", "mars_maven_sc_potential"}
