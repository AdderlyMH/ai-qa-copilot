"""Cross-subject matrix: a valid token for another subject cannot reach the owner's data.

The API has one configured owner (``COGNITO_OWNER_SUBJECT``). A valid Cognito
token whose subject differs is refused at owner resolution with 403
``Owner access required`` (``auth.py``, ``valid_non_owner``), before any
project lookup. Subject A (the owner) creates a real project here; subject B,
with a token from the same issuer, client and signing key, then calls every
protected route on A's project that has no cross-subject test elsewhere. Each
call must get the exact denial body, carry nothing of A's project, and look
the same as a call on a project that does not exist.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import httpx
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from ai_qa_copilot_api.main import create_app
from ai_qa_copilot_api.projects import Base, SqlAlchemyProjectRepository
from test_auth import access_token, auth_settings, validator
from test_unauthenticated_route_matrix import (
    PROTECTED_ROUTES,
    VALID_BODIES,
    concrete_path,
)

OTHER_SUBJECT = "cross-subject-b"
PROJECT_NAME = "Cross subject canary A-7Q2M"
OWNER_REQUIRED = {"detail": "Owner access required"}

# Protected routes that already have a valid-non-owner test. Keep this a
# literal so a removed test or route shows up as a stale entry.
COVERED_ELSEWHERE: dict[tuple[str, str], str] = {
    (
        "POST",
        "/projects/{project_id}/documents",
    ): "test_archived_project_upload.py::test_non_owner_is_denied_without_learning_the_archive_state",
    (
        "GET",
        "/projects/{project_id}/documents",
    ): "test_document_status.py::test_non_owner_is_denied_and_audited",
    (
        "GET",
        "/projects/{project_id}/documents/{document_id}",
    ): "test_document_status.py::test_non_owner_is_denied_and_audited",
    (
        "POST",
        "/projects/{project_id}/requirement-analysis-runs/{run_id}/findings/{finding_id}/feedback",
    ): "test_finding_feedback_api.py::test_feedback_create_rejects_a_valid_non_owner_identity",
}

CROSS_SUBJECT_ROUTES = [
    route for route in PROTECTED_ROUTES if route not in COVERED_ELSEWHERE
]


class Subjects:
    def __init__(self, http: TestClient, private_key: rsa.RSAPrivateKey) -> None:
        self.http = http
        self.owner_headers = {"Authorization": f"Bearer {access_token(private_key)}"}
        self.other_headers = {
            "Authorization": f"Bearer {access_token(private_key, sub=OTHER_SUBJECT)}"
        }


@pytest.fixture(scope="module")
def private_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def subjects(
    private_key: rsa.RSAPrivateKey,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> Iterator[Subjects]:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    engine = create_engine(f"sqlite+pysqlite:///{tmp_path / 'cross-subject.db'}")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(engine, expire_on_commit=False, class_=Session)
    application = create_app(
        auth_settings(),
        validator(private_key),
        project_repository=SqlAlchemyProjectRepository(sessions),
    )
    with TestClient(application) as http:
        yield Subjects(http, private_key)
    engine.dispose()


def create_owner_project(subjects: Subjects) -> str:
    response = subjects.http.post(
        "/projects", json={"name": PROJECT_NAME}, headers=subjects.owner_headers
    )
    assert response.status_code == 201, response.text[:200]
    return str(response.json()["id"])


def request_as(
    subjects: Subjects,
    headers: dict[str, str],
    method: str,
    path: str,
    project_id: str,
) -> httpx.Response:
    response: httpx.Response = subjects.http.request(
        method,
        concrete_path(path.replace("{project_id}", project_id)),
        json=VALID_BODIES.get((method, path)),
        headers=headers,
    )
    return response


def test_every_covered_elsewhere_entry_is_a_protected_route() -> None:
    stale = sorted(set(COVERED_ELSEWHERE) - set(PROTECTED_ROUTES))
    assert stale == [], f"stale COVERED_ELSEWHERE entries: {stale}"
    assert CROSS_SUBJECT_ROUTES


def test_the_owner_can_read_the_project_it_created(subjects: Subjects) -> None:
    project_id = create_owner_project(subjects)

    response = subjects.http.get(
        f"/projects/{project_id}", headers=subjects.owner_headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == PROJECT_NAME


@pytest.mark.parametrize(
    ("method", "path"),
    CROSS_SUBJECT_ROUTES,
    ids=[f"{m} {p}" for m, p in CROSS_SUBJECT_ROUTES],
)
def test_other_subject_is_denied_on_the_owners_project(
    subjects: Subjects, method: str, path: str
) -> None:
    project_id = create_owner_project(subjects)

    response = request_as(subjects, subjects.other_headers, method, path, project_id)
    absent = request_as(subjects, subjects.other_headers, method, path, str(uuid4()))

    assert response.status_code == 403, (method, path, response.text[:200])
    assert response.json() == OWNER_REQUIRED
    assert PROJECT_NAME not in response.text
    assert project_id not in response.text
    assert (absent.status_code, absent.json()) == (403, OWNER_REQUIRED)


def test_other_subject_changes_nothing_on_the_owners_project(
    subjects: Subjects,
) -> None:
    project_id = create_owner_project(subjects)

    for method, path in CROSS_SUBJECT_ROUTES:
        if method != "GET":
            request_as(subjects, subjects.other_headers, method, path, project_id)

    listed = subjects.http.get("/projects", headers=subjects.owner_headers)
    project = subjects.http.get(
        f"/projects/{project_id}", headers=subjects.owner_headers
    )

    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [project_id]
    assert project.status_code == 200
    assert project.json()["name"] == PROJECT_NAME
    assert project.json()["archived_at"] is None
