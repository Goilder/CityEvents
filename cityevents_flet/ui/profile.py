"""Informative local guest profile."""

import flet as ft
import httpx

from ..services.api_client import ApiClient
from .event_card import UiAction
from .theme import (
    INSET,
    ON_PRIMARY_SOFT,
    PRIMARY_SOFT,
    SURFACE,
    TEXT,
    TEXT_MUTED,
    heading,
)


async def show_profile(
    page: ft.Page, api: ApiClient, city: str, saved_count: int, open_favorites: UiAction
) -> None:
    """Present profile information for the person using this local device."""
    booking_count = ft.Text("…", size=22, color=TEXT, weight=ft.FontWeight.W_700)
    stats = ft.Row(
        [
            ft.Container(
                expand=True,
                border_radius=12,
                padding=12,
                bgcolor=INSET,
                content=ft.Column(
                    [
                        heading(str(saved_count), 22),
                        ft.Text("В избранном", color=TEXT_MUTED, size=12),
                    ],
                    spacing=3,
                ),
            ),
            ft.Container(
                expand=True,
                border_radius=12,
                padding=12,
                bgcolor=INSET,
                content=ft.Column(
                    [booking_count, ft.Text("Демо-брони", color=TEXT_MUTED, size=12)],
                    spacing=3,
                ),
            ),
        ],
        spacing=10,
    )
    dialog = ft.AlertDialog(
        bgcolor=SURFACE,
        title=heading("Профиль", 22),
        inset_padding=16,
        shape=ft.RoundedRectangleBorder(radius=20),
        content=ft.Container(
            width=370,
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.CircleAvatar(
                                content=ft.Text(
                                    "Г", size=23, weight=ft.FontWeight.W_700
                                ),
                                radius=25,
                                color=ON_PRIMARY_SOFT,
                                bgcolor=PRIMARY_SOFT,
                            ),
                            ft.Column(
                                [
                                    heading("Гость CityEvents", 18),
                                    ft.Text(city, color=TEXT_MUTED, size=14),
                                ],
                                spacing=3,
                                expand=True,
                            ),
                        ],
                        spacing=12,
                    ),
                    stats,
                    ft.Text(
                        "Избранное сохраняется на этом устройстве.",
                        color=TEXT_MUTED,
                        size=13,
                    ),
                ],
                tight=True,
                spacing=15,
            ),
        ),
    )

    async def favorites(event: ft.ControlEvent) -> None:
        page.close(dialog)
        await open_favorites(event)

    dialog.actions = [
        ft.TextButton("Закрыть", on_click=lambda _: page.close(dialog)),
        ft.FilledButton("Избранное", icon=ft.Icons.FAVORITE_BORDER, on_click=favorites),
    ]
    page.open(dialog)
    try:
        bookings, _ = await api.get("/bookings")
        booking_count.value = str(len(bookings))
    except (httpx.HTTPError, ValueError):
        booking_count.value = "—"
    page.update()
