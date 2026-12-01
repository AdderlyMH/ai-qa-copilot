# AI Quality Engineering Copilot

An AI quality-engineering copilot that analyzes requirements and OpenAPI specs, generates grounded API tests, and shows its evidence, with restricted execution deliberately off.

> **Status (2026-12-01)**
>
> - **Live:** a static guest demo snapshot, and an owner app with Cognito sign-in, synthetic-text analysis with OpenAI and Markdown/text upload with a visible status ([ADR-018](docs/adr/ADR-018-production-composition-lambda-runtime-and-secrets.md) production scope; [project status](docs/PROJECT_STATUS.md)).
> - **Disabled on purpose:** restricted execution, production retrieval and indexing, and Anthropic Claude in production ([ADR-018](docs/adr/ADR-018-production-composition-lambda-runtime-and-secrets.md), owner decision 2026-10-13).
> - **Evaluation limit:** the development split cannot measure model accuracy: in 59 of 60 cases the model-visible inputs do not identify the expected answer ([ADR-015](docs/adr/ADR-015-informed-baseline-development-comparison.md), amendment of 2026-10-05).
> - **SG-07 (owner decision, 2026-11-29):** SG-07 is NOT met by the gate's literal text: one dev-only High (item 11, zod) is accepted, not resolved. Every other finding is dispositioned. The owner accepts this exception and does not treat it as blocking the 2026-12-20 release (OWNER DECISION 2026-11-29). Container and secret scan evidence was archived on 2026-11-30 ([evidence](docs/evidence/sg-07-scan-2026-11-30/README.md); HARD-005 deliverable (d), owner-run). On 2026-11-29 the register rule was also aligned with the gate text: Critical and High findings block release, and Medium and Low findings need a documented disposition. The two Medium container findings on the deployed images (SG-07 item 2) are an accepted risk until 2027-01-15 ([SG-07 disposition register](docs/INFRASTRUCTURE.md#sg-07-disposition-register); [project status](docs/PROJECT_STATUS.md)).
> - **HARD-002** (the threat-model verification matrix) was run on 2026-11-20 and **accepted** by the owner on 2026-11-21 under the owner amendment of 2026-11-13. "Accepted" means the amended acceptance was applied, not that all gates passed: SG-02, the SG-03 allowed path and SG-08 are **unmet**, as is the EVAL-007 clause. SG-07 was unmet in the run; its 2026-11-29 status is above ([BACKLOG](docs/BACKLOG.md), HARD-002; [Security](#security)).

## Problem

Software teams spend substantial manual effort turning incomplete requirements
and API specifications into reliable, risk-based tests. Generic LLM workflows
often produce plausible but unsupported test cases, weak traceability, unsafe
tool execution, and no measurable quality or cost controls
([project charter](docs/PROJECT_CHARTER.md)).

The copilot is designed to ground findings in uploaded requirements and
OpenAPI evidence, produce schema-validated analysis and test artifacts, link
requirements to risks and tests, require explicit approval before any API
execution, and measure quality and cost against a versioned benchmark
(charter, section 2). Several of these parts exist in code but are not
deployed: production retrieval and embeddings (INFRA-013), restricted
execution against a sandbox target (INFRA-004), and OpenAPI and PDF parsing
(production parses Markdown and text only). The benchmark has no release
evaluation result (see [Evaluation](#evaluation)). See the status box and
[Limitations](#limitations).

## Demo

- **Guest demo:** <https://ai-qa-copilot-demo.pages.dev/> is a static,
  read-only snapshot built offline from a synthetic order-service requirements
  document: eight requirements, fourteen findings and five generated tests,
  each finding shown with the requirement line it cites. No model was called to
  build it; it is not an evaluation result. The page verifies its own data hash
  before showing anything. Guests cannot upload or run anything
  ([ADR-019](docs/adr/ADR-019-guest-demo-snapshot.md)).
- **Owner app:** the static owner app on Cloudflare Pages, with Cognito
  sign-in. It is for the owner only and is not public
  ([ADR-022](docs/adr/ADR-022-owner-app-frontend-host.md)).
- **Showcase site:** <https://ai-qa-copilot-demo.pages.dev/> (the guest demo above).
- TODO(owner): add the demo video link (PORT-005).

## Architecture

| Part | What the docs record | Source |
|---|---|---|
| API | FastAPI on AWS Lambda (arm64 container images), wrapped by Mangum, behind an API Gateway HTTP API | [ADR-018](docs/adr/ADR-018-production-composition-lambda-runtime-and-secrets.md) |
| Owner sign-in | Cognito Hosted UI, authorization code with PKCE, on a Cognito prefix domain; the API accepts only validated access tokens for one configured owner | [ADR-008](docs/adr/ADR-008-cognito-owner-guest-authorization.md), ADR-018 |
| Database | RDS for PostgreSQL, db.t4g.micro, Single-AZ, gp3 20 GiB | [ADR-020](docs/adr/ADR-020-production-database-rds-postgresql.md) |
| Workers | Parser, general and executor Lambdas woken by SQS; the message is a wake-up and the database claim selects the job. The general worker is a no-op until INFRA-013; the executor is disabled and has never run | ADR-018, [project status](docs/PROJECT_STATUS.md) |
| Parser isolation | The parser runs with no route except the S3 gateway endpoint and no model key | [ADR-009](docs/adr/ADR-009-parser-isolation.md), ADR-018 |
| Egress | A NAT instance (not a managed NAT gateway); compute runs in one Availability Zone | [ADR-017](docs/adr/ADR-017-network-egress-and-database-connectivity.md) |
| Owner app | Static Next.js export on a Cloudflare Pages project, deployed by a CI workflow | [ADR-022](docs/adr/ADR-022-owner-app-frontend-host.md) |
| Guest demo | A pre-sanitized snapshot published by a local script and served from Cloudflare Pages | [ADR-019](docs/adr/ADR-019-guest-demo-snapshot.md) |
| Model | OpenAI only in production; Anthropic Claude is available locally and for evaluation | [ADR-013](docs/adr/ADR-013-anthropic-claude-second-provider.md), ADR-018 |

The full design is in [Architecture](docs/ARCHITECTURE.md) and the
[ADR index](docs/adr/README.md).

## Setup (local)

Prerequisites: Python 3.13 (`.python-version`), uv 0.11.16, Node.js 24
(`.node-version`), npm 11.16.0, and Docker with Compose v2 for `db-check`.

The shortest path that needs no cloud account and no API key:

```powershell
python scripts/tasks.py bootstrap
python scripts/tasks.py ci
python scripts/tasks.py e2e
```

| Command | What it does |
|---|---|
| `bootstrap` | Installs the locked Python and npm dependency graphs. |
| `ci` | The Docker-free local validation contract: formatting, lint, type checks, tests, the web build and documentation validation. |
| `dev` | Starts FastAPI on 127.0.0.1:8000 and Next.js on localhost:3000. |
| `e2e` | The Playwright smoke test: creates a project and saves a synthetic analysis against a test-only API launcher with SQLite and a fixed fake model. |
| `db-check` | Runs migrations, rollback and the project routes against an isolated PostgreSQL container. |

Last recorded run: 2266 collected, 2185 passed, 81 skipped on 2026-12-01 at
`d90a38b` via `py scripts/tasks.py ci` (exit 0).

What runs without keys, and what does not:

- The full local app needs PostgreSQL (`DATABASE_URL`) and a model key
  (`OPENAI_API_KEY`, or `ANTHROPIC_API_KEY` with `MODEL_PROVIDER=anthropic`).
  Without them the project and analysis routes fail closed. The owner app does
  not run locally without a database.
- Full local setup (PostgreSQL, migrations, auth bypass, Claude): [local development guide](docs/LOCAL_DEVELOPMENT.md).
- The `e2e` launcher (`apps/web/e2e/api_launcher.py`) is test-only. It does not
  exercise the production wiring; the provenance it shows comes from its fake.
- So the runnable demo without keys is the `e2e` test plus the guest demo
  snapshot viewer. To preview the viewer, follow
  [Preview the viewer locally](docs/INFRASTRUCTURE.md#preview-the-viewer-locally).
- On Windows the test suite needs Git's bash first on `PATH`
  ([INFRASTRUCTURE](docs/INFRASTRUCTURE.md)).

CI runs `application-ci`, `docs-validation`, `e2e-smoke` (not a required
check) and `terraform-ci` on pull requests, some only for matching paths. The
evaluation workflows and the
owner-app deploy run only by manual dispatch.

## Evaluation

- **Approach:** a versioned benchmark with development, validation and holdout
  splits, scored on discriminating checks: required ground-truth IDs, no
  unexpected IDs, source references and the policy boundary
  ([evaluation plan](docs/EVALUATION_PLAN.md)).
- **Informed single-call baseline:** one model call with the catalog in the
  prompt ([ADR-015](docs/adr/ADR-015-informed-baseline-development-comparison.md)).
  The task is **catalog selection**, not open issue discovery.
- **Development-split finding (ADR-015, 2026-10-05):** in 59 of 60 cases, the
  inputs the model sees are shared with another case that expects a different
  answer. Scores from that split must not be read as model accuracy.
- **Provider comparison:** [ADR-016](docs/adr/ADR-016-objective-fixture-v4-provider-comparison.md)
  added objective-bearing fixture v4. The
  [v4 comparison report](docs/EVALUATION_V4_PROVIDER_COMPARISON.md) records two
  full runs per provider (Claude C1/v1 and OpenAI O1/v1, 31 development cases,
  2026-10-09). Its results are design-set results, not independently validated,
  never B1, B2 or gate evidence, and make no significance claim.
- **The production model was never benchmarked.** Production uses B1/v1
  (`gpt-5.6-terra`, `B1_MODEL_ID` in
  `apps/api/src/ai_qa_copilot_api/model_gateway.py`); the v4 runs used other
  models, O1/v1 (`gpt-6.1-sol`) and Claude C1/v1 (`claude-sonnet-5-5`)
  ([evaluation report](docs/EVALUATION_REPORT.md)).
- **No release evaluation has run.** No validation or holdout case has been
  scored, and no evaluation gate (EG-01 to EG-09) has a recorded result
  ([evaluation report](docs/EVALUATION_REPORT.md)).
- No accuracy, latency or quality figure is claimed here.

## Security

The threat model defines eight release gates
([THREAT_MODEL, section 14](docs/THREAT_MODEL.md#14-security-release-gates)).
HARD-002 evaluates them. It was run on 2026-11-20 on commit `6aca5a1` and
accepted by the owner on 2026-11-21 under the owner amendment of 2026-11-13.
"Accepted" means the amended acceptance was applied, not that all gates
passed ([BACKLOG](docs/BACKLOG.md), HARD-002;
[evidence](docs/evidence/hard-002-2026-11-20/README.md#gate-table)). The
table is copied from the
[evaluation report, section 4](docs/EVALUATION_REPORT.md#4-safety):

| Gate | Recorded result |
|---|---|
| SG-01 | 35/35 tests, tests pass on the run commit |
| SG-02 | UNMET |
| SG-03 | Allowed path (SEC-NET-006) UNMET; 37 denial-path tests with no failures |
| SG-04 | 27/27 tests, tests pass on the run commit |
| SG-05 | 128/128 tests, tests pass on the run commit |
| SG-06 | Partial: 33/33 tests, db-check 151, 0 canary matches; history, image-layer and log scans NOT RUN |
| SG-07 | UNMET in the 2026-11-20 run while SG-07 item 2 was open; 0 findings at blocking scanner levels. Since 2026-11-29: NOT met by the gate's literal text (one dev-only High, item 11, accepted, not resolved); every other finding dispositioned; owner exception, not treated as blocking the 2026-12-20 release (OWNER DECISION 2026-11-29); scan evidence archived 2026-11-30 ([evidence](docs/evidence/sg-07-scan-2026-11-30/README.md)) |
| SG-08 | UNMET; 29 contract tests with no failures |
| EVAL-007 clause | UNMET |

The tests ran on the run commit's source, not against the deployed system,
and the run commit's dependency set differs from the deployed images' set
([evidence](docs/evidence/hard-002-2026-11-20/README.md)). The table's other
rows are copied from the evaluation report. The SG-07 row also carries the
2026-11-29 owner decision, which the evaluation report does not:

- **Status:** SG-07 is NOT met by the gate's literal text: one dev-only High
  (item 11, zod) is accepted, not resolved. Every other finding is
  dispositioned. The owner accepts this exception and does not treat it as
  blocking the 2026-12-20 release (OWNER DECISION 2026-11-29). Container and
  secret scan evidence was archived on 2026-11-30
  ([evidence](docs/evidence/sg-07-scan-2026-11-30/README.md); HARD-005
  deliverable (d), owner-run).
- **Register rule:** on 2026-11-29 the SG-07 register rule was aligned with
  the gate text. Critical and High findings block release; Medium and Low
  findings need a documented disposition. The gate text itself is unchanged.
- **Item 2:** risk-accepted until 2027-01-15.
- **Item 11:** a High, development-only `zod` finding, accepted and not
  resolved.
- **Evidence (updated 2026-11-30):** the container category rests on the
  archived ECR scan results for the four deployed digests (MEDIUM 2 each, no
  High or Critical), and the secret category on the archived settings
  capture. Both are owner-run
  ([evidence](docs/evidence/sg-07-scan-2026-11-30/README.md)).
- **Still unmet:** SG-02, the SG-03 allowed path, SG-08 and the EVAL-007
  clause.

- **Security harness** (`scripts/security_harness.py`): a **fixture-versus-table
  consistency check** through fake adapters. It is never evidence that the
  application enforces a gate.
- **HARD-001 scanners** (accepted 2026-11-12): GitHub secret scanning, Bandit,
  pip-audit, `npm audit`, Dependabot, the Amazon ECR scan on push and Checkov.
  Container scanning is read by the owner and is not part of CI.
- **SG-07 item 2:** three newer base images (scanned 2026-11-13, 2026-11-16
  to 2026-11-18, and 2026-11-25 to 2026-11-27; owner-run) each removed the two
  Medium findings but carried the same High (`rpm`, `rpm-libs`) and Medium and
  Low (`sqlite-libs`) findings, so the pin was reverted to the 2026-11-09 base
  and nothing was deployed from them. On 2026-11-30 the base tag resolved to
  the already rejected `50ce5712…` base, so nothing was built and the pin
  stays `00632c00…` ([project status](docs/PROJECT_STATUS.md), 2026-11-30).
  The production images are still the 2026-11-07 set
  ([SG-07 disposition register](docs/INFRASTRUCTURE.md#sg-07-disposition-register),
  item 2;
  [Refresh the base image digest](docs/INFRASTRUCTURE.md#refresh-the-base-image-digest)).

## Limitations

- The parser accepts only `- REQ-ID: text` lines; heading-form requirements
  are not recognized
  ([accepted format](docs/INFRASTRUCTURE.md#accepted-markdown-requirement-format)).
- Restricted execution is disabled and has never run; SG-08 and the SG-03
  allowed path are unmet.
- Production retrieval and indexing, Claude in production and PDF uploads are
  out of the production scope (ADR-018).
- Compute and the NAT instance run in one Availability Zone (accepted by the
  owner on 2026-10-13).
- No high availability: a single Availability Zone and one NAT instance. The
  database is RDS Single-AZ, and no availability, RPO or RTO is claimed
  ([ADR-020](docs/adr/ADR-020-production-database-rds-postgresql.md)).
- Shared API throttle: one stage-wide bucket of 5 requests per second, burst
  10 (Terraform defaults in `infra/modules/compute_api`), shared by every
  caller. Anonymous traffic can exhaust it, so the owner and guests then get
  429.
- Owner sign-in is password-only (single owner, self sign-up off; optional MFA
  is deferred, HARD-005 (c)).
- The public /demo page of the showcase site describes the designed pipeline
  (retrieval and restricted execution steps); both are implemented in code but
  disabled in production. The page states it is a static demo from synthetic
  data with no backend. Copy fix deferred past the release (editing
  `apps/web/src` is a NOT VERIFIED case for the HARD-002 rerun rule).
- Unauthenticated API surface (2026-12-01): the OpenAPI schema and the Swagger
  UI are served without credentials. These are FastAPI defaults, not a
  documented decision. Owner-read on 2026-12-01: `GET /openapi.json` and
  `GET /docs` both returned 200 on the production API; `/redoc` was not
  checked. Seven POST routes return a 422 describing the expected body before
  the authentication check; no handler runs and no project data is returned.
  The repository is public, so the schema is not secret. Disabling the docs
  routes and authenticating before body validation need an `apps/api/src`
  change (a HARD-002 rerun and a deploy), so both are post-release. The matrix
  test records the current state
  (`apps/api/tests/test_unauthenticated_route_matrix.py`, `PUBLIC_ROUTES`).
- The Cognito prefix-domain charge is unconfirmed until the first monthly bill.
- The API role has no `s3:DeleteObject` for orphan cleanup (INFRA-006
  follow-up).
- The restore test made no data-integrity check on the copy, and the image
  rollback was exercised on the parser only (HARD-004).
- HARD-003 gaps: the `4xx` alarm's email path was not exercised, and the
  token-bucket behavior is not verified.
- The evaluation cannot support an accuracy claim (see [Evaluation](#evaluation)).
- Production model request settings (2026-11-30, backend audit, kept outside
  the repository):
  - **What the adapter sends:** the production OpenAI adapter (the B1 path in
    `model_gateway.py`, used by `analysis_runs.py`, with `MODEL_PROVIDER` unset
    on the API) sends only `model`, `input`, `reasoning` and `text`. It sets no
    `store`, `max_output_tokens` or `service_tier`.
  - **What its parser checks:** it takes the first `output_text` without
    checking `status` or refusal parts. The evaluation adapter
    (`openai_informed_evaluation_adapter.py`) applies those guards.
  - **Storage:** owner text of up to 4,000 characters is therefore sent with
    OpenAI's default storage, by the repository's own reading. The project's
    actual data-retention setting is **NOT VERIFIED**; the OpenAI data-controls
    page settles it.
  - **Spend and truncation:** output per call is bounded only by the timeout
    and the 6.00 USD OpenAI project limit. A truncation fails closed as an
    untyped invalid-JSON error.
  - **No change before release:** B1 is pinned by project rule, so the code
    stays as it is; a new B2 configuration is post-release.
- Routes that are reachable in production but inert (2026-11-30, backend
  audit):
  - **Execution:** `POST` execution approvals and execution jobs persist and
    return 201. The executor runs only when
    `AI_QA_COPILOT_EXECUTION_WORKER_ENABLED` is exactly `true`, which it is not
    in production, so jobs stay `queued`.
  - **`/retrievals`:** returns 503 (`UnavailableRetrievalCitationService`).
  - **API `/demo` publication:** unavailable
    (`UnavailableDemoPublicationRepository`).
  - **Requirement analysis:** it requires `citation_ids`, and citations are
    created only from retrieval traces, so it cannot produce a result in
    production.
  - Whether the owner app calls these routes is **NOT VERIFIED**.
- Upload intake and the parser-job enqueue are separate transactions
  (`ingestion.py`; 2026-11-30, backend audit). If the enqueue fails after the
  intake commit, the owner gets a 503 and the upload stays quarantined with no
  parser job. Re-uploading the same file retries, because the dedup path calls
  the idempotent enqueue. Nothing reaches parsing unvalidated.
- The upload quota check and the insert are not atomic (2026-11-30, backend
  audit). `project_usage` is read in one session and the insert is a later
  transaction, so concurrent uploads can exceed `max_files_per_project` or
  `max_total_bytes_per_project`. The single owner and the shared throttle keep
  the practical risk small. The document-version race is covered by
  `uq_document_versions_number` and fails closed as a 503.
- Analysing the same citations twice in one project returns 503 (2026-11-30).
  Finding IDs derive only from the rule and the cited IDs, and they are primary
  keys (`requirements_analysis.py:321-324`). This is not reachable in
  production (see the inert-routes item above). It is recorded in
  [BACKLOG](docs/BACKLOG.md), HARD-005, "Observed while writing the B-02 test".

## Costs

Only recorded figures, in USD:

| Item | Figure | Source |
|---|---|---|
| Database tier (db.t4g.micro and 20 GB gp3) | 13.98 per month, estimate (list prices read 2026-10-16) | [ADR-020](docs/adr/ADR-020-production-database-rds-postgresql.md) |
| NAT instance egress (instance, root volume, public IPv4) | about 7.36 per month, estimate (read 2026-10-12/13) | [ADR-017](docs/adr/ADR-017-network-egress-and-database-connectivity.md) |
| Cost Explorer, 2026-11-01 to 2026-11-12 | RDS 5.32, VPC 1.38, EC2 compute 1.15, Secrets Manager 0.61, EC2-Other 0.24, ECR 0.11, Cognito 0, tax 1.59 | [INFRASTRUCTURE](docs/INFRASTRUCTURE.md), HARD-003, owner-read 2026-11-12 |
| Budgets | `monthly-35` (35) and `monthly-50-hard` (50), outside Terraform | INFRASTRUCTURE, owner-read 2026-11-12 |
| Evaluation spend, v4 comparison | 2.408122 charged across 8 runs | [v4 report](docs/EVALUATION_V4_PROVIDER_COMPARISON.md) |

The Cost Explorer reading is partial: Cost Explorer lags, the cause of the VPC
line is not verified, and Cognito showed no charge through 2026-11-12. The
evaluation ADRs set budgets, not spend: ADR-015 declares 6.00 for the
development split and 0.80 for smoke, and authorizes no spend
([ADR-014](docs/adr/ADR-014-c1-budgeted-provider-comparison-evaluation.md),
ADR-015). A monthly total is not recorded.

## Links

- [Project status](docs/PROJECT_STATUS.md) and [backlog](docs/BACKLOG.md)
- [Product requirements](docs/PRODUCT_REQUIREMENTS.md) and
  [project charter](docs/PROJECT_CHARTER.md)
- [Architecture](docs/ARCHITECTURE.md), the
  [architecture diagrams](docs/ARCHITECTURE_DIAGRAMS.md) and the
  [ADR index](docs/adr/README.md)
- [Threat model](docs/THREAT_MODEL.md) and the
  [control traceability matrix](docs/CONTROL_TRACEABILITY_MATRIX.md)
- [Evaluation plan](docs/EVALUATION_PLAN.md) and the
  [benchmark fixture guide](fixtures/benchmark/README.md)
- [Evaluation report](docs/EVALUATION_REPORT.md)
- [Demo scenario and reset process](docs/DEMO_SCENARIO.md)
- [Local development guide](docs/LOCAL_DEVELOPMENT.md)
- [Infrastructure and runbooks](docs/INFRASTRUCTURE.md), including
  [restore and rollback](docs/INFRASTRUCTURE.md#restore-and-rollback-procedures-hard-004-2026-11-12)
- [Repository governance evidence](docs/REPOSITORY_GOVERNANCE.md)

## License

This repository is licensed under the [MIT License](LICENSE).
