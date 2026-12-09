"""CityEvents wordmark and compass shared by the launch screen and catalog."""

import flet as ft

from .theme import ON_PRIMARY, PRIMARY

NAME = "CityEvents"


def brand_mark(size: float) -> ft.Container:
    """Draw the scalable compass tile in the active theme."""
    return ft.Container(
        width=size,
        height=size,
        border_radius=size * 12 / 39,
        bgcolor=PRIMARY,
        alignment=ft.alignment.center,
        content=ft.Icon(
            ft.Icons.EXPLORE_OUTLINED, color=ON_PRIMARY, size=size * 24 / 39
        ),
    )
