"""Verify that the launch zoom covers the viewport and that it can be skipped."""

import asyncio
from types import SimpleNamespace

import flet as ft
import pytest

from cityevents_flet.ui.launch_screen import MARK_SIZE, LaunchScreen


@pytest.mark.parametrize(("width", "height"), [(1240, 850), (390, 740)])
def test_zoom_covers_the_window(
    width: int, height: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Show the wordmark before the compass fills either window shape."""
    updates = []
    launch = LaunchScreen(SimpleNamespace(width=width, height=height))
    launch.page.update = lambda: updates.append(
        (
            launch._mark.opacity,
            launch._wordmark.opacity,
            launch._mark.scale,
            launch.layer.opacity,
        )
    )
    catalog = ft.Column(disabled=True)

    async def skip_delays(_delay: float) -> bool:
        return False

    monkeypatch.setattr(launch, "_interrupted", skip_delays)
    asyncio.run(launch.play(catalog))

    assert updates[0][:2] == (1, 0)
    assert updates[1][:2] == (1, 1)
    assert updates[2][1] == 0
    assert updates[2][2] * MARK_SIZE >= max(width, height)
    assert updates[-1][-1] == 0
    assert not catalog.disabled


def test_escape_skips_the_intro() -> None:
    """Escape leaves the remaining animation stages unapplied."""
    updates = []
    page = SimpleNamespace(width=390, height=740, update=lambda: updates.append(True))
    launch = LaunchScreen(page)

    async def play_and_skip() -> None:
        await launch.on_key(ft.KeyboardEvent("Escape", False, False, False, False))
        await launch.play(ft.Column(disabled=True))

    asyncio.run(play_and_skip())
    assert updates == []
