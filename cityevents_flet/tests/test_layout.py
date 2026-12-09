"""Verify that the grid uses the actual space beside the sidebar."""

from types import SimpleNamespace

import flet as ft

from cityevents_flet.services.api_client import ApiClient
from cityevents_flet.ui.home_view import HomeView

EVENT = {
    "id": 1,
    "city_id": 1,
    "category_id": 2,
    "title": "Вечер кино",
    "address": "Котельническая набережная, 1/15",
    "description": "Сеанс короткометражек.",
    "date_start": "2026-12-19",
    "date_end": "2026-12-19",
    "working_hours": "19:00–21:00",
    "price_from": 500,
    "rating": 4.8,
    "image_url": "/event-images/01.jpg",
}


def test_catalog_grid_and_empty_state(tmp_path, monkeypatch) -> None:
    """Keep two readable cards on desktop and a centered column on mobile."""
    monkeypatch.setenv("CITYEVENTS_DATA_DIR", str(tmp_path))
    page = SimpleNamespace(width=1240)
    home = HomeView(page, ApiClient())
    home.items = [EVENT, {**EVENT, "id": 2}]
    home.total = 2
    home.state = "ready"
    home.build()
    assert home.sidebar.visible
    assert isinstance(home.summary.content, ft.Column)
    assert [card.col for card in home.results.content.controls] == [6, 6]

    page.width = 390
    home.build()
    assert not home.sidebar.visible
    assert [card.col for card in home.results.content.controls] == [12, 12]

    home.items = []
    home.total = 0
    home.build()
    assert home.results.content.width == 0.88 * home.view_width
