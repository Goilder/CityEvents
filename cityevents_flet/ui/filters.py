"""Live catalog filters in a compact panel inspired by the provided design."""

from datetime import date
from typing import Any

import flet as ft

from .categories import category_icon
from .event_card import UiAction, rubles
from .theme import (
    BORDER,
    CANVAS,
    PRIMARY,
    PRIMARY_SOFT,
    TEXT,
    TEXT_MUTED,
    heading,
    solid_button,
)

ANY = "any"
MAX_BUDGET = 5_000
FieldValues = dict[str, str | int]
SORT_LABELS = {
    "rating": "По рейтингу",
    "date": "Ближайшие даты",
    "price": "Сначала дешевле",
}
INPUT_STYLE = {
    "border_radius": 8,
    "border_color": BORDER,
    "focused_border_color": PRIMARY,
    "filled": True,
    "fill_color": CANVAS,
    "dense": True,
    "text_size": 13,
}


def _label(text: str, control: ft.Control) -> ft.Column:
    return ft.Column(
        [heading(text, 13), control],
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        spacing=5,
    )


class FilterPanel:
    """Keep live form controls mounted while the results are refreshed."""

    def __init__(
        self, page: ft.Page, on_search: UiAction, on_reset: UiAction, on_close: UiAction
    ) -> None:
        self.page = page
        self._on_search = on_search
        self.query = ft.TextField(
            height=42,
            hint_text="Название или описание",
            prefix_icon=ft.Icons.SEARCH_ROUNDED,
            on_change=on_search,
            on_submit=on_search,
            **INPUT_STYLE,
        )
        self.city = ft.Dropdown(
            value="1",
            options=[ft.dropdown.Option("1", "Москва")],
            on_change=on_search,
            **INPUT_STYLE,
        )
        self.category_id: int | None = None
        self._category_chips: dict[int | None, ft.Chip] = {}
        self.categories = ft.Row(wrap=True, spacing=6, run_spacing=6)
        self.set_categories([])
        self.rating = ft.Dropdown(
            value=ANY,
            options=[
                ft.dropdown.Option(ANY, "Любой"),
                *(
                    ft.dropdown.Option(value, "От " + value.replace(".", ","))
                    for value in ("4.5", "4.7", "4.8", "4.9")
                ),
            ],
            on_change=on_search,
            **INPUT_STYLE,
        )
        self.sort = ft.Dropdown(
            value="rating",
            options=[
                ft.dropdown.Option(key, label) for key, label in SORT_LABELS.items()
            ],
            on_change=on_search,
            **INPUT_STYLE,
        )
        self.budget_amount = ft.Text(
            f"до {rubles(MAX_BUDGET)}",
            size=12,
            color=PRIMARY,
            weight=ft.FontWeight.W_700,
        )
        self.budget = ft.Slider(
            min=0,
            max=MAX_BUDGET,
            value=MAX_BUDGET,
            divisions=100,
            label="{value} ₽",
            active_color=PRIMARY,
            thumb_color=PRIMARY,
            inactive_color=BORDER,
            on_change=self._budget_changed,
            height=32,
        )
        self.date_from, start = self._date_field("С", "С даты")
        self.date_to, end = self._date_field("По", "По дату")
        self._date_buttons = {
            "date_from": (self.date_from, start),
            "date_to": (self.date_to, end),
        }
        self.form_error = ft.Text("", color=ft.Colors.ERROR, size=12, visible=False)
        self.close_button = ft.IconButton(
            ft.Icons.CLOSE_ROUNDED,
            width=38,
            height=38,
            padding=4,
            tooltip="Закрыть фильтры",
            on_click=on_close,
            visible=False,
        )
        self.mobile_footer = ft.Container(
            padding=14,
            border=ft.border.only(top=ft.BorderSide(1, BORDER)),
            content=solid_button(
                "Показать события", ft.Icons.ARROW_FORWARD_ROUNDED, on_close
            ),
            visible=False,
        )
        self.body = ft.Column(
            [
                ft.Container(
                    padding=ft.padding.only(left=16, top=9, right=10, bottom=4),
                    content=ft.Row(
                        [
                            ft.Container(content=heading("Фильтры", 20), expand=True),
                            ft.TextButton(
                                "Сбросить",
                                on_click=on_reset,
                                style=ft.ButtonStyle(
                                    padding=6,
                                    text_style=ft.TextStyle(
                                        size=12, weight=ft.FontWeight.W_700
                                    ),
                                ),
                            ),
                            self.close_button,
                        ],
                        spacing=1,
                    ),
                ),
                ft.Container(
                    expand=True,
                    padding=ft.padding.only(left=16, right=16, top=3, bottom=16),
                    content=ft.Column(
                        [
                            _label("Поиск", self.query),
                            _label("Город", self.city),
                            _label("Категория", self.categories),
                            _label(
                                "Даты",
                                ft.Column(
                                    [
                                        ft.Row([start, end], spacing=7),
                                        self.form_error,
                                    ],
                                    spacing=4,
                                ),
                            ),
                            ft.Column(
                                [
                                    heading("Бюджет на человека", 13),
                                    self.budget,
                                    ft.Row(
                                        [
                                            ft.Text("0 ₽", size=12, color=TEXT_MUTED),
                                            self.budget_amount,
                                        ],
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    ),
                                ],
                                spacing=2,
                                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                            ),
                            _label("Рейтинг", self.rating),
                            _label("Сортировка", self.sort),
                        ],
                        spacing=11,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                ),
                self.mobile_footer,
            ],
            spacing=1,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )

    def set_categories(self, items: list[dict[str, Any]]) -> None:
        """Build the wrapping category choices from API labels and icons."""

        def category(key: int | None, name: str, icon: str | None = None) -> ft.Chip:
            async def select(event: ft.ControlEvent) -> None:
                self._select_category(key)
                self.page.update()
                await self._on_search(event)

            return ft.Chip(
                label=ft.Text(name, size=12, color=TEXT, weight=ft.FontWeight.W_600),
                leading=(
                    ft.Icon(category_icon(icon), size=16, color=PRIMARY)
                    if icon
                    else None
                ),
                leading_size_constraints=ft.BoxConstraints(
                    min_width=16, max_width=16, min_height=16, max_height=16
                ),
                bgcolor=CANVAS,
                selected_color=PRIMARY_SOFT,
                show_checkmark=False,
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=4,
                label_padding=3,
                visual_density=ft.VisualDensity.COMPACT,
                on_select=select,
            )

        self._category_chips = {None: category(None, "Все")}
        self._category_chips.update(
            {
                item["id"]: category(item["id"], item["name"], item.get("icon"))
                for item in items
            }
        )
        self.categories.controls = list(self._category_chips.values())
        self._select_category(self.category_id)

    def _select_category(self, choice: int | None) -> None:
        self.category_id = choice
        for key, chip in self._category_chips.items():
            chip.selected = key == choice
            chip.border_side = ft.BorderSide(
                1, PRIMARY_SOFT if chip.selected else BORDER
            )

    def set_layout(self, width: float, narrow: bool) -> None:
        """Align input widths and expose a close action in the mobile drawer."""
        for field in (self.city, self.rating, self.sort):
            field.width = width
        self.close_button.visible = self.mobile_footer.visible = narrow

    def _date_field(
        self, prefix: str, label: str
    ) -> tuple[ft.DatePicker, ft.OutlinedButton]:
        placeholder = f"{prefix} дд.мм.гггг"
        button = ft.OutlinedButton(
            placeholder,
            data=placeholder,
            tooltip=label,
            expand=True,
            height=39,
            style=ft.ButtonStyle(
                padding=5,
                shape=ft.RoundedRectangleBorder(radius=8),
                side=ft.BorderSide(1, BORDER),
                bgcolor=CANVAS,
                color=TEXT_MUTED,
                text_style=ft.TextStyle(size=12),
            ),
        )

        async def change(event: ft.ControlEvent) -> None:
            if picker.value:
                button.text = f"{prefix} {picker.value:%d.%m.%Y}"
            await self._on_search(event)

        picker = ft.DatePicker(
            help_text=label,
            cancel_text="Отмена",
            confirm_text="Выбрать",
            on_change=change,
        )
        button.on_click = lambda _: self.page.open(picker)
        return picker, button

    async def _budget_changed(self, event: ft.ControlEvent) -> None:
        self._update_budget()
        self.page.update()
        await self._on_search(event)

    def _update_budget(self) -> None:
        limit = int(self.budget.value)
        self.budget_amount.value = f"до {rubles(limit)}" if limit else "Бесплатно"

    def clear_filter(self, key: str) -> None:
        """Restore one filter to its initial value."""
        if key == "category_id":
            self._select_category(None)
        elif key == "max_check":
            self.budget.value = MAX_BUDGET
            self._update_budget()
        elif key in self._date_buttons:
            picker, button = self._date_buttons[key]
            picker.value = None
            button.text = button.data
        else:
            control, default = {
                "q": (self.query, ""),
                "min_rating": (self.rating, ANY),
                "sort": (self.sort, "rating"),
            }[key]
            control.value = default

    def clear(self) -> None:
        """Restore all fields and category choices."""
        self.city.value = "1"
        for field in (
            "q",
            "category_id",
            "max_check",
            "min_rating",
            "sort",
            *self._date_buttons,
        ):
            self.clear_filter(field)
        self.form_error.visible = False

    def values(self) -> FieldValues | None:
        """Validate inputs and return the API query for the selected filters."""
        self.form_error.visible = False
        params: FieldValues = {
            "city_id": int(self.city.value or "1"),
            "max_check": int(self.budget.value),
        }
        if term := (self.query.value or "").strip():
            params["q"] = term
        if self.category_id is not None:
            params["category_id"] = self.category_id
        if self.rating.value not in (ANY, None):
            params["min_rating"] = self.rating.value
        if self.sort.value and self.sort.value != "rating":
            params["sort"] = self.sort.value

        dates = {
            name: date(picker.value.year, picker.value.month, picker.value.day)
            for name, (picker, _) in self._date_buttons.items()
            if picker.value
        }
        if (
            dates.keys() == {"date_from", "date_to"}
            and dates["date_from"] > dates["date_to"]
        ):
            self.form_error.value = "Дата окончания должна быть не раньше начала."
            self.form_error.visible = True
            return None
        params.update({name: value.isoformat() for name, value in dates.items()})
        return params
