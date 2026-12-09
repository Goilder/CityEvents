"""Local settings shared by the desktop guide."""

import json
import os
from pathlib import Path
from typing import Literal, cast

ThemeChoice = Literal["system", "light", "dark"]
THEME_CHOICES: tuple[ThemeChoice, ...] = ("system", "light", "dark")


def data_directory() -> Path:
    """Return the directory for settings and favorites on this device."""
    default_dir = Path(os.getenv("LOCALAPPDATA", Path.home())) / "CityEvents"
    return Path(os.getenv("CITYEVENTS_DATA_DIR", default_dir))


def load_theme() -> ThemeChoice:
    """Restore a valid saved theme, defaulting to the system appearance."""
    try:
        settings = json.loads(
            (data_directory() / "settings.json").read_text(encoding="utf-8")
        )
    except (OSError, ValueError):
        return "system"
    choice = settings.get("theme") if isinstance(settings, dict) else None
    return cast(ThemeChoice, choice) if choice in THEME_CHOICES else "system"


def save_theme(theme: ThemeChoice) -> None:
    """Store the appearance setting without leaving a partial preferences file."""
    path = data_directory() / "settings.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    staged = path.with_suffix(".tmp")
    staged.write_text(json.dumps({"theme": theme}) + "\n", encoding="utf-8")
    staged.replace(path)
