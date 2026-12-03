"""System tests reuse the HTTP fixtures (FastAPI TestClient on an isolated temp database)."""

from tests.api.conftest import admin_headers, api, client  # noqa: F401  (pytest fixtures)
