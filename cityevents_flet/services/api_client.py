"""Async JSON requests with a session cache for successful reads."""

import os
from typing import Any

import httpx

DEFAULT_API_URL = "http://127.0.0.1:8000"


class ApiClient:
    """Fetch catalog data and fall back to the same cached query offline."""

    def __init__(self, base_url: str | None = None) -> None:
        host = (base_url or os.getenv("CITYEVENTS_API_URL", DEFAULT_API_URL)).rstrip(
            "/"
        )
        self._base_url = f"{host}/api/v1"
        self._cache: dict[str, Any] = {}

    async def get(self, path: str, **params: str | int) -> tuple[Any, bool]:
        """Return JSON and whether it came from the offline cache."""
        key = str(httpx.URL(path, params=sorted(params.items())))
        try:
            async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
                response = await client.get(f"{self._base_url}{path}", params=params)
                response.raise_for_status()
                data = response.json()
        except httpx.TransportError:
            if key in self._cache:
                return self._cache[key], True
            raise
        self._cache[key] = data
        return data, False

    async def book(self, payload: dict[str, str | int]) -> dict[str, Any]:
        """Submit a booking and return the server confirmation."""
        async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
            response = await client.post(f"{self._base_url}/bookings", json=payload)
            response.raise_for_status()
            return response.json()
