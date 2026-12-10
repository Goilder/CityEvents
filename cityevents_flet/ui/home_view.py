"""Responsive catalog, sidebar navigation and favorite state."""

import asyncio
from datetime import date

import flet as ft
import httpx

from ..services.api_client import ApiClient
from ..services.favorites import Favorites
from ..services.preferences import ThemeChoice, load_theme, save_theme
from .brand import NAME, brand_mark
from .details_sheet import show_details
from .event_card import Event, event_card, rubles
from .filters import MAX_BUDGET, SORT_LABELS, FieldValues, FilterPanel
from .profile import show_profile
from .states import loading_cards, message_state, offline_banner
from .theme import (
    BORDER,
    ON_PRIMARY_SOFT,
    PRIMARY,
    PRIMARY_SOFT,
    SURFACE,
    TEXT,
    TEXT_MUTED,
)

THEME_MENU = {
    "system": ("Как в системе", ft.Icons.BRIGHTNESS_AUTO_OUTLINED),
    "light": ("Светлая", ft.Icons.LIGHT_MODE_OUTLINED),
    "dark": ("Тёмная", ft.Icons.DARK_MODE_OUTLINED),
}


class HomeView:
    """Coordinate the catalog, sidebar and saved events on desktop and mobile."""

    def __init__(self, page: ft.Page, api: ApiClient) -> None:
        self.page = page
        self.api = api
        self.favorites = Favorites()
        self.theme_choice = load_theme()
        self.categories: dict[int, dict[str, str]] = {}
        self.cities = {1: "Москва"}
        self.applied: FieldValues = {"city_id": 1, "max_check": MAX_BUDGET}
        self.busy = False
        self._input_version = 0
        self._request_version = 0
        self.has_options = False
        self.show_saved = False
        self.narrow = (page.width or 1240) < 840
        self.side_visible = not self.narrow
        self.view_width = 900
        self.state = "loading"
        self.banner: str | None = None
        self.items: list[Event] = []
        self.total = 0

        self.filters = FilterPanel(page, self.search, self.reset, self.toggle_sidebar)
        self.header = ft.Container(
            bgcolor=SURFACE,
            border=ft.border.only(bottom=ft.BorderSide(1, BORDER)),
        )
        self.summary = ft.Container(
            top=0,
            padding=ft.padding.only(top=17, bottom=11),
            border=ft.border.only(bottom=ft.BorderSide(1, BORDER)),
        )
        self.status = ft.Container(visible=False)
        self.results = ft.Container(alignment=ft.alignment.top_center)
        self.catalog = ft.Container(
            left=0,
            right=0,
            top=0,
            bottom=0,
            content=ft.Column(
                [self.status, self.results],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=19,
                scroll=ft.ScrollMode.AUTO,
            ),
        )
        self.shade = ft.Container(
            left=0,
            right=0,
            top=0,
            bottom=0,
            bgcolor=ft.Colors.with_opacity(0.52, ft.Colors.SCRIM),
            on_click=self.toggle_sidebar,
            visible=False,
        )
        self.sidebar = ft.Container(
            left=0,
            top=0,
            bottom=0,
            width=246,
            bgcolor=SURFACE,
            border=ft.border.all(1, BORDER),
            border_radius=16,
            content=self.filters.body,
        )

    def build(self) -> ft.Column:
        """Create a fixed top bar above the scrolling catalog and filters."""
        self._layout()
        self._render()
        self.page.on_resized = self.resize
        return ft.Column(
            [
                self.header,
                ft.Stack(
                    [self.summary, self.catalog, self.shade, self.sidebar], expand=True
                ),
            ],
            spacing=0,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )

    def _layout(self) -> None:
        width = self.page.width or 1240
        narrow = width < 840
        if narrow != self.narrow:
            self.narrow = narrow
            self.side_visible = not narrow
        padding = max(0, (width - 1360) / 2) + (15 if narrow else 28)
        self.sidebar.width = min(355, width * 0.92) if narrow else 246
        self.sidebar.left = 0 if narrow else padding
        self.sidebar.bottom = 0 if narrow else 14
        self.sidebar.border_radius = (
            ft.border_radius.only(top_right=16, bottom_right=16) if narrow else 16
        )
        self.filters.set_layout(self.sidebar.width - 34, narrow)
        self.sidebar.visible = self.side_visible
        self.shade.visible = self.side_visible and narrow
        left_panel = self.sidebar.width + 19 if self.side_visible and not narrow else 0
        self.view_width = width - left_panel - padding * 2
        self.catalog.padding = ft.padding.only(
            left=left_panel + padding,
            right=padding,
            bottom=18,
        )
        self.header.padding = ft.padding.symmetric(horizontal=padding, vertical=8)
        self.summary.left = self.summary.right = padding
        self.status.width = self.results.width = self.view_width

    async def resize(self, _: ft.ControlEvent) -> None:
        """Reflow the catalog and switch to an overlay sidebar in narrow windows."""
        self._layout()
        self._render()
        self.page.update()

    async def toggle_sidebar(self, _: ft.ControlEvent) -> None:
        """Show or hide the left filter panel."""
        self.side_visible = not self.side_visible
        self._layout()
        self._render()
        self.page.update()

    def _theme_menu(self) -> ft.PopupMenuButton:
        def item(choice: ThemeChoice, label: str, icon: ft.Icons) -> ft.PopupMenuItem:
            async def select(_: ft.ControlEvent) -> None:
                await self.set_theme(choice)

            return ft.PopupMenuItem(
                text=label,
                icon=icon,
                checked=choice == self.theme_choice,
                on_click=select,
            )

        current, icon = THEME_MENU[self.theme_choice]
        return ft.PopupMenuButton(
            icon=icon,
            icon_color=PRIMARY,
            icon_size=20,
            width=38 if self.narrow else 43,
            padding=4,
            bgcolor=SURFACE,
            shape=ft.RoundedRectangleBorder(radius=15),
            tooltip=f"Тема · {current}",
            items=[
                item(choice, *THEME_MENU[choice])
                for choice in ("system", "light", "dark")
            ],
        )

    async def set_theme(self, choice: ThemeChoice) -> None:
        """Switch appearance in place and save the user’s selection."""
        self.theme_choice = choice
        self.page.theme_mode = ft.ThemeMode(choice)
        try:
            save_theme(choice)
        except OSError:
            self.page.open(
                ft.SnackBar(ft.Text("Тема изменена. Сохранить выбор не удалось."))
            )
        self.header.content = self._top_bar()
        self.page.update()

    def _top_bar(self) -> ft.Row:
        brand = ft.Container(
            on_click=self.open_catalog,
            ink=True,
            border_radius=12,
            tooltip="Открыть афишу",
            content=ft.Row(
                [
                    brand_mark(39),
                    ft.Text(NAME, size=21, color=TEXT, weight=ft.FontWeight.W_800),
                ],
                spacing=8,
                tight=True,
            ),
        )
        saved = self.favorites.list()
        heart = (
            ft.Icons.FAVORITE_ROUNDED
            if self.show_saved
            else ft.Icons.FAVORITE_BORDER_ROUNDED
        )
        if self.narrow:
            action = ft.IconButton(
                heart,
                tooltip="Избранное",
                on_click=self.open_favorites,
                width=38,
                padding=4,
            )
            profile = ft.IconButton(
                ft.Icons.PERSON_OUTLINE,
                tooltip="Профиль",
                on_click=self.open_profile,
                width=38,
                padding=4,
            )
        else:
            action = ft.TextButton(
                f"Избранное · {len(saved)}" if saved else "Избранное",
                icon=heart,
                on_click=self.open_favorites,
            )
            profile = ft.OutlinedButton(
                "Профиль",
                icon=ft.Icons.PERSON_OUTLINE,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
                on_click=self.open_profile,
            )
        tools = ft.Row(
            [
                ft.IconButton(
                    ft.Icons.TUNE_ROUNDED,
                    tooltip=(
                        "Скрыть фильтры" if self.side_visible else "Открыть фильтры"
                    ),
                    bgcolor=PRIMARY_SOFT if self.side_visible else None,
                    icon_color=ON_PRIMARY_SOFT if self.side_visible else PRIMARY,
                    width=38 if self.narrow else 43,
                    padding=4 if self.narrow else 8,
                    on_click=self.toggle_sidebar,
                ),
                ft.Container(
                    width=1, height=24, bgcolor=BORDER, visible=not self.narrow
                ),
                self._theme_menu(),
                action,
                profile,
            ],
            tight=True,
            spacing=2 if self.narrow else 8,
        )
        return ft.Row(
            [brand, tools],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            spacing=6,
        )

    def _decorate(self, event: Event) -> Event:
        category = self.categories.get(event["category_id"], {})
        return {
            **event,
            "category_name": category.get(
                "name", event.get("category_name", "Событие")
            ),
            "category_icon": category.get("icon", event.get("category_icon")),
            "city_name": self.cities.get(event["city_id"], event.get("city_name", "")),
        }

    def _toggle_favorite(self, event: Event) -> bool:
        try:
            saved = self.favorites.toggle(event)
        except OSError:
            self.page.open(
                ft.SnackBar(ft.Text("Не удалось сохранить избранное на устройстве."))
            )
            return self.favorites.contains(event["id"])
        self._render()
        self.page.update()
        return saved

    def _card(self, item: Event, *, compact: bool) -> ft.Container:
        event = self._decorate(item)

        async def open_card(_: ft.ControlEvent) -> None:
            await show_details(
                self.page,
                event,
                self.api,
                self.favorites.contains,
                self._toggle_favorite,
            )

        async def save(_: ft.ControlEvent) -> None:
            self._toggle_favorite(event)

        return event_card(
            event,
            self.favorites.contains(event["id"]),
            open_card,
            save,
            compact=compact,
        )

    def _catalog_summary(
        self, city: str, total: int, labels: list[tuple[str, str]]
    ) -> ft.Column:
        title = ft.Text(
            "Избранное" if self.show_saved else "Афиша",
            style=ft.TextStyle(
                color=TEXT,
                size=49 if self.narrow else 68,
                weight=ft.FontWeight.W_800,
                letter_spacing=-2.8 if self.narrow else -4,
                height=1.05,
            ),
        )
        word = "событий"
        if not 11 <= total % 100 <= 14:
            word = {1: "событие", 2: "события", 3: "события", 4: "события"}.get(
                total % 10, word
            )
        count = f"{total} {word}"
        if not self.show_saved and self.busy:
            count = "Обновление…"
        elif not self.show_saved and self.state == "error":
            count = "Ошибка загрузки"
        context = ft.Row(
            [
                ft.Icon(
                    (
                        ft.Icons.FAVORITE_BORDER_ROUNDED
                        if self.show_saved
                        else ft.Icons.LOCATION_ON_OUTLINED
                    ),
                    color=PRIMARY,
                    size=17,
                ),
                ft.Text(
                    "Сохранённые" if self.show_saved else city,
                    color=PRIMARY,
                    size=14,
                    weight=ft.FontWeight.W_700,
                ),
                ft.Container(width=4, height=4, border_radius=2, bgcolor=TEXT_MUTED),
                ft.Text(count, color=TEXT_MUTED, size=13),
            ],
            spacing=7,
            tight=True,
        )
        if self.narrow:
            intro = ft.Column([title, context], spacing=4)
        else:
            intro = ft.Row(
                [
                    title,
                    ft.Container(content=context, padding=ft.padding.only(bottom=5)),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.END,
            )
        content = [intro]
        if labels:
            content.append(
                ft.Row(
                    [self._filter_chip(key, label) for key, label in labels],
                    scroll=ft.ScrollMode.AUTO,
                    spacing=6,
                )
            )
        return ft.Column(
            content, spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH
        )

    def _filter_chip(self, key: str, label: str) -> ft.TextButton:
        async def remove(_: ft.ControlEvent) -> None:
            self.filters.clear_filter(key)
            await self.search()

        return ft.TextButton(
            content=ft.Row(
                [ft.Text(label, size=12), ft.Icon(ft.Icons.CLOSE_ROUNDED, size=15)],
                tight=True,
                spacing=5,
            ),
            height=33,
            style=ft.ButtonStyle(
                color=ON_PRIMARY_SOFT,
                bgcolor=PRIMARY_SOFT,
                padding=8,
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
            tooltip=f"Убрать фильтр «{label}»",
            on_click=remove,
        )

    def _filter_labels(self) -> list[tuple[str, str]]:
        labels = []
        if term := self.applied.get("q"):
            query = str(term)
            labels.append(("q", f"«{query[:40]}{'…' if len(query) > 40 else ''}»"))
        if category := self.applied.get("category_id"):
            name = self.categories.get(int(category), {}).get(
                "name", "Категория выбрана"
            )
            labels.append(("category_id", name))
        for key, prefix in (("date_from", "С"), ("date_to", "По")):
            if value := self.applied.get(key):
                labels.append(
                    (key, f"{prefix} {date.fromisoformat(str(value)):%d.%m.%Y}")
                )
        limit = int(self.applied.get("max_check", MAX_BUDGET))
        if limit != MAX_BUDGET:
            labels.append(
                ("max_check", f"До {rubles(limit)}" if limit else "Бесплатно")
            )
        if rating := self.applied.get("min_rating"):
            labels.append(("min_rating", f"От {str(rating).replace('.', ',')} ★"))
        if sort := self.applied.get("sort"):
            labels.append(("sort", SORT_LABELS[str(sort)]))
        return labels

    def _render(self) -> None:
        self.header.content = self._top_bar()
        city = self.cities.get(int(self.applied["city_id"]), "Город")
        items = self.favorites.list() if self.show_saved else self.items
        total = len(items) if self.show_saved else self.total
        labels = [] if self.show_saved else self._filter_labels()
        self.summary.content = self._catalog_summary(city, total, labels)
        self.summary.height = (113 if self.narrow else 107) + (41 if labels else 0)
        self.catalog.top = self.summary.height + (14 if self.narrow else 19)
        self.sidebar.top = 0 if self.narrow else self.catalog.top
        self.status.visible = bool(self.banner and not self.show_saved)
        if self.status.visible:
            self.status.content = offline_banner(self.banner, self.retry)
        columns = 3 if self.view_width >= 1190 else 2 if self.view_width >= 760 else 1
        if self.state == "loading" and not self.show_saved:
            self.results.content = loading_cards(columns=columns)
        elif self.state == "error" and not self.show_saved:
            self.results.content = self._state_panel(
                message_state(
                    ft.Icons.ERROR_OUTLINE,
                    "Не удалось загрузить события",
                    "Проверьте, запущен ли локальный сервер.",
                    "Повторить",
                    self.retry,
                ),
            )
        elif not items:
            empty = (
                message_state(
                    ft.Icons.FAVORITE_BORDER,
                    "В избранном пока пусто",
                    "Нажмите на сердце рядом с событием, чтобы сохранить его здесь.",
                    "Вернуться к афише",
                    self.open_catalog,
                )
                if self.show_saved
                else message_state(
                    ft.Icons.SEARCH_OFF,
                    "События не найдены",
                    "Измените запрос, даты или другие фильтры.",
                    "Сбросить фильтры",
                    self.reset,
                )
            )
            self.results.content = self._state_panel(empty)
        else:
            if len(items) == 1:
                columns = 1
            grid_width = min(550, self.view_width) if columns == 1 else self.view_width
            compact = (grid_width - (columns - 1) * 18) / columns < 420
            cards = [self._card(item, compact=compact) for item in items]
            for card in cards:
                card.col = 12 // columns
            self.results.content = ft.ResponsiveRow(
                cards, width=grid_width, spacing=18, run_spacing=18
            )

    def _state_panel(self, control: ft.Control) -> ft.Container:
        return ft.Container(width=self.view_width * 0.88, content=control)

    async def open_catalog(self, _: ft.ControlEvent) -> None:
        """Return to the last catalog search."""
        self.show_saved = False
        self._render()
        self.page.update()

    async def open_favorites(self, _: ft.ControlEvent) -> None:
        """Show saved events across all cities, including offline."""
        self.show_saved = True
        self._render()
        self.page.update()

    async def open_profile(self, _: ft.ControlEvent) -> None:
        """Show the current local guest profile."""
        await show_profile(
            self.page,
            self.api,
            self.cities.get(int(self.applied["city_id"]), "Москва"),
            len(self.favorites.list()),
            self.open_favorites,
        )

    async def _load_options(self) -> None:
        try:
            (cities, _), (categories, _) = await asyncio.gather(
                self.api.get("/cities"), self.api.get("/categories")
            )
        except (httpx.HTTPError, ValueError):
            return
        self.cities = {city["id"]: city["name"] for city in cities}
        self.categories = {
            category["id"]: {"name": category["name"], "icon": category["icon"]}
            for category in categories
        }
        self.filters.city.options = [
            ft.dropdown.Option(str(city_id), name)
            for city_id, name in self.cities.items()
        ]
        self.filters.set_categories(categories)
        self.has_options = True

    async def search(self, event: ft.ControlEvent | None = None) -> None:
        """Apply filters live, coalescing rapid typing and slider movement."""
        self._input_version += 1
        version = self._input_version
        if (
            event is not None
            and event.control in (self.filters.query, self.filters.budget)
            and event.name == "change"
        ):
            await asyncio.sleep(0.20)
            if version != self._input_version:
                return
        params = self.filters.values()
        if params is None:
            self.page.update()
            return
        was_saved = self.show_saved
        self.show_saved = False
        if params == self.applied and (self.busy or self.state == "ready"):
            if was_saved:
                self._render()
                self.page.update()
            return
        await self._refresh(params)

    async def retry(self, _: ft.ControlEvent) -> None:
        """Retry the last submitted query."""
        await self._refresh(self.applied)

    async def reset(self, _: ft.ControlEvent) -> None:
        """Reset the full filter panel and load the default catalog."""
        self.filters.clear()
        await self.search()

    async def _refresh(self, params: FieldValues) -> None:
        self._request_version += 1
        version = self._request_version
        self.applied = params
        self.busy = True
        if self.state != "ready":
            self.state = "loading"
        self._render()
        self.page.update()
        try:
            events = self.api.get("/events", **params)
            if self.has_options:
                payload, offline = await events
            else:
                (payload, offline), _ = await asyncio.gather(
                    events, self._load_options()
                )
        except (httpx.HTTPError, ValueError) as error:
            if version == self._request_version:
                self.state = "error"
                self.banner = (
                    "Локальный API недоступен"
                    if isinstance(error, httpx.TransportError)
                    else None
                )
        else:
            if version == self._request_version:
                self.items = payload["items"]
                self.total = payload["total"]
                self.state = "ready"
                self.banner = (
                    "API недоступен. Показаны сохранённые результаты."
                    if offline
                    else None
                )
        finally:
            if version == self._request_version:
                self.busy = False
                self._render()
                self.page.update()
