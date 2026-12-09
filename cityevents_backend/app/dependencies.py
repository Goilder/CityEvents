"""Shared JSON loading, app state access and pagination."""

from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, TypeVar

from fastapi import Depends, Query, Request
from pydantic import BaseModel, TypeAdapter

from .config import DEFAULT_PAGE_SIZE
from .models.event import Event, EventPage
from .services.bookings_service import BookingStore
from .services.events_service import EventCatalog

Model = TypeVar("Model", bound=BaseModel)


def load_records(path: Path, model: type[Model]) -> list[Model]:
    """Read and validate a UTF-8 JSON array of records."""
    return TypeAdapter(list[model]).validate_json(path.read_text(encoding="utf-8"))


def get_catalog(request: Request) -> EventCatalog:
    """Access the catalog loaded during application startup."""
    return request.app.state.catalog


def get_bookings(request: Request) -> BookingStore:
    """Access the booking store for this application instance."""
    return request.app.state.bookings


@dataclass(frozen=True)
class Pagination:
    """Represent validated page parameters and build the response."""

    page: Annotated[int, Query(ge=1)] = 1
    page_size: Annotated[int, Query(ge=1)] = DEFAULT_PAGE_SIZE

    def apply(self, events: list[Event]) -> EventPage:
        """Return the requested slice and the total before slicing."""
        start = (self.page - 1) * self.page_size
        return EventPage(
            items=events[start : start + self.page_size],
            total=len(events),
            page=self.page,
            page_size=self.page_size,
        )


CatalogDependency = Annotated[EventCatalog, Depends(get_catalog)]
BookingsDependency = Annotated[BookingStore, Depends(get_bookings)]
PaginationDependency = Annotated[Pagination, Depends()]
