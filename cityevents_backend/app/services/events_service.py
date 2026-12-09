"""In-memory event lookup, filtering and ordering."""

from collections import defaultdict
from datetime import date

from ..models.event import Category, City, Event, EventDetails, Review, SortOrder


class EventCatalog:
    """Index the demo events and reviews and expose their catalog data."""

    def __init__(
        self,
        cities: list[City],
        categories: list[Category],
        events: list[Event],
        reviews: list[Review],
    ) -> None:
        self.cities = cities
        self.categories = categories
        self._reviews: dict[int, list[Review]] = defaultdict(list)
        for review in reviews:
            self._reviews[review.event_id].append(review)
        self._events = {
            event.id: event.model_copy(
                update={"review_count": len(self._reviews.get(event.id, []))}
            )
            for event in events
        }

    def contains(self, event_id: int) -> bool:
        """Check whether a booking references a catalog event."""
        return event_id in self._events

    def details(self, event_id: int) -> EventDetails | None:
        """Look up an event with its reviews."""
        event = self._events.get(event_id)
        if event is None:
            return None
        return EventDetails(
            **event.model_dump(), reviews=self._reviews.get(event_id, [])
        )

    def search(
        self,
        *,
        city_id: int,
        category_id: int | None,
        q: str | None,
        date_from: date | None,
        date_to: date | None,
        sort: SortOrder,
        max_check: int | None = None,
        min_rating: float | None = None,
    ) -> list[Event]:
        """Filter by city, category, text and overlapping inclusive dates."""
        needle = (q or "").strip().casefold()
        matches = [
            event
            for event in self._events.values()
            if event.city_id == city_id
            and (category_id is None or event.category_id == category_id)
            and (date_from is None or event.date_end >= date_from)
            and (date_to is None or event.date_start <= date_to)
            and (max_check is None or event.effective_check <= max_check)
            and (min_rating is None or event.rating >= min_rating)
            and (
                not needle
                or needle in event.title.casefold()
                or needle in event.description.casefold()
            )
        ]
        if sort == "price":
            return sorted(matches, key=lambda event: (event.price_from, event.id))
        if sort == "date":
            return sorted(matches, key=lambda event: (event.date_start, event.id))
        return sorted(matches, key=lambda event: (-event.rating, event.id))
