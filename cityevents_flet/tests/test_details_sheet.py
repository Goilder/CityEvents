"""Verify that event details slide up with a separate booking action."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import flet as ft
import pytest

from cityevents_flet.ui.details_sheet import show_details

EVENT = {
    "id": 1,
    "title": "Вечер кино",
    "description": "Сеанс короткометражек.",
    "address": "Котельническая набережная, 1/15",
    "date_start": "2026-12-19",
    "date_end": "2026-12-19",
    "working_hours": "19:00–21:00",
    "image_url": "/event-images/01.jpg",
    "rating": 4.8,
    "price_from": 500,
    "review_count": 0,
    "reviews": [],
}


@pytest.mark.parametrize("width", [390, 1240])
def test_details_and_booking_are_bottom_sheets(width: int) -> None:
    """Keep the booking action outside the scrolling content at both widths."""
    opened: list[ft.Control] = []
    closed: list[ft.Control] = []
    page = SimpleNamespace(
        width=width,
        height=800,
        open=opened.append,
        close=closed.append,
        update=lambda: None,
    )
    api = SimpleNamespace(get=AsyncMock(return_value=(EVENT, False)))

    asyncio.run(show_details(page, EVENT, api, lambda _: False, lambda _: True))

    sheet = opened[0]
    assert isinstance(sheet, ft.BottomSheet)
    assert not sheet.show_drag_handle and sheet.enable_drag
    assert sheet.content.width == min(780, width)
    header, body, footer = sheet.content.content.controls
    title, handle, close = header.content.controls
    assert title.value == "Подробности события"
    assert handle.height == 4 and close.content.tooltip == "Закрыть"
    assert body.scroll == ft.ScrollMode.AUTO
    assert footer.visible
    button = (
        footer.content.controls[-1]
        if isinstance(footer.content, ft.Row)
        else footer.content
    )
    assert button.text == "Забронировать"
    asyncio.run(button.on_click(None))
    assert closed == [sheet]
    assert isinstance(opened[1], ft.BottomSheet)
