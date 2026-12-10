"""Verify automatic filtering while the mobile drawer remains available."""

import asyncio
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from cityevents_flet.ui.filters import MAX_BUDGET, FilterPanel
from cityevents_flet.ui.home_view import HomeView


def test_latest_budget_wins_and_drawer_stays_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Apply zero for free events and drop a late response from an earlier limit."""
    monkeypatch.setenv("CITYEVENTS_DATA_DIR", str(tmp_path))

    async def simulate() -> None:
        started = asyncio.Event()
        release = asyncio.Event()
        received = []

        async def get(path: str, **params):
            assert path == "/events"
            received.append(params["max_check"])
            if params["max_check"] == 1400:
                started.set()
                await release.wait()
                return {"items": [], "total": 3}, False
            return {"items": [], "total": 0}, False

        page = SimpleNamespace(width=390, update=lambda: None)
        home = HomeView(page, SimpleNamespace(get=get))
        home.has_options = True
        home.build()
        assert home.filters.budget.min == 0
        assert home.filters.budget.max == MAX_BUDGET
        await home.toggle_sidebar(None)
        home.filters.budget.value = 1400
        earlier = asyncio.create_task(home.search())
        await started.wait()

        home.filters.budget.value = 0
        await home.filters.budget.on_change(
            SimpleNamespace(name="change", control=home.filters.budget)
        )
        release.set()
        await earlier

        assert received == [1400, 0]
        assert home.applied["max_check"] == 0 and home.total == 0
        assert home.filters.budget_amount.value == "Бесплатно"
        assert home.sidebar.visible and home.shade.visible
        home.filters.clear_filter("max_check")
        assert home.filters.values()["max_check"] == MAX_BUDGET

    asyncio.run(simulate())


def test_date_labels_keep_their_prefixes() -> None:
    """Keep «С» and «По» before the dates after selecting and clearing them."""

    async def on_search(_):
        pass

    panel = FilterPanel(SimpleNamespace(), on_search, on_search, on_search)
    start, start_button = panel._date_buttons["date_from"]
    end, end_button = panel._date_buttons["date_to"]
    assert (start_button.text, end_button.text) == ("С дд.мм.гггг", "По дд.мм.гггг")

    start.value, end.value = date(2026, 12, 24), date(2026, 12, 31)
    asyncio.run(start.on_change(None))
    asyncio.run(end.on_change(None))
    assert (start_button.text, end_button.text) == ("С 24.12.2026", "По 31.12.2026")
    assert panel.values()["date_from"] == "2026-12-24"
    assert panel.values()["date_to"] == "2026-12-31"

    panel.clear()
    assert (start_button.text, end_button.text) == ("С дд.мм.гггг", "По дд.мм.гггг")


def test_initial_catalog_load_overlaps_filter_options(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Start the catalog request while the city and category lists are in flight."""
    monkeypatch.setenv("CITYEVENTS_DATA_DIR", str(tmp_path))

    async def simulate() -> None:
        catalog_started = asyncio.Event()

        async def get(path: str, **_params):
            if path == "/events":
                catalog_started.set()
                return {"items": [], "total": 0}, False
            await catalog_started.wait()
            if path == "/cities":
                return [{"id": 1, "name": "Москва"}], False
            return [{"id": 2, "name": "Кино", "icon": "movie"}], False

        page = SimpleNamespace(width=1240, update=lambda: None)
        home = HomeView(page, SimpleNamespace(get=get))
        home.build()
        await asyncio.wait_for(home.search(), timeout=2)
        assert home.state == "ready" and home.has_options
        assert home.categories[2]["name"] == "Кино"

    asyncio.run(simulate())
