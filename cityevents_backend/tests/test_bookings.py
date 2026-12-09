"""Booking creation, in-memory listing and validation."""

from datetime import datetime

from fastapi.testclient import TestClient

URL = "/api/v1/bookings"
BOOKING = {"event_id": 1, "date": "2026-12-19", "time": "12:00", "guests": 2}


def test_create_booking(client: TestClient) -> None:
    """Confirm a booking and expose its stored values through the list endpoint."""
    assert client.get(URL).json() == []
    response = client.post(URL, json=BOOKING)
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "status": "mock_confirmed",
        "message": "Демо: оплата не подключена",
    }
    second = client.post(URL, json={**BOOKING, "guests": 3})
    assert second.json()["id"] == 2
    listing = client.get(URL)
    assert listing.status_code == 200
    first, second = listing.json()
    assert [first["id"], second["id"]] == [1, 2]
    assert first["event_id"] == BOOKING["event_id"]
    assert first["date"] == BOOKING["date"]
    assert first["time"] == "12:00:00"
    assert [first["guests"], second["guests"]] == [2, 3]
    assert first["status"] == "mock_confirmed"
    assert datetime.fromisoformat(first["created_at"]).tzinfo is not None


def test_invalid_booking(client: TestClient) -> None:
    """Reject invalid data and unknown events without creating any records."""
    invalid = client.post(URL, json={**BOOKING, "guests": 0})
    assert invalid.status_code == 422
    assert invalid.json()["detail"][0]["loc"] == ["body", "guests"]
    assert client.post(URL, json={**BOOKING, "event_id": 999}).status_code == 404
    assert client.get(URL).json() == []
