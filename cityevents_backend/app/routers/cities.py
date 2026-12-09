"""City catalog endpoint."""

from fastapi import APIRouter

from ..dependencies import CatalogDependency
from ..models.event import City

router = APIRouter(prefix="/cities", tags=["cities"])


@router.get("")
def list_cities(catalog: CatalogDependency) -> list[City]:
    """Return all cities."""
    return catalog.cities
