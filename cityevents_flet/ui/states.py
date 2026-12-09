"""Loading, empty, error and offline controls."""

from collections.abc import Awaitable, Callable

import flet as ft

from .theme import (
    BORDER,
    ON_PRIMARY_SOFT,
    PRIMARY_SOFT,
    SURFACE,
    TEXT,
    TEXT_MUTED,
)

Action = Callable[[ft.ControlEvent], Awaitable[None]]


def loading_cards(*, columns: int) -> ft.ResponsiveRow:
    """Show placeholder cards while an API request is in flight."""
    return ft.ResponsiveRow(
        spacing=16,
        run_spacing=16,
        controls=[
            ft.Container(
                col=12 // columns,
                padding=16,
                border=ft.border.all(1, BORDER),
                border_radius=18,
                bgcolor=SURFACE,
                content=ft.Column(
                    spacing=13,
                    controls=[
                        ft.Container(
                            height=175, bgcolor=PRIMARY_SOFT, border_radius=12
                        ),
                        ft.Container(
                            height=15, width=175, bgcolor=BORDER, border_radius=5
                        ),
                        ft.Container(
                            height=10, width=125, bgcolor=BORDER, border_radius=5
                        ),
                    ],
                ),
            )
            for _ in range(columns)
        ],
    )


def message_state(
    icon: str, title: str, text: str, button: str, on_click: Action
) -> ft.Container:
    """Show an empty or error state with its recovery action."""
    return ft.Container(
        padding=32,
        bgcolor=SURFACE,
        border=ft.border.all(1, BORDER),
        border_radius=18,
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            controls=[
                ft.Container(
                    width=58,
                    height=58,
                    border_radius=18,
                    bgcolor=PRIMARY_SOFT,
                    alignment=ft.alignment.center,
                    content=ft.Icon(icon, size=26, color=ON_PRIMARY_SOFT),
                ),
                ft.Text(title, color=TEXT, size=20, weight=ft.FontWeight.W_700),
                ft.Text(text, color=TEXT_MUTED, text_align=ft.TextAlign.CENTER),
                ft.OutlinedButton(button, on_click=on_click),
            ],
        ),
    )


def offline_banner(text: str, retry: Action) -> ft.Container:
    """Show the current connection status and allow a fresh request."""
    return ft.Container(
        bgcolor=ft.Colors.TERTIARY_CONTAINER,
        border_radius=14,
        padding=ft.padding.symmetric(horizontal=14, vertical=4),
        content=ft.Row(
            controls=[
                ft.Icon(ft.Icons.WIFI_OFF, color=ft.Colors.ON_TERTIARY_CONTAINER),
                ft.Text(text, color=ft.Colors.ON_TERTIARY_CONTAINER, expand=True),
                ft.TextButton(
                    "Повторить",
                    on_click=retry,
                    style=ft.ButtonStyle(color=ft.Colors.ON_TERTIARY_CONTAINER),
                ),
            ],
        ),
    )
