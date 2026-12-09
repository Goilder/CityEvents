"""Category catalog endpoint."""

from fastapi import APIRouter

from ..dependencies import CatalogDependency
from ..models.event import Category

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("")
def list_categories(catalog: CatalogDependency) -> list[Category]:
    """Return all categories."""
    return catalog.categories
