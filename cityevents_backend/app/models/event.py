"""Schemas for the city guide and demo bookings."""

import datetime as dt
from typing import Literal

from pydantic import BaseModel, Field

SortOrder = Literal["rating", "price", "date"]
BookingStatus = Literal["mock_confirmed"]


class City(BaseModel):
    """City in the demo catalog."""

    id: int
    name: str
    country: str


class Category(BaseModel):
    """Event category and its icon key."""

    id: int
    name: str
    icon: str


class Review(BaseModel):
    """Read-only review attached to an event."""

    id: int
    event_id: int
    author: str
    rating: float = Field(ge=0, le=5)
    text: str


class Event(BaseModel):
    """Event summary in a paginated catalog."""

    id: int
    city_id: int
    category_id: int
    title: str
    description: str
    address: str
    working_hours: str
    rating: float = Field(ge=0, le=5)
    image_url: str
    price_from: int = Field(ge=0)
    date_start: dt.date
    date_end: dt.date
    average_check: int | None = Field(default=None, ge=0)
    review_count: int = Field(default=0, ge=0)
    visitor_note: str = ""
    photo_caption: str = ""

    @property
    def effective_check(self) -> int:
        """Use the starting price for older entries without an average check."""
        return self.price_from if self.average_check is None else self.average_check


class EventDetails(Event):
    """Event summary with all of its reviews."""

    reviews: list[Review]


class EventPage(BaseModel):
    """Page of events with the total number of matching records."""

    items: list[Event]
    total: int
    page: int
    page_size: int


class BookingRequest(BaseModel):
    """Requested local date, time and party size for a demo booking."""

    event_id: int = Field(gt=0)
    date: dt.date
    time: dt.time
    guests: int = Field(gt=0)


class Booking(BookingRequest):
    """Booking retained in memory until the API exits."""

    id: int
    created_at: dt.datetime
    status: BookingStatus = "mock_confirmed"


class BookingConfirmation(BaseModel):
    """Acknowledgment returned after a booking is stored."""

    id: int
    status: BookingStatus
    message: str = "Демо: оплата не подключена"
