"""Entry point for the desktop client with an independently running API."""

import asyncio
from functools import partial
from pathlib import Path

import flet as ft

from .services.api_client import ApiClient
from .ui.home_view import HomeView
from .ui.launch_screen import LaunchScreen
from .ui.theme import configure_theme

ASSETS = Path(__file__).resolve().parents[1] / "cityevents_backend" / "app" / "assets"


async def main(page: ft.Page, *, base_url: str | None = None) -> None:
    """Configure the CityEvents window and request the initial catalog."""
    page.title = "CityEvents Demo"
    page.padding = 0
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.locale_configuration = ft.LocaleConfiguration(
        supported_locales=[ft.Locale("ru", "RU")],
        current_locale=ft.Locale("ru", "RU"),
    )
    page.window.width = 1240
    page.window.height = 850
    page.window.min_width = 360
    page.window.min_height = 560
    home = HomeView(page, ApiClient(base_url))
    configure_theme(page, home.theme_choice)
    catalog = home.build()
    catalog.disabled = True
    launch = LaunchScreen(page)
    screen = ft.Stack([catalog, launch.layer], expand=True, fit=ft.StackFit.EXPAND)
    previous_shortcuts = page.on_keyboard_event
    page.on_keyboard_event = launch.on_key
    page.add(screen)
    async with asyncio.TaskGroup() as tasks:
        tasks.create_task(home.search())
        try:
            await launch.play(catalog)
        finally:
            catalog.disabled = False
            page.on_keyboard_event = previous_shortcuts
            screen.controls.remove(launch.layer)
            page.update()


def run(*, base_url: str | None = None) -> None:
    """Run the native Flet desktop client."""
    ft.app(
        target=partial(main, base_url=base_url),
        view=ft.AppView.FLET_APP,
        assets_dir=str(ASSETS),
    )


if __name__ == "__main__":
    run()
