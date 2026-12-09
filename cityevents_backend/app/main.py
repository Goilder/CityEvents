"""FastAPI application for the local CityEvents demo."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import API_PREFIX, ASSETS_DIR, CORS_ORIGINS, DATA_DIR
from .dependencies import load_records
from .models.event import Category, City, Event, Review
from .routers import bookings, categories, cities, events, health
from .services.bookings_service import BookingStore
from .services.events_service import EventCatalog


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    """Validate the JSON catalog and initialize per-run storage."""
    application.state.catalog = EventCatalog(
        cities=load_records(DATA_DIR / "cities.json", City),
        categories=load_records(DATA_DIR / "categories.json", Category),
        events=load_records(DATA_DIR / "events.json", Event),
        reviews=load_records(DATA_DIR / "reviews.json", Review),
    )
    application.state.bookings = BookingStore()
    yield


app = FastAPI(title="CityEvents Demo", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
for router in (health, cities, categories, events, bookings):
    app.include_router(router.router, prefix=API_PREFIX)
app.mount(
    "/event-images",
    StaticFiles(directory=ASSETS_DIR / "event-images"),
    name="event-images",
)
