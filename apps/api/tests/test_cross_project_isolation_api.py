"""B-02: every child resource of project A is unreachable under project B's path.

Project scoping for child resources is enforced only by the ``project_id``
filters inside each repository; the authorization policy checks the owner, not
the child. So this test wires the REAL SQLAlchemy repositories (on SQLite, no
skip), creates two real projects, builds A's children through the real routes,
and then requests each child under B's path. Both projects exist, so a 404 can
only come from the child lookup, not from a missing project.

Each case asserts:
- the status and safe detail the route actually returns under B's path;
- the response does not contain any identifying value of A's resource;
- for mutating routes, that no row in any child table changed or was added;
- a control: the same request under A's own path succeeds.
"""

from __future__ import annotations

from collections.abc import Callable, Generator
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from ai_qa_copilot_api.auth import AppEnvironment, AuthSettings
from ai_qa_copilot_api.citations import SqlAlchemyCitationRepository
from ai_qa_copilot_api.document_status import SqlAlchemyDocumentStatusRepository
from ai_qa_copilot_api.documents import (
    CitationRecord,
    DocumentChunkRecord,
    DocumentIntakeRecord,
    DocumentRecord,
    DocumentSectionRecord,
    DocumentVersionRecord,
    ExecutionApprovalRecord,
    ExecutionJobRecord,
    ExecutionResultOutcome,
    ExecutionResultRecord,
    FindingFeedbackRecord,
    ParserJobRecord,
    ParserVersionRecord,
    QualityReportRevisionRecord,
    RequirementAnalysisRunRecord,
    RequirementFindingRecord,
    RetrievalTraceCandidateRecord,
    RetrievalTraceRecord,
    SourceLocationRecord,
)
from ai_qa_copilot_api.execution_approvals import SqlAlchemyExecutionApprovalRepository
from ai_qa_copilot_api.execution_jobs import SqlAlchemyExecutionJobQueue
from ai_qa_copilot_api.execution_results import (
    ExecutionResultPayload,
    SqlAlchemyExecutionResultRepository,
)
from ai_qa_copilot_api.finding_feedback import SqlAlchemyFindingFeedbackRepository
from ai_qa_copilot_api.ingestion import (
    InMemoryQuarantineStorage,
    SqlAlchemyDocumentIntakeRepository,
)
from ai_qa_copilot_api.main import create_app
from ai_qa_copilot_api.parser_queue import SqlAlchemyParserJobQueue
from ai_qa_copilot_api.projects import Base, SqlAlchemyProjectRepository
from ai_qa_copilot_api.quality_report_evidence_collection import (
    SqlAlchemyQualityReportEvidenceCollector,
)
from ai_qa_copilot_api.quality_report_generation import QualityReportGenerationService
from ai_qa_copilot_api.quality_report_revisions import (
    SqlAlchemyQualityReportRevisionRepository,
)
from ai_qa_copilot_api.requirements_analysis import (
    SqlAlchemyRequirementAnalysisRepository,
)


TIMESTAMP = datetime(2026, 11, 30, tzinfo=timezone.utc)
PASSAGE = "FR-CHECKOUT-001 must authorize checkout quickly."
UPLOAD_FILENAME = "isolation-requirements.md"
UPLOAD_BYTES = (
    b"# Requirements\n\n- REQ-ISO-001: The API must reject anonymous calls.\n"
)
TARGET_ID = "synthetic-order-api"

# Every table that holds a project child. A mutating attempt under B's path
# must leave every row of every one of these tables exactly as it was.
CHILD_TABLES = (
    DocumentIntakeRecord,
    ParserJobRecord,
    CitationRecord,
    RequirementAnalysisRunRecord,
    RequirementFindingRecord,
    FindingFeedbackRecord,
    ExecutionApprovalRecord,
    ExecutionJobRecord,
    ExecutionResultRecord,
    QualityReportRevisionRecord,
)


def local_bypass_settings() -> AuthSettings:
    """The owner identity the existing API tests use (local bypass)."""

    return AuthSettings(
        app_env=AppEnvironment.LOCAL,
        local_auth_bypass_enabled=True,
        cognito=None,
    )


def generated_test_case(citation_id: UUID, *, case_number: int) -> dict[str, object]:
    """A valid generated test case; ``case_number`` gives a distinct plan."""

    return {
        "schema_version": "generated-test-case/v1",
        "id": f"00000000-0000-0000-0000-{case_number:012d}",
        "title": f"Create a synthetic order {case_number}",
        "kind": "positive",
        "source_finding_id": "00000000-0000-0000-0000-00000000b0f1",
        "citation_ids": [str(citation_id)],
        "request": {
            "method": "POST",
            "path": "/orders",
            "query": [],
            "headers": [],
            "json_body": {"quantity": case_number},
        },
        "assertions": [
            {
                "target": "status_code",
                "selector": None,
                "operator": "equals",
                "expected_value": 201,
            }
        ],
    }


def seed_citation_source(
    sessions: sessionmaker[Session], project_id: UUID
) -> tuple[UUID, UUID, UUID]:
    """Insert one parsed passage and two selected retrieval candidates under A.

    Production has no retrieval route that creates these rows (INFRA-013), so
    the evidence chain is inserted directly, as ``test_citations.py`` does.
    The second candidate gives a citation that no analysis run has used yet:
    finding IDs are derived from the cited IDs, so re-analysing the same
    citation in one project collides (see the module report).
    """

    parser_id = UUID("00000000-0000-0000-0000-00000000b001")
    document_id = UUID("00000000-0000-0000-0000-00000000b002")
    version_id = UUID("00000000-0000-0000-0000-00000000b003")
    location_id = UUID("00000000-0000-0000-0000-00000000b004")
    section_id = UUID("00000000-0000-0000-0000-00000000b005")
    chunk_id = UUID("00000000-0000-0000-0000-00000000b006")
    trace_id = UUID("00000000-0000-0000-0000-00000000b007")
    spare_chunk_id = UUID("00000000-0000-0000-0000-00000000b009")
    with sessions.begin() as session:
        session.add_all(
            [
                ParserVersionRecord(
                    id=parser_id,
                    parser_name="markdown",
                    parser_version="v1",
                    normalization_version="normalization-v1",
                    created_at=TIMESTAMP,
                ),
                DocumentRecord(
                    id=document_id,
                    project_id=project_id,
                    document_type="markdown",
                    display_name="checkout.md",
                    created_at=TIMESTAMP,
                ),
                DocumentVersionRecord(
                    id=version_id,
                    document_id=document_id,
                    parser_version_id=parser_id,
                    version_number=1,
                    content_sha256="a" * 64,
                    byte_size=48,
                    content_type="text/markdown",
                    created_at=TIMESTAMP,
                ),
                SourceLocationRecord(
                    id=location_id,
                    document_version_id=version_id,
                    location_kind="line_range",
                    heading="Checkout",
                    line_start=3,
                    line_end=3,
                    page_start=None,
                    page_end=None,
                    json_pointer=None,
                ),
                DocumentSectionRecord(
                    id=section_id,
                    document_version_id=version_id,
                    source_location_id=location_id,
                    ordinal=0,
                    section_key="FR-CHECKOUT-001",
                    normalized_text=PASSAGE,
                    content_sha256="b" * 64,
                ),
                DocumentChunkRecord(
                    id=chunk_id,
                    document_version_id=version_id,
                    document_section_id=section_id,
                    source_location_id=location_id,
                    ordinal=0,
                    normalized_text=PASSAGE,
                    content_sha256="b" * 64,
                    chunking_version="chunking-v1",
                ),
                DocumentChunkRecord(
                    id=spare_chunk_id,
                    document_version_id=version_id,
                    document_section_id=section_id,
                    source_location_id=location_id,
                    ordinal=1,
                    normalized_text=PASSAGE,
                    content_sha256="b" * 64,
                    chunking_version="chunking-v1",
                ),
                RetrievalTraceRecord(
                    id=trace_id,
                    project_id=project_id,
                    retrieval_version="hybrid-v1",
                    fusion_method="reciprocal-rank-fusion-v1",
                    query="checkout authorization",
                    query_embedding=[0.5, 0.5],
                    embedding_model="embedding-test-v1",
                    embedding_version="embedding-v1",
                    document_version_ids=[str(version_id)],
                    document_types=["markdown"],
                    chunking_version="chunking-v1",
                    candidate_limit=10,
                    result_limit=10,
                    created_at=TIMESTAMP,
                ),
                RetrievalTraceCandidateRecord(
                    id=UUID("00000000-0000-0000-0000-00000000b008"),
                    retrieval_trace_id=trace_id,
                    document_chunk_id=chunk_id,
                    lexical_score=0.4,
                    lexical_rank=1,
                    semantic_distance=0.1,
                    semantic_rank=1,
                    fusion_score=0.03,
                    final_rank=1,
                ),
                RetrievalTraceCandidateRecord(
                    id=UUID("00000000-0000-0000-0000-00000000b00a"),
                    retrieval_trace_id=trace_id,
                    document_chunk_id=spare_chunk_id,
                    lexical_score=0.3,
                    lexical_rank=2,
                    semantic_distance=0.2,
                    semantic_rank=2,
                    fusion_score=0.02,
                    final_rank=2,
                ),
            ]
        )
    return trace_id, chunk_id, spare_chunk_id


@dataclass
class World:
    """Two real projects and one child of every kind under project A."""

    http: TestClient
    sessions: sessionmaker[Session]
    project_a: UUID
    project_b: UUID
    document_id: UUID
    citation_id: UUID
    spare_citation_id: UUID
    run_id: UUID
    finding_id: UUID
    approval_id: UUID
    queued_job_id: UUID
    finished_job_id: UUID
    revision_id: UUID
    plan_hash: str

    def child_ids(self) -> dict[str, UUID]:
        return {
            "document_id": self.document_id,
            "citation_id": self.citation_id,
            "spare_citation_id": self.spare_citation_id,
            "run_id": self.run_id,
            "finding_id": self.finding_id,
            "approval_id": self.approval_id,
            "queued_job_id": self.queued_job_id,
            "finished_job_id": self.finished_job_id,
            "revision_id": self.revision_id,
        }

    def a_values(self) -> tuple[str, ...]:
        """Values that identify A's resources and must never appear under B."""

        return (
            str(self.project_a),
            *(str(value) for value in self.child_ids().values()),
            self.plan_hash,
            PASSAGE,
            UPLOAD_FILENAME,
        )


def snapshot_child_tables(sessions: sessionmaker[Session]) -> dict[str, list[str]]:
    """Every row of every child table, as sorted text, to detect any change."""

    rows: dict[str, list[str]] = {}
    with sessions() as session:
        for record in CHILD_TABLES:
            columns = record.__table__.columns
            rows[record.__tablename__] = sorted(
                repr(tuple(row)) for row in session.execute(select(*columns))
            )
    return rows


def plan_hash_for(
    http: TestClient, project_id: UUID, test_case: dict[str, object]
) -> str:
    response = http.post(
        f"/projects/{project_id}/execution-plan-reviews",
        json={"generated_test_case": test_case, "target_id": TARGET_ID},
    )
    assert response.status_code == 200, response.text
    plan_hash = response.json()["plan_hash"]
    assert isinstance(plan_hash, str)
    return plan_hash


def approve(
    http: TestClient, project_id: UUID, test_case: dict[str, object]
) -> dict[str, Any]:
    expected = plan_hash_for(http, project_id, test_case)
    response = http.post(
        f"/projects/{project_id}/execution-approvals",
        json={
            "generated_test_case": test_case,
            "target_id": TARGET_ID,
            "expected_plan_hash": expected,
            "comment": None,
        },
    )
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[World]:
    for name in ("DATABASE_URL", "DATA_BUCKET_NAME"):
        monkeypatch.delenv(name, raising=False)
    engine = create_engine(f"sqlite+pysqlite:///{tmp_path / 'isolation.db'}")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(engine, expire_on_commit=False, class_=Session)

    projects = SqlAlchemyProjectRepository(sessions)
    project_a = projects.create(name="Project A", description=None).id
    project_b = projects.create(name="Project B", description=None).id

    citations = SqlAlchemyCitationRepository(sessions)
    trace_id, chunk_id, spare_chunk_id = seed_citation_source(sessions, project_a)
    citation_id = citations.create_from_selected_candidate(
        project_id=project_a, retrieval_trace_id=trace_id, document_chunk_id=chunk_id
    ).id
    spare_citation_id = citations.create_from_selected_candidate(
        project_id=project_a,
        retrieval_trace_id=trace_id,
        document_chunk_id=spare_chunk_id,
    ).id

    jobs = SqlAlchemyExecutionJobQueue(sessions)
    results = SqlAlchemyExecutionResultRepository(sessions)
    revisions = SqlAlchemyQualityReportRevisionRepository(sessions)
    app = create_app(
        local_bypass_settings(),
        project_repository=projects,
        citation_repository=citations,
        requirement_analysis_repository=SqlAlchemyRequirementAnalysisRepository(
            sessions
        ),
        finding_feedback_repository=SqlAlchemyFindingFeedbackRepository(sessions),
        execution_approval_repository=SqlAlchemyExecutionApprovalRepository(sessions),
        execution_job_queue=jobs,
        execution_result_repository=results,
        quality_report_revision_repository=revisions,
        quality_report_generation_service=QualityReportGenerationService(
            evidence_collector=SqlAlchemyQualityReportEvidenceCollector(sessions),
            revision_repository=revisions,
        ),
        document_intake_repository=SqlAlchemyDocumentIntakeRepository(sessions),
        # Raw bytes only; the project-scoped state is in the real repositories.
        quarantine_storage=InMemoryQuarantineStorage(),
        parser_job_queue=SqlAlchemyParserJobQueue(sessions),
        document_status_repository=SqlAlchemyDocumentStatusRepository(sessions),
    )

    with TestClient(app) as http:
        uploaded = http.post(
            f"/projects/{project_a}/documents",
            content=UPLOAD_BYTES,
            headers={
                "X-Upload-Filename": UPLOAD_FILENAME,
                "Content-Type": "text/markdown",
            },
        )
        assert uploaded.status_code == 202, uploaded.text
        document_id = UUID(uploaded.json()["id"])

        run = http.post(
            f"/projects/{project_a}/requirement-analysis-runs",
            json={"citation_ids": [str(citation_id)]},
        )
        assert run.status_code == 201, run.text
        run_id = UUID(run.json()["id"])
        assert run.json()["findings"], "the seeded passage must yield a finding"
        finding_id = UUID(run.json()["findings"][0]["id"])

        feedback = http.post(
            f"/projects/{project_a}/requirement-analysis-runs/{run_id}"
            f"/findings/{finding_id}/feedback",
            json={"action": "accept"},
        )
        assert feedback.status_code == 201, feedback.text

        # A finished job first, so the queue claims it and not the queued one.
        finished_approval = approve(
            http, project_a, generated_test_case(citation_id, case_number=2)
        )
        finished = http.post(
            f"/projects/{project_a}/execution-approvals/{finished_approval['id']}/execution-jobs"
        )
        assert finished.status_code == 201, finished.text
        finished_job_id = UUID(finished.json()["id"])
        claimed = jobs.claim_next()
        assert claimed is not None and claimed.job.id == finished_job_id
        results.record(
            project_id=project_a,
            job_id=finished_job_id,
            payload=ExecutionResultPayload(
                outcome=ExecutionResultOutcome.FAILED,
                failure_code="assertions_failed",
                assertion_results_json=(
                    '[{"operator":"equals","passed":false,'
                    '"selector":null,"target":"status_code"}]'
                ),
                request_evidence_json='{"headers":[],"method":"POST"}',
                response_evidence_json='{"elapsed_ms":41,"headers":[],"status_code":500}',
                transport_send_count=1,
            ),
        )

        approval = approve(
            http, project_a, generated_test_case(citation_id, case_number=1)
        )
        queued = http.post(
            f"/projects/{project_a}/execution-approvals/{approval['id']}/execution-jobs"
        )
        assert queued.status_code == 201, queued.text
        assert queued.json()["state"] == "queued"

        report = http.post(f"/projects/{project_a}/quality-reports")
        assert report.status_code == 201, report.text

        yield World(
            http=http,
            sessions=sessions,
            project_a=project_a,
            project_b=project_b,
            document_id=document_id,
            citation_id=citation_id,
            spare_citation_id=spare_citation_id,
            run_id=run_id,
            finding_id=finding_id,
            approval_id=UUID(approval["id"]),
            queued_job_id=UUID(queued.json()["id"]),
            finished_job_id=finished_job_id,
            revision_id=UUID(report.json()["id"]),
            plan_hash=str(approval["plan_hash"]),
        )
    engine.dispose()


@dataclass(frozen=True)
class Case:
    """One child route: how to call it, and what it returns under B's path."""

    name: str
    method: str
    path: str  # formatted with ``project`` plus the World child IDs
    expected_status: int
    expected_detail: str
    control_status: int
    mutating: bool = False
    body: Callable[[World], dict[str, object]] | None = None


CASES = (
    # Child id in the path, read routes.
    Case(
        "document status",
        "GET",
        "/projects/{project}/documents/{document_id}",
        404,
        "Document not found",
        200,
    ),
    Case(
        "citation",
        "GET",
        "/projects/{project}/citations/{citation_id}",
        404,
        "Citation not found",
        200,
    ),
    Case(
        "requirement analysis run",
        "GET",
        "/projects/{project}/requirement-analysis-runs/{run_id}",
        404,
        "Requirement analysis run not found",
        200,
    ),
    Case(
        "finding feedback list",
        "GET",
        "/projects/{project}/requirement-analysis-runs/{run_id}/findings/{finding_id}/feedback",
        404,
        "Finding not found",
        200,
    ),
    Case(
        "execution job",
        "GET",
        "/projects/{project}/execution-jobs/{queued_job_id}",
        404,
        "Execution job not found",
        200,
    ),
    Case(
        "execution evidence",
        "GET",
        "/projects/{project}/execution-jobs/{finished_job_id}/evidence",
        404,
        "Execution job not found",
        200,
    ),
    Case(
        "failure analysis",
        "GET",
        "/projects/{project}/execution-jobs/{finished_job_id}/failure-analysis",
        404,
        "Execution job not found",
        200,
    ),
    Case(
        "quality report revision",
        "GET",
        "/projects/{project}/quality-reports/{revision_id}",
        404,
        "Quality report revision not found",
        200,
    ),
    Case(
        "quality report export json",
        "GET",
        "/projects/{project}/quality-reports/{revision_id}/export/json",
        404,
        "Quality report revision not found",
        200,
    ),
    Case(
        "quality report export markdown",
        "GET",
        "/projects/{project}/quality-reports/{revision_id}/export/markdown",
        404,
        "Quality report revision not found",
        200,
    ),
    # Child id in the path, mutating routes.
    Case(
        "finding feedback create",
        "POST",
        "/projects/{project}/requirement-analysis-runs/{run_id}/findings/{finding_id}/feedback",
        404,
        "Finding not found",
        201,
        mutating=True,
        body=lambda world: {"action": "reject", "annotation": None},
    ),
    Case(
        "execution job enqueue",
        "POST",
        "/projects/{project}/execution-approvals/{approval_id}/execution-jobs",
        404,
        "Execution approval not found",
        201,
        mutating=True,
    ),
    Case(
        "execution job cancel",
        "DELETE",
        "/projects/{project}/execution-jobs/{queued_job_id}",
        404,
        "Execution job not found",
        200,
        mutating=True,
    ),
    # Child id (A's citation) in the request body, mutating routes.
    Case(
        "requirement analysis create (A's citation)",
        "POST",
        "/projects/{project}/requirement-analysis-runs",
        404,
        "Citation not found",
        201,
        mutating=True,
        body=lambda world: {"citation_ids": [str(world.spare_citation_id)]},
    ),
    Case(
        "execution plan review (A's citation)",
        "POST",
        "/projects/{project}/execution-plan-reviews",
        404,
        "Citation not found",
        200,
        mutating=True,
        body=lambda world: {
            "generated_test_case": generated_test_case(
                world.citation_id, case_number=3
            ),
            "target_id": TARGET_ID,
        },
    ),
    Case(
        "execution approval create (A's citation)",
        "POST",
        "/projects/{project}/execution-approvals",
        404,
        "Citation not found",
        201,
        mutating=True,
        body=lambda world: {
            "generated_test_case": generated_test_case(
                world.citation_id, case_number=3
            ),
            "target_id": TARGET_ID,
            # The real hash of this plan, so B's attempt is otherwise valid.
            "expected_plan_hash": plan_hash_for(
                world.http,
                world.project_a,
                generated_test_case(world.citation_id, case_number=3),
            ),
            "comment": None,
        },
    ),
)


def call(world: World, case: Case, project_id: UUID) -> Any:
    path = case.path.format(project=project_id, **world.child_ids())
    kwargs: dict[str, Any] = {}
    if case.body is not None:
        kwargs["json"] = case.body(world)
    return world.http.request(case.method, path, **kwargs)


@pytest.mark.parametrize("case", CASES, ids=[case.name for case in CASES])
def test_child_of_project_a_is_not_reachable_under_project_b(
    world: World, case: Case
) -> None:
    # Build any body first: it may itself call the API under A.
    before = snapshot_child_tables(world.sessions)

    foreign = call(world, case, world.project_b)

    assert foreign.status_code == case.expected_status, foreign.text
    assert foreign.json() == {"detail": case.expected_detail}
    for value in world.a_values():
        assert value not in foreign.text, f"A's value {value!r} leaked under B's path"
    if case.mutating:
        assert snapshot_child_tables(world.sessions) == before, (
            "a request under B's path changed or added a project child row"
        )

    # Control: the identical request under A's own path succeeds, so the
    # request above was well formed and failed only on the project scope.
    own = call(world, case, world.project_a)
    assert own.status_code == case.control_status, own.text


def test_cancel_under_b_leaves_a_job_queued_and_cancellable(world: World) -> None:
    job_path = "/projects/{project}/execution-jobs/" + str(world.queued_job_id)

    foreign = world.http.delete(job_path.format(project=world.project_b))
    after = world.http.get(job_path.format(project=world.project_a))

    assert foreign.status_code == 404
    assert after.status_code == 200
    assert after.json()["state"] == "queued"
    assert after.json()["cancel_requested_at"] is None
    with world.sessions() as session:
        state = session.scalar(
            select(ExecutionJobRecord.state).where(
                ExecutionJobRecord.id == world.queued_job_id
            )
        )
    assert state == "queued"
