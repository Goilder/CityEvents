"""Local favorite snapshots for the offline catalog."""

import json
from pathlib import Path
from typing import Any

from .preferences import data_directory


class Favorites:
    """Keep saved cards available after closing the application."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (data_directory() / "favorites.json")
        try:
            records = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            records = []
        self._events = (
            {
                entry["id"]: entry
                for entry in records
                if isinstance(entry, dict) and isinstance(entry.get("id"), int)
            }
            if isinstance(records, list)
            else {}
        )

    def contains(self, event_id: int) -> bool:
        """Check whether the event is saved."""
        return event_id in self._events

    def list(self) -> list[dict[str, Any]]:
        """Return saved cards with the most recently added first."""
        return list(reversed(self._events.values()))

    def toggle(self, event: dict[str, Any]) -> bool:
        """Save or remove a card and commit the new list atomically."""
        saved = self._events.copy()
        event_id = event["id"]
        added = event_id not in saved
        if added:
            saved[event_id] = {
                key: value for key, value in event.items() if key != "reviews"
            }
        else:
            del saved[event_id]

        self.path.parent.mkdir(parents=True, exist_ok=True)
        staged = self.path.with_suffix(".tmp")
        staged.write_text(
            json.dumps(list(saved.values()), ensure_ascii=False), encoding="utf-8"
        )
        staged.replace(self.path)
        self._events = saved
        return added
