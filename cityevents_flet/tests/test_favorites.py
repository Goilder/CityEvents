"""Verify that favorite snapshots survive reopening the local profile."""

from pathlib import Path

from cityevents_flet.services.favorites import Favorites


def test_favorites_stay_after_restart(tmp_path: Path) -> None:
    """Persist both the addition and removal of a favorite card."""
    path = tmp_path / "favorites.json"
    event = {"id": 5, "title": "Джаз при свечах", "reviews": [{"author": "Анна"}]}
    favorites = Favorites(path)
    assert favorites.toggle(event) is True
    reopened = Favorites(path)
    assert reopened.contains(5)
    assert reopened.list() == [{"id": 5, "title": "Джаз при свечах"}]
    assert reopened.toggle(event) is False
    assert Favorites(path).list() == []
