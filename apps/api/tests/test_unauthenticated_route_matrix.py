"""Whole-app matrix: every registered route rejects a request with no credentials.

The app is built the way the 401 tests in ``test_auth.py`` build it: owner
authentication on through Cognito settings, the local bypass off. Each route
that is not on the literal ``PUBLIC_ROUTES`` allowlist below must answer 401
to a request with no ``Authorization`` header (TM-IAM-002, TM-IAM-007). A new
route that forgets the owner check fails here; a new public route needs a
deliberate edit to the allowlist.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from uuid import UUID

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from starlette.routing import Route

from ai_qa_copilot_api.main import create_app
from test_auth import auth_settings, validator

# Intentionally reachable without credentials. Keep this a literal: adding a
# public route must be a reviewed edit here.
PUBLIC_ROUTES: dict[tuple[str, str], str] = {
    ("GET", "/health"): "liveness probe, returns no project data",
    (
        "GET",
        "/demo",
    ): "guest demo read (ADR-019); serves only the server-selected publication",
    ("HEAD", "/demo"): "guest demo read (ADR-019), no body",
    ("POST", "/demo"): "guest route; write verbs are refused with 403, never 401",
    ("PUT", "/demo"): "guest route; write verbs are refused with 403, never 401",
    ("PATCH", "/demo"): "guest route; write verbs are refused with 403, never 401",
    ("DELETE", "/demo"): "guest route; write verbs are refused with 403, never 401",
    ("GET", "/openapi.json"): "FastAPI default schema route; not a documented decision",
    (
        "HEAD",
        "/openapi.json",
    ): "FastAPI default schema route; not a documented decision",
    ("GET", "/docs"): "FastAPI default Swagger UI; not a documented decision",
    ("HEAD", "/docs"): "FastAPI default Swagger UI; not a documented decision",
    ("GET", "/docs/oauth2-redirect"): "FastAPI default Swagger UI helper",
    ("HEAD", "/docs/oauth2-redirect"): "FastAPI default Swagger UI helper",
    ("GET", "/redoc"): "FastAPI default ReDoc UI; not a documented decision",
    ("HEAD", "/redoc"): "FastAPI default ReDoc UI; not a documented decision",
}

PATH_VALUE = str(UUID(int=1))
PATH_OVERRIDES = {"export_format": "json"}

# Minimal bodies that pass request validation, so the response shows the
# authentication decision rather than a 422 for a missing body.
VALID_BODIES: dict[tuple[str, str], dict[str, object]] = {
    ("POST", "/projects"): {"name": "Route matrix project"},
    ("POST", "/projects/{project_id}/analysis-runs"): {"synthetic_text": "x"},
    ("POST", "/projects/{project_id}/retrievals"): {"query": "x"},
    ("POST", "/projects/{project_id}/requirement-analysis-runs"): {
        "citation_ids": [PATH_VALUE]
    },
    (
        "POST",
        "/projects/{project_id}/requirement-analysis-runs/{run_id}/findings/{finding_id}/feedback",
    ): {"action": "accept"},
    ("POST", "/projects/{project_id}/execution-plan-reviews"): {
        "generated_test_case": {},
        "target_id": "route-matrix-target",
    },
    ("POST", "/projects/{project_id}/execution-approvals"): {
        "generated_test_case": {},
        "target_id": "route-matrix-target",
        "expected_plan_hash": "0" * 64,
    },
}


def registered_routes(app: FastAPI) -> list[tuple[str, str]]:
    routes: set[tuple[str, str]] = set()
    for route in app.routes:
        if isinstance(route, (APIRoute, Route)) and route.methods:
            routes.update((method, route.path) for method in route.methods)
    return sorted(routes)


ALL_ROUTES = registered_routes(create_app(auth_settings(), None))
PROTECTED_ROUTES = [route for route in ALL_ROUTES if route not in PUBLIC_ROUTES]


def concrete_path(path: str) -> str:
    return re.sub(
        r"\{([^}:]+)(?::[^}]*)?\}",
        lambda match: PATH_OVERRIDES.get(match.group(1), PATH_VALUE),
        path,
    )


@pytest.fixture(scope="module")
def private_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def client(
    private_key: rsa.RSAPrivateKey, monkeypatch: pytest.MonkeyPatch
) -> Iterator[TestClient]:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with TestClient(create_app(auth_settings(), validator(private_key))) as test_client:
        yield test_client


def test_the_route_list_is_not_empty_and_has_protected_routes() -> None:
    assert ALL_ROUTES
    assert PROTECTED_ROUTES


def test_every_allowlisted_public_route_still_exists() -> None:
    missing = sorted(set(PUBLIC_ROUTES) - set(ALL_ROUTES))
    assert missing == [], f"stale PUBLIC_ROUTES entries: {missing}"


def test_every_valid_body_entry_is_a_protected_route() -> None:
    stale = sorted(set(VALID_BODIES) - set(PROTECTED_ROUTES))
    assert stale == [], f"stale VALID_BODIES entries: {stale}"


@pytest.mark.parametrize(
    ("method", "path"), PROTECTED_ROUTES, ids=[f"{m} {p}" for m, p in PROTECTED_ROUTES]
)
def test_route_without_credentials_is_unauthorized(
    client: TestClient, method: str, path: str
) -> None:
    response = client.request(
        method, concrete_path(path), json=VALID_BODIES.get((method, path))
    )

    assert response.status_code == 401, (method, path, response.text[:200])
