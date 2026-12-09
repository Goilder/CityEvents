"""Verify theme switching and persistence without resetting the catalog."""

import asyncio
from pathlib import Path
from types import SimpleNamespace

import flet as ft
import pytest

from cityevents_flet.services.api_client import ApiClient
from cityevents_flet.services.preferences import load_theme
from cityevents_flet.ui.home_view import HomeView
from cityevents_flet.ui.theme import CANVAS, DARK_SCHEME, LIGHT_SCHEME, configure_theme


def test_switch_theme_preserves_filters_and_survives_restart(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Keep the live form and selected section when the appearance changes."""
    monkeypatch.setenv("CITYEVENTS_DATA_DIR", str(tmp_path))
    page = SimpleNamespace(width=1240, update=lambda: None)
    home = HomeView(page, ApiClient())
    configure_theme(page, home.theme_choice)
    assert page.theme_mode == ft.ThemeMode.SYSTEM
    assert page.theme.color_scheme is LIGHT_SCHEME
    assert page.dark_theme.color_scheme is DARK_SCHEME
    assert page.bgcolor == CANVAS

    home.filters.query.value = "джаз"
    home.show_saved = True
    asyncio.run(home.set_theme("dark"))
    assert page.theme_mode == ft.ThemeMode.DARK
    assert home.filters.query.value == "джаз"
    assert home.show_saved
    assert HomeView(page, ApiClient()).theme_choice == "dark"

    asyncio.run(home.set_theme("light"))
    assert page.theme_mode == ft.ThemeMode.LIGHT
    asyncio.run(home.set_theme("system"))
    assert load_theme() == "system"


def test_corrupt_or_unknown_theme_defaults_to_system(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An old or incomplete preference file does not prevent startup."""
    monkeypatch.setenv("CITYEVENTS_DATA_DIR", str(tmp_path))
    settings = tmp_path / "settings.json"
    settings.write_text('{"theme":"unknown"}', encoding="utf-8")
    assert load_theme() == "system"
    settings.write_text("{", encoding="utf-8")
    assert load_theme() == "system"
