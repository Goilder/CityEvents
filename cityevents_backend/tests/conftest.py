"""Use a fresh API lifespan and store for each test."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Run requests against the real ASGI application in one test session."""
    with TestClient(app) as test_client:
        yield test_client
