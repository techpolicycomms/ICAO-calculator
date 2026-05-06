"""Shared test fixtures.

The tests bypass the real Postgres by replacing the auth dependency
with a static `Principal`. This keeps the test suite hermetic
(no docker-compose required) while still exercising every router.
"""
from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient

from api.deps import Principal, get_current_principal
from api.main import app


@pytest.fixture(scope="session")
def fake_principal() -> Principal:
    return Principal(
        user_id=uuid.uuid4(),
        agency_id=uuid.uuid4(),
        role="admin",
        auth_method="jwt",
    )


@pytest.fixture(scope="session")
def client(fake_principal: Principal) -> TestClient:
    app.dependency_overrides[get_current_principal] = lambda: fake_principal
    return TestClient(app)
