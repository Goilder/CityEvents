"""Catalog search and event details endpoints."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from pydantic import BeforeValidator

from ..config import DEFAULT_CITY_ID
from ..dependencies import CatalogDependency, PaginationDependency
from ..models.event import EventDetails, EventPage, SortOrder

router = APIRouter(prefix="/events", tags=["events"])


def blank_city_to_none(value: object) -> object:
    """Treat a blank city query value as an omitted city."""
    return None if isinstance(value, str) and not value.strip() else value


CityQuery = Annotated[int | None, BeforeValidator(blank_city_to_none)]


@router.get("")
def list_events(
    catalog: CatalogDependency,
    pagination: PaginationDependency,
    city_id: Annotated[CityQuery, Query()] = None,
    category_id: int | None = None,
    q: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    sort: SortOrder = "rating",
    max_check: Annotated[int | None, Query(ge=0)] = None,
    min_rating: Annotated[float | None, Query(ge=0, le=5)] = None,
) -> EventPage:
    """Find events in the selected city and return a page of results."""
    if date_from is not None and date_to is not None and date_from > date_to:
        raise RequestValidationError(
            [
                {
                    "type": "value_error",
                    "loc": ("query", "date_to"),
                    "msg": "date_to must be on or after date_from",
                    "input": date_to.isoformat(),
                }
            ]
        )
    matches = catalog.search(
        city_id=DEFAULT_CITY_ID if city_id is None else city_id,
        category_id=category_id,
        q=q,
        date_from=date_from,
        date_to=date_to,
        sort=sort,
        max_check=max_check,
        min_rating=min_rating,
    )
    return pagination.apply(matches)


@router.get("/{id}", responses={404: {"description": "Событие не найдено"}})
def get_event(id: int, catalog: CatalogDependency) -> EventDetails:
    """Return one event and its reviews."""
    event = catalog.details(id)
    if event is None:
        raise HTTPException(status_code=404, detail="Событие не найдено")
    return event
