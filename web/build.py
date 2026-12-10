"""Build a static CityEvents catalog from the Python app's demo data."""

import json
import shutil
from pathlib import Path

from PIL import Image

WEB = Path(__file__).resolve().parent
BACKEND = WEB.parent / "cityevents_backend" / "app"


def build() -> Path:
    """Prepare a self-contained website in web/dist."""
    out = WEB / "dist"
    images = out / "assets"
    images.mkdir(parents=True, exist_ok=True)
    for name in ("index.html", "styles.css", "app.js"):
        shutil.copyfile(WEB / name, out / name)
    catalog = {
        kind: json.loads(
            (BACKEND / "data" / f"{kind}.json").read_text(encoding="utf-8")
        )
        for kind in ("cities", "categories", "events", "reviews")
    }
    for event in catalog["events"]:
        filename = Path(event["image_url"]).name
        stem = Path(filename).stem
        with Image.open(BACKEND / "assets" / "event-images" / filename) as photo:
            photo.save(images / f"{stem}.webp", quality=76, method=6)
            photo.thumbnail((480, 300), Image.Resampling.LANCZOS)
            photo.save(images / f"{stem}-480.webp", quality=73, method=6)
        (images / filename).unlink(missing_ok=True)
        event["image_url"] = f"./assets/{stem}.webp"
        event["image_small"] = f"./assets/{stem}-480.webp"
    (out / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    (out / ".nojekyll").touch()
    return out


if __name__ == "__main__":
    print(build())
