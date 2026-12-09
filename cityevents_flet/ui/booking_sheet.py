"""Local booking form and confirmation."""

import datetime as dt
from typing import Any

import flet as ft
import httpx

from ..services.api_client import ApiClient
from .theme import FIELD_STYLE, SURFACE, TEXT_MUTED, heading, solid_button


def show_booking(page: ft.Page, event: dict[str, Any], api: ApiClient) -> None:
    """Open the demo booking form for an event."""
    first = dt.date.fromisoformat(event["date_start"])
    last = dt.date.fromisoformat(event["date_end"])
    suggested_date = min(max(dt.date.today(), first), last)
    date_field = ft.TextField(
        label="Дата",
        value=suggested_date.isoformat(),
        hint_text="ГГГГ-ММ-ДД",
        **FIELD_STYLE,
    )
    time_field = ft.TextField(
        label="Время", value="18:00", hint_text="ЧЧ:ММ", **FIELD_STYLE
    )
    guests_field = ft.TextField(
        label="Гостей",
        value="2",
        keyboard_type=ft.KeyboardType.NUMBER,
        **FIELD_STYLE,
    )
    error = ft.Text(color=ft.Colors.ERROR, visible=False)
    submit = solid_button("Подтвердить", ft.Icons.CHECK, accent=True)
    sheet = ft.BottomSheet(
        bgcolor=SURFACE,
        shape=ft.RoundedRectangleBorder(radius=22),
        show_drag_handle=True,
        is_scroll_controlled=True,
        content=ft.Container(
            padding=20,
            content=ft.Column(
                tight=True,
                spacing=12,
                controls=[
                    heading("Демо-бронирование", 22),
                    ft.Text(event["title"], color=TEXT_MUTED),
                    date_field,
                    time_field,
                    guests_field,
                    error,
                    submit,
                ],
            ),
        ),
    )

    async def confirm(_: ft.ControlEvent) -> None:
        if submit.disabled:
            return
        try:
            booking_date = dt.date.fromisoformat(date_field.value.strip())
            booking_time = dt.time.fromisoformat(time_field.value.strip())
            guests = int(guests_field.value.strip())
        except ValueError:
            error.value = "Укажите дату, время и число гостей."
        else:
            if not first <= booking_date <= last:
                error.value = "Выберите дату в пределах события."
            elif guests < 1:
                error.value = "Укажите хотя бы одного гостя."
            else:
                error.visible = False
                submit.disabled = True
                page.update()
                try:
                    await api.book(
                        {
                            "event_id": event["id"],
                            "date": booking_date.isoformat(),
                            "time": booking_time.isoformat(),
                            "guests": guests,
                        }
                    )
                except (httpx.HTTPError, ValueError):
                    error.value = "Связь с каталогом прервалась. Проверьте запуск API."
                else:
                    page.close(sheet)
                    dialog = ft.AlertDialog(
                        bgcolor=SURFACE,
                        title=ft.Text("Демо: бронь сохранена"),
                        content=ft.Text("Демо: оплата не подключена"),
                    )
                    dialog.actions = [
                        ft.TextButton("Готово", on_click=lambda _: page.close(dialog))
                    ]
                    page.open(dialog)
                    return
                finally:
                    submit.disabled = False
        error.visible = True
        page.update()

    submit.on_click = confirm
    page.open(sheet)
