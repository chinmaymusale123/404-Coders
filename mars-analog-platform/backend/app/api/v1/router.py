from fastapi import APIRouter

from app.api.v1.endpoints import health, models, datasets, analyses, candidates, geophysics

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(models.router, prefix="/models", tags=["Models"])
api_router.include_router(datasets.router, prefix="/datasets", tags=["Datasets"])
api_router.include_router(analyses.router, prefix="/analyses", tags=["Analyses"])
api_router.include_router(candidates.router, prefix="/candidates", tags=["Candidates"])
api_router.include_router(geophysics.router, prefix="/geophysics", tags=["Geophysics"])

# Keep legacy name for backwards compat
router = api_router
