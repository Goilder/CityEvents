"""Create and inspect demo bookings."""

from fastapi import APIRouter, HTTPException

from ..dependencies import BookingsDependency, CatalogDependency
from ..models.event import Booking, BookingConfirmation, BookingRequest

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.post("", responses={404: {"description": "Событие не найдено"}})
def create_booking(
    request: BookingRequest,
    catalog: CatalogDependency,
    bookings: BookingsDependency,
) -> BookingConfirmation:
    """Confirm and store a demo booking for a known event."""
    if not catalog.contains(request.event_id):
        raise HTTPException(status_code=404, detail="Событие не найдено")
    booking = bookings.create(request)
    return BookingConfirmation(id=booking.id, status=booking.status)


@router.get("")
def list_bookings(bookings: BookingsDependency) -> list[Booking]:
    """Return created bookings for debugging."""
    return bookings.list()
