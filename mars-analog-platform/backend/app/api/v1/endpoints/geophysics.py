from fastapi import APIRouter

from app.schemas.geophysics import GeophysicalSource
from app.services.geophysics_service import list_geophysical_sources

router = APIRouter()


@router.get("/sources", response_model=list[GeophysicalSource])
async def get_geophysical_sources():
    """List scientifically scoped public sources for field-context comparisons."""
    return list_geophysical_sources()
