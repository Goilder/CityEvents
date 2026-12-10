"""Photographic event cards and shared event formatting."""

from collections.abc import Awaitable, Callable
from datetime import date
from typing import Any

import flet as ft

from .categories import category_icon
from .theme import (
    ACCENT,
    BORDER,
    INSET,
    ON_PRIMARY_SOFT,
    PRIMARY,
    PRIMARY_SOFT,
    RATING,
    SURFACE,
    TEXT,
    TEXT_MUTED,
)

Event = dict[str, Any]
UiAction = Callable[[ft.ControlEvent], Awaitable[None]]
MONTHS = (
    "янв.",
    "фев.",
    "мар.",
    "апр.",
    "мая",
    "июня",
    "июля",
    "авг.",
    "сент.",
    "окт.",
    "нояб.",
    "дек.",
)


def date_label(event: Event) -> str:
    """Format the inclusive date range using Russian month names."""
    first = date.fromisoformat(event["date_start"])
    last = date.fromisoformat(event["date_end"])
    start = f"{first.day} {MONTHS[first.month - 1]}"
    if first == last:
        return start
    return f"{start} – {last.day} {MONTHS[last.month - 1]}"


def review_label(count: int) -> str:
    """Format the review count with the correct Russian noun form."""
    if 11 <= count % 100 <= 14:
        word = "отзывов"
    else:
        word = {1: "отзыв", 2: "отзыва", 3: "отзыва", 4: "отзыва"}.get(
            count % 10, "отзывов"
        )
    return f"{count} {word}"


def rubles(amount: int) -> str:
    """Format a catalog amount in rubles."""
    return f"{amount:,}".replace(",", "\u00a0") + "\u00a0₽"


def check_label(event: Event) -> str:
    """Format the demo average check, with a fallback for older records."""
    price = event.get("average_check")
    if price is None:
        start = event["price_from"]
        return f"от {rubles(start)}" if start else "Бесплатно"
    return rubles(price) if price else "Бесплатно"


def fact_line(
    icon: str, value: str, *, size: int = 12, color: str = TEXT_MUTED
) -> ft.Row:
    """Pair a short fact with a consistent icon."""
    return ft.Row(
        [
            ft.Icon(icon, color=color, size=size + 4),
            ft.Text(value, color=TEXT, size=size, expand=True),
        ],
        spacing=7,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )


def favorite_button(saved: bool, on_click: UiAction) -> ft.IconButton:
    """Render a heart with an accessible label for the current action."""
    return ft.IconButton(
        ft.Icons.FAVORITE_ROUNDED if saved else ft.Icons.FAVORITE_BORDER_ROUNDED,
        icon_color=ACCENT if saved else PRIMARY,
        icon_size=21,
        bgcolor=SURFACE,
        style=ft.ButtonStyle(shape=ft.CircleBorder(), elevation=1),
        tooltip="Убрать из избранного" if saved else "Добавить в избранное",
        selected=saved,
        selected_icon=ft.Icons.FAVORITE_ROUNDED,
        on_click=on_click,
    )


def photo(event: Event, *, cache_width: int) -> ft.Image:
    """Fit the shared local photo into the cover frame."""
    src = event["image_url"]
    return ft.Image(
        src=src.lstrip("/") if src.startswith("/") else src,
        fit=ft.ImageFit.COVER,
        cache_width=cache_width,
        gapless_playback=True,
        semantics_label=event.get("photo_caption") or event["title"],
        error_content=ft.Container(bgcolor=INSET),
    )


def picture_cover(
    event: Event,
    saved: bool,
    on_favorite: UiAction,
    *,
    compact: bool = False,
    cache_width: int = 720,
) -> ft.Stack:
    """Fade the photograph into the active card surface beneath the heading."""
    category = event.get("category_name", "Событие")
    return ft.Stack(
        height=208 if compact else 226,
        fit=ft.StackFit.EXPAND,
        controls=[
            photo(event, cache_width=cache_width),
            ft.Container(
                gradient=ft.LinearGradient(
                    begin=ft.alignment.top_center,
                    end=ft.alignment.bottom_center,
                    colors=[
                        ft.Colors.with_opacity(opacity, SURFACE)
                        for opacity in (0, 0.08, 0.94, 1)
                    ],
                    stops=[0.0, 0.30, 0.77, 1.0],
                ),
            ),
            ft.Container(
                top=13,
                left=14,
                padding=ft.padding.symmetric(vertical=6, horizontal=10),
                border_radius=8,
                bgcolor=ft.Colors.with_opacity(0.96, SURFACE),
                content=ft.Row(
                    [
                        ft.Icon(
                            category_icon(event.get("category_icon")),
                            color=PRIMARY,
                            size=15,
                        ),
                        ft.Text(
                            category, size=12, color=PRIMARY, weight=ft.FontWeight.W_600
                        ),
                    ],
                    spacing=5,
                    tight=True,
                ),
            ),
            ft.Container(top=9, right=10, content=favorite_button(saved, on_favorite)),
            ft.Container(
                bottom=5,
                left=16,
                right=16,
                content=ft.Column(
                    [
                        ft.Text(
                            event["title"],
                            size=20 if compact else 22,
                            color=TEXT,
                            weight=ft.FontWeight.W_700,
                            max_lines=2,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Row(
                            [
                                ft.Icon(
                                    ft.Icons.LOCATION_ON_OUTLINED,
                                    size=15,
                                    color=PRIMARY,
                                ),
                                ft.Text(
                                    event["address"],
                                    size=12,
                                    color=TEXT_MUTED,
                                    expand=True,
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                            ],
                            spacing=4,
                        ),
                    ],
                    spacing=3,
                ),
            ),
        ],
    )


def event_card(
    event: Event,
    saved: bool,
    on_open: UiAction,
    on_favorite: UiAction,
    *,
    compact: bool = False,
) -> ft.Container:
    """Build a balanced card with description on the left and facts on the right."""
    score = str(event["rating"]).replace(".", ",")
    review_count = review_label(event.get("review_count", 0))
    summary = ft.Row(
        [
            ft.Column(
                [
                    ft.Text(
                        event["description"],
                        size=13,
                        color=TEXT_MUTED,
                        max_lines=4,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                    ft.TextButton(
                        "Подробнее",
                        icon=ft.Icons.ARROW_OUTWARD_ROUNDED,
                        style=ft.ButtonStyle(
                            padding=ft.padding.symmetric(horizontal=8),
                            bgcolor=PRIMARY_SOFT,
                            color=ON_PRIMARY_SOFT,
                            shape=ft.RoundedRectangleBorder(radius=10),
                        ),
                        on_click=on_open,
                    ),
                ],
                expand=3,
                spacing=9,
                height=143,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                horizontal_alignment=ft.CrossAxisAlignment.START,
            ),
            ft.Container(
                expand=3 if compact else 2,
                border_radius=12,
                bgcolor=INSET,
                padding=10,
                content=ft.Column(
                    [
                        fact_line(
                            ft.Icons.STAR_ROUNDED,
                            f"{score} · {review_count}",
                            color=RATING,
                        ),
                        fact_line(
                            ft.Icons.PAYMENTS_OUTLINED, f"Чек · {check_label(event)}"
                        ),
                        fact_line(ft.Icons.CALENDAR_TODAY_OUTLINED, date_label(event)),
                        fact_line(ft.Icons.SCHEDULE_ROUNDED, event["working_hours"]),
                    ],
                    tight=True,
                    spacing=7,
                ),
            ),
        ],
        spacing=11,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )
    return ft.Container(
        bgcolor=SURFACE,
        border=ft.border.all(1, BORDER),
        border_radius=21,
        shadow=ft.BoxShadow(
            color=ft.Colors.with_opacity(0.1, ft.Colors.SHADOW),
            blur_radius=22,
            offset=ft.Offset(0, 6),
        ),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        on_click=on_open,
        content=ft.Column(
            [
                picture_cover(event, saved, on_favorite, compact=compact),
                ft.Container(
                    padding=ft.padding.only(left=16, right=16, top=13, bottom=12),
                    content=summary,
                ),
            ],
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )
