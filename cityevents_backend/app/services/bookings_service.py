"""Thread-safe in-memory storage for demo bookings."""

from datetime import UTC, datetime
from threading import Lock

from ..models.event import Booking, BookingRequest


class BookingStore:
    """Keep bookings in creation order and allocate IDs under a lock."""

    def __init__(self) -> None:
        self._bookings: dict[int, Booking] = {}
        self._lock = Lock()

    def create(self, request: BookingRequest) -> Booking:
        """Store and return a confirmed demo booking."""
        with self._lock:
            booking = Booking(
                **request.model_dump(),
                id=len(self._bookings) + 1,
                created_at=datetime.now(UTC),
            )
            self._bookings[booking.id] = booking
            return booking

    def list(self) -> list[Booking]:
        """Return a consistent snapshot of all bookings."""
        with self._lock:
            return list(self._bookings.values())
