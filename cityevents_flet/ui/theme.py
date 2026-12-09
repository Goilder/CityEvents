"""Material color roles and controls for both CityEvents appearances."""

from collections.abc import Awaitable, Callable

import flet as ft

from ..services.preferences import ThemeChoice

TEXT = ft.Colors.ON_SURFACE
TEXT_MUTED = ft.Colors.ON_SURFACE_VARIANT
CANVAS = ft.Colors.SECONDARY_CONTAINER
SURFACE = ft.Colors.SURFACE
BORDER = ft.Colors.OUTLINE_VARIANT
PRIMARY = ft.Colors.PRIMARY
ON_PRIMARY = ft.Colors.ON_PRIMARY
PRIMARY_SOFT = ft.Colors.PRIMARY_CONTAINER
ON_PRIMARY_SOFT = ft.Colors.ON_PRIMARY_CONTAINER
ACCENT = ft.Colors.TERTIARY
ON_ACCENT = ft.Colors.ON_TERTIARY
RATING = ft.Colors.SECONDARY
INSET = ft.Colors.with_opacity(0.38, PRIMARY_SOFT)
FIELD_BORDER = ft.Colors.OUTLINE

LIGHT_SCHEME = ft.ColorScheme(
    primary="#4B4178",
    on_primary="#FFFFFF",
    primary_container="#EEE8F9",
    on_primary_container="#393059",
    secondary="#8C551B",
    secondary_container="#F6F1EB",
    on_secondary_container="#292436",
    tertiary="#A34033",
    on_tertiary="#FFFFFF",
    tertiary_container="#FBE8D9",
    on_tertiary_container="#63381C",
    surface="#FFFCF8",
    on_surface="#292436",
    on_surface_variant="#60566A",
    outline="#8E819B",
    outline_variant="#E4DCE9",
    scrim="#20192D",
    shadow="#352647",
)

DARK_SCHEME = ft.ColorScheme(
    primary="#C6B9F0",
    on_primary="#30254D",
    primary_container="#3D3457",
    on_primary_container="#E8DEFF",
    secondary="#F2C187",
    secondary_container="#191724",
    on_secondary_container="#F4EBF7",
    tertiary="#FFAE99",
    on_tertiary="#52221A",
    tertiary_container="#51352D",
    on_tertiary_container="#FFDAC7",
    surface="#252234",
    on_surface="#F4EBF7",
    on_surface_variant="#CFC3D9",
    outline="#9A8AA7",
    outline_variant="#494159",
    scrim="#0D0A15",
    shadow="#0B0912",
)

FIELD_STYLE = {
    "border_radius": 13,
    "border_color": FIELD_BORDER,
    "focused_border_color": PRIMARY,
    "filled": True,
    "fill_color": INSET,
    "dense": True,
    "text_size": 14,
    "label_style": ft.TextStyle(color=TEXT, size=14, weight=ft.FontWeight.W_500),
}


def configure_theme(page: ft.Page, mode: ThemeChoice) -> None:
    """Let Material resolve every color role against the active appearance."""
    page.theme = ft.Theme(
        color_scheme_seed=LIGHT_SCHEME.primary, color_scheme=LIGHT_SCHEME
    )
    page.dark_theme = ft.Theme(
        color_scheme_seed=LIGHT_SCHEME.primary, color_scheme=DARK_SCHEME
    )
    page.theme_mode = ft.ThemeMode(mode)
    page.bgcolor = CANVAS


def heading(value: str, size: int = 19) -> ft.Text:
    """Render a section heading in the catalog type scale."""
    return ft.Text(value, size=size, color=TEXT, weight=ft.FontWeight.W_700)


def solid_button(
    text: str,
    icon: str | ft.Icons,
    on_click: Callable[[ft.ControlEvent], Awaitable[None]] | None = None,
    *,
    accent: bool = False,
) -> ft.FilledButton:
    """Create the primary search or booking action."""
    return ft.FilledButton(
        text,
        icon=icon,
        height=47,
        bgcolor=ACCENT if accent else PRIMARY,
        color=ON_ACCENT if accent else ON_PRIMARY,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=13)),
        on_click=on_click,
    )
