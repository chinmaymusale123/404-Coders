from fastapi import APIRouter

from app.schemas.geophysics import GeophysicalMeasurement, GeophysicalSource
from app.services.geophysics_service import (
    list_geophysical_measurements,
    list_geophysical_sources,
)

router = APIRouter()


@router.get("/sources", response_model=list[GeophysicalSource])
async def get_geophysical_sources():
    """List scientifically scoped public sources for field-context comparisons."""
    return list_geophysical_sources()


@router.get("/measurements", response_model=list[GeophysicalMeasurement])
async def get_geophysical_measurements():
    """List validated local geophysical measurement summaries."""
    return list_geophysical_measurements()
