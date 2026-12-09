"""Defaults for the local demo API."""

from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
ASSETS_DIR = Path(__file__).parent / "assets"
DEFAULT_CITY_ID = 1
DEFAULT_PAGE_SIZE = 20
API_PREFIX = "/api/v1"
CORS_ORIGINS = ["*"]
