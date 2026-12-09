"""API checks for health, catalog lookup and discovery."""

import pytest
from fastapi.testclient import TestClient

BASE = "/api/v1"


def test_health(client: TestClient) -> None:
    """The health check is JSON and the Swagger UI route is available."""
    response = client.get(f"{BASE}/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert client.get("/docs").status_code == 200


def test_cities_and_categories(client: TestClient) -> None:
    """Return all demo cities and the five category keys."""
    cities = client.get(f"{BASE}/cities")
    categories = client.get(f"{BASE}/categories")
    assert cities.status_code == categories.status_code == 200
    assert len(cities.json()) == 3
    assert cities.json()[0] == {"id": 1, "name": "Москва", "country": "Россия"}
    assert {item["icon"] for item in categories.json()} == {
        "local_cafe",
        "movie",
        "sports",
        "palette",
        "music_note",
    }


def test_list_events(client: TestClient) -> None:
    """Default to Moscow and filter by city and category when requested."""
    response = client.get(f"{BASE}/events")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    page = response.json()
    assert page["page"] == 1
    assert page["page_size"] == 20
    assert page["total"] == len(page["items"]) == 6
    assert {event["city_id"] for event in page["items"]} == {1}
    assert [event["rating"] for event in page["items"]] == sorted(
        (event["rating"] for event in page["items"]), reverse=True
    )
    blank = client.get(f"{BASE}/events", params={"city_id": "", "q": "  "})
    assert blank.json() == page
    filtered = client.get(f"{BASE}/events", params={"city_id": 2, "category_id": 4})
    assert filtered.status_code == 200
    assert [event["id"] for event in filtered.json()["items"]] == [10]


def test_search_q(client: TestClient) -> None:
    """Search Cyrillic case-insensitively in both the title and description."""
    for query, expected in (("  СВЕТ И ГОРОД ", 4), ("КИНОКРИТИКОМ", 2)):
        response = client.get(f"{BASE}/events", params={"q": query})
        assert response.status_code == 200
        assert [event["id"] for event in response.json()["items"]] == [expected]


def test_event_details(client: TestClient) -> None:
    """Include the selected event and two to four matching reviews."""
    response = client.get(f"{BASE}/events/1")
    assert response.status_code == 200
    detail = response.json()
    assert detail["id"] == 1
    assert 2 <= len(detail["reviews"]) <= 4
    assert all(review["event_id"] == 1 for review in detail["reviews"])


def test_event_404(client: TestClient) -> None:
    """Return a JSON 404 for an unknown event."""
    response = client.get(f"{BASE}/events/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Событие не найдено"}


def test_empty_search(client: TestClient) -> None:
    """Return a successful empty page when nothing matches."""
    response = client.get(f"{BASE}/events", params={"q": "ничего_не_найдено"})
    assert response.status_code == 200
    assert response.json() == {"items": [], "total": 0, "page": 1, "page_size": 20}


def test_budget_rating_and_card_metadata(client: TestClient) -> None:
    """Apply the budget and rating together, and expose local photos and review counts."""
    filtered = client.get(
        f"{BASE}/events", params={"max_check": 1000, "min_rating": 4.7}
    ).json()
    assert [event["id"] for event in filtered["items"]] == [4, 3]
    for event in filtered["items"]:
        details = client.get(f"{BASE}/events/{event['id']}").json()
        assert event["review_count"] == len(details["reviews"])
        assert event["average_check"] <= 1000
        image = client.get(event["image_url"])
        assert image.status_code == 200
        assert image.headers["content-type"] == "image/jpeg"


def test_dates_sort_and_pagination(client: TestClient) -> None:
    """Include overlapping events and take a page after sorting."""
    dates = client.get(
        f"{BASE}/events",
        params={"date_from": "2026-12-19", "date_to": "2026-12-19", "sort": "date"},
    ).json()
    assert [event["id"] for event in dates["items"]] == [4, 1, 3, 6, 5]
    price = client.get(
        f"{BASE}/events", params={"sort": "price", "page": 2, "page_size": 2}
    ).json()
    assert price["total"] == 6
    assert price["page"] == 2 and price["page_size"] == 2
    assert [event["price_from"] for event in price["items"]] == [800, 1200]


@pytest.mark.parametrize(
    "params",
    [
        {"city_id": "Москва"},
        {"page": "0"},
        {"page_size": "-1"},
        {"sort": "unknown"},
        {"date_from": "not-a-date"},
        {"date_from": "2026-12-20", "date_to": "2026-12-19"},
        {"min_rating": "5.5"},
        {"max_check": "-10"},
    ],
)
def test_invalid_event_filters(client: TestClient, params: dict[str, str]) -> None:
    """Reject invalid query fields using the FastAPI validation response."""
    response = client.get(f"{BASE}/events", params=params)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][0] == "query"


def test_cors_preflight(client: TestClient) -> None:
    """A local web client can send JSON requests to the demo API."""
    response = client.options(
        f"{BASE}/bookings",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "*"
