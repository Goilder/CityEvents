"""Event details with a photo, practical information and a pinned booking action."""

from collections.abc import Callable

import flet as ft
import httpx

from ..services.api_client import ApiClient
from .booking_sheet import show_booking
from .event_card import (
    Event,
    check_label,
    date_label,
    fact_line,
    picture_cover,
    review_label,
    rubles,
)
from .states import message_state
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
    heading,
    solid_button,
)


def _review(review: Event) -> ft.Container:
    """Render a review as a compact person card."""
    author = review["author"]
    score = f"{review['rating']:g}".replace(".", ",")
    return ft.Container(
        bgcolor=INSET,
        border_radius=14,
        padding=13,
        content=ft.Row(
            [
                ft.CircleAvatar(
                    content=ft.Text(author[:1], weight=ft.FontWeight.W_700),
                    color=ON_PRIMARY_SOFT,
                    bgcolor=PRIMARY_SOFT,
                    radius=18,
                ),
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text(
                                    author,
                                    color=TEXT,
                                    weight=ft.FontWeight.W_600,
                                    expand=True,
                                ),
                                ft.Icon(ft.Icons.STAR_ROUNDED, size=16, color=RATING),
                                ft.Text(score, size=13, color=TEXT),
                            ],
                            spacing=4,
                        ),
                        ft.Text(review["text"], color=TEXT_MUTED, size=13),
                    ],
                    expand=True,
                    spacing=4,
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
    )


def _about(event: Event, *, compact: bool) -> ft.ResponsiveRow:
    """Separate the extended description and visit information."""
    prose = [
        heading("О событии"),
        ft.Text(event["description"], size=15, color=TEXT),
    ]
    if note := event.get("visitor_note"):
        prose.append(
            ft.Container(
                padding=14,
                bgcolor=PRIMARY_SOFT,
                border_radius=14,
                content=ft.Column(
                    [
                        heading("Перед визитом", 14),
                        ft.Text(note, color=TEXT_MUTED, size=13),
                    ],
                    spacing=4,
                ),
            )
        )
    score = str(event["rating"]).replace(".", ",")
    cost = check_label(event)
    if event["price_from"] and event["price_from"] != event.get("average_check"):
        cost += f" · вход от {rubles(event['price_from'])}"
    return ft.ResponsiveRow(
        [
            ft.Container(
                col=12 if compact else 7,
                content=ft.Column(prose, spacing=10),
            ),
            ft.Container(
                col=12 if compact else 5,
                bgcolor=INSET,
                padding=14,
                border_radius=15,
                content=ft.Column(
                    [
                        heading("План визита", 16),
                        fact_line(ft.Icons.PLACE_OUTLINED, event["address"], size=13),
                        fact_line(
                            ft.Icons.CALENDAR_TODAY_OUTLINED, date_label(event), size=13
                        ),
                        fact_line(
                            ft.Icons.SCHEDULE_ROUNDED, event["working_hours"], size=13
                        ),
                        fact_line(
                            ft.Icons.PAYMENTS_OUTLINED, f"Средний чек · {cost}", size=13
                        ),
                        fact_line(
                            ft.Icons.STAR_ROUNDED,
                            f"{score} · {review_label(event['review_count'])}",
                            size=13,
                            color=RATING,
                        ),
                    ],
                    spacing=9,
                ),
            ),
        ],
        spacing=18,
        run_spacing=15,
    )


async def show_details(
    page: ft.Page,
    summary: Event,
    api: ApiClient,
    is_saved: Callable[[int], bool],
    toggle_favorite: Callable[[Event], bool],
) -> None:
    """Slide the event details up from the bottom and load its full record."""
    body = ft.Column(expand=True, spacing=0, scroll=ft.ScrollMode.AUTO)
    footer = ft.Container(visible=False)
    width = min(780, page.width or 900)
    compact = width < 550
    height = min(660, round((page.height or 760) * (0.90 if compact else 0.81)))
    sheet = ft.BottomSheet(
        content=ft.Container(width=width, height=height),
        bgcolor=SURFACE,
        show_drag_handle=False,
        enable_drag=True,
        is_scroll_controlled=True,
        use_safe_area=True,
        size_constraints=ft.BoxConstraints(max_width=width, max_height=height),
        shape=ft.RoundedRectangleBorder(
            radius=ft.border_radius.only(top_left=22, top_right=22)
        ),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )
    sheet.content.content = ft.Column(
        [
            ft.Container(
                border=ft.border.only(bottom=ft.BorderSide(1, BORDER)),
                height=51,
                padding=ft.padding.only(left=15, right=8),
                content=ft.Row(
                    [
                        ft.Text(
                            "Подробности события",
                            color=TEXT_MUTED,
                            expand=True,
                            size=13,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                            weight=ft.FontWeight.W_600,
                        ),
                        ft.Container(
                            width=33, height=4, border_radius=2, bgcolor=TEXT_MUTED
                        ),
                        ft.Container(
                            expand=True,
                            alignment=ft.alignment.center_right,
                            content=ft.IconButton(
                                ft.Icons.CLOSE_ROUNDED,
                                tooltip="Закрыть",
                                on_click=lambda _: page.close(sheet),
                            ),
                        ),
                    ],
                    spacing=7,
                ),
            ),
            body,
            footer,
        ],
        spacing=0,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    async def load(_: ft.ControlEvent | None = None) -> None:
        body.controls = [ft.Container(padding=18, content=ft.ProgressBar())]
        page.update()
        try:
            data, offline = await api.get(f"/events/{summary['id']}")
        except (httpx.HTTPError, ValueError):
            body.controls = [
                ft.Container(
                    padding=18,
                    content=message_state(
                        ft.Icons.ERROR_OUTLINE,
                        "Не удалось открыть карточку",
                        "Проверьте связь с локальным каталогом.",
                        "Повторить",
                        load,
                    ),
                )
            ]
        else:
            event = summary | data
            reviews = event["reviews"]

            async def save(click: ft.ControlEvent) -> None:
                saved = toggle_favorite(event)
                click.control.selected = saved
                click.control.icon_color = ACCENT if saved else PRIMARY
                click.control.tooltip = (
                    "Убрать из избранного" if saved else "Добавить в избранное"
                )
                page.update()

            async def open_booking(_: ft.ControlEvent) -> None:
                page.close(sheet)
                show_booking(page, event, api)

            content = [
                _about(event, compact=compact),
                ft.Divider(height=1, color=BORDER),
            ]
            content.extend(
                [heading("Отзывы"), *(_review(review) for review in reviews)]
            )
            if caption := event.get("photo_caption"):
                content.append(ft.Text(caption, color=TEXT_MUTED, size=11))
            if offline:
                content.insert(
                    0, ft.Text("Карточка из кэша", color=TEXT_MUTED, size=12)
                )
            body.controls = [
                picture_cover(
                    event, is_saved(event["id"]), save, compact=compact, cache_width=960
                ),
                ft.Container(
                    padding=14 if compact else 17,
                    content=ft.Column(content, spacing=15),
                ),
            ]
            footer.visible = True
            footer.border = ft.border.only(top=ft.BorderSide(1, BORDER))
            footer.padding = 12
            book = solid_button(
                "Забронировать",
                ft.Icons.EVENT_AVAILABLE_OUTLINED,
                open_booking,
                accent=True,
            )
            if compact:
                footer.content = book
            else:
                hint = "Демо-бронирование"
                if event["price_from"]:
                    hint += f" · от {rubles(event['price_from'])}"
                footer.content = ft.Row(
                    [ft.Text(hint, color=TEXT_MUTED, expand=True), book],
                    spacing=10,
                )
        page.update()

    page.open(sheet)
    await load()
