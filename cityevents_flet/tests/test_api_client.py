"""Verify that cached catalog entries belong to the requested filters."""

import asyncio
from functools import partial

import httpx
import pytest

from cityevents_flet.services.api_client import ApiClient


def test_offline_cache(monkeypatch: pytest.MonkeyPatch) -> None:
    """Reuse a successful search only for the same path and parameters."""
    data = {"items": [{"id": 1}], "total": 1}
    online = True

    def respond(request: httpx.Request) -> httpx.Response:
        if not online:
            raise httpx.ConnectError("API stopped", request=request)
        return httpx.Response(200, json=data)

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        partial(httpx.AsyncClient, transport=httpx.MockTransport(respond)),
    )

    async def simulate() -> None:
        nonlocal online
        api = ApiClient()
        assert await api.get("/events", q="кофе", city_id=1) == (data, False)
        online = False
        assert await api.get("/events", city_id=1, q="кофе") == (data, True)
        with pytest.raises(httpx.ConnectError):
            await api.get("/events", city_id=2, q="кофе")

    asyncio.run(simulate())
