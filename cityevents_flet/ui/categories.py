"""Use the same category symbols in filters and across the catalog."""

import flet as ft

CATEGORY_ICONS = {
    "local_cafe": ft.Icons.LOCAL_CAFE_OUTLINED,
    "movie": ft.Icons.MOVIE_OUTLINED,
    "sports": ft.Icons.DIRECTIONS_RUN_ROUNDED,
    "palette": ft.Icons.PALETTE_OUTLINED,
    "music_note": ft.Icons.MUSIC_NOTE_ROUNDED,
}


def category_icon(key: str | None) -> ft.Icons:
    """Return a useful symbol for both known and newly added categories."""
    return CATEGORY_ICONS.get(key, ft.Icons.EVENT_OUTLINED)
