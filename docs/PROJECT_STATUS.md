# Project Status — AI Quality Engineering Copilot

## Cross-subject test, dependency-PR hold — 2026-12-01 (evening)

**Status:** one test-only PR merged, then docs only, on branch
`docs/c1-runbook-and-status-2026-12-01`. No `apps/api/src` change, no build
and no deploy.

- **PR #309** (merge `7fa273a`): the route-matrix findings and plan
  annotations recorded in the entry below.
- **PR #310** (merge `5eefa14`): cross-subject denial matrix
  (`apps/api/tests/test_cross_subject_denial_matrix.py`, 25 cases). The API
  has a single configured owner (`COGNITO_OWNER_SUBJECT`) and no per-project
  owner column; a valid token for another subject is refused 403 `Owner
  access required` before any lookup. 22 of the 26 protected routes had no
  such test; the other 4 are tested elsewhere. Mutation proof (from the PR):
  with the owner check disabled, all 22 route cases failed. No route returned
  the owner's data. This is not per-resource tenant isolation and not SG
  evidence on its own.
- **ci baseline at `5eefa14`:** `python scripts/tasks.py ci` passed with 2322
  collected, 2241 passed and 81 skipped (run locally 2026-12-01 on this
  branch, whose only changes from `5eefa14` are documentation and
  `MANIFEST.json`).
- **OWNER DECISION 2026-12-01:** none of the 6 open Dependabot PRs is merged
  before the 2026-12-20 release:
  - #314 and #313: hashicorp/aws 6.68.0 to 6.74.0 (infra only);
  - #312 httpx, #311 types-pyyaml, #283 ruff, #282 pyyaml.

  Reason: the pip bumps change `uv.lock`/`pyproject.toml` and would trigger
  the HARD-002 rerun. Why the pip PRs' checks fail has not been looked at.
- **Not done:** no source change, no deploy.

## Injection-isolation and route-matrix tests, live docs-route check — 2026-12-01 (afternoon)

**Status:** two test-only PRs merged, then docs only, on branch
`docs/route-matrix-and-plan-annotations-2026-12-01`. No `apps/api/src`
change, no build and no deploy.

- **PR #307** (merge `ac05365`): prompt-injection isolation on the production
  analysis path (`apps/api/tests/test_analysis_run_injection_isolation.py`).
  The test pins that the request built for the model gateway carries the
  injected text only in `user_input`, never in the developer instruction. It
  does not test how the gateway maps that request to the provider payload.
- **PR #308** (merge `1ec9dfe`): whole-app unauthenticated route matrix
  (`apps/api/tests/test_unauthenticated_route_matrix.py`). Every registered
  route not on the literal `PUBLIC_ROUTES` allowlist must answer 401 without
  credentials; all 26 protected routes do. Before it, 15 of the 26 had no
  explicit unauthenticated-401 test.
- **Live check (owner-read, 2026-12-01):** `GET /openapi.json` and `GET /docs`
  both returned 200 on the production API; `/redoc` was not checked. Recorded
  in the README Limitations; the two fixes are post-release candidates, not
  approved scope ([BACKLOG](BACKLOG.md), section 11).
- **Not done:** no source change, no deploy, no HARD-002 rerun. SG-02 stays
  **UNMET**: the isolation test covers one path and is not the `SEC-PI-*`
  matrix SG-02 requires.

## Release-gate owner decision, README refresh, evaluation limitations — 2026-12-01

**Status:** docs only, on branch `docs/evaluation-honesty-2026-12-01`. No new
evaluation run, no fixture data change (only the `fixtures/benchmark/README.md`
text changed), and no build, apply or deploy.

- **OWNER DECISION 2026-12-01** ([BACKLOG](BACKLOG.md):1299): the 2026-12-20
  release is a portfolio release, not an MVP release-gate pass; EG-01 to EG-09
  are recorded as unrun, not waived as passed. It clarifies that the older
  "EG-02 to EG-09 have no recorded result" lines (BACKLOG.md:1573 and
  PROJECT_STATUS.md:620) also apply to EG-01.
- **README refreshed** (PR #305, merged): status date 2026-12-01; last test run
  2266 collected, 2185 passed, 81 skipped at `d90a38b`.
- **Evaluation limitations** added to [EVALUATION_REPORT](EVALUATION_REPORT.md)
  sections 4, 5.2 and 8 and to [EVALUATION_PLAN](EVALUATION_PLAN.md) section 13:
  - release cases duplicate development cases;
  - the retrieval baseline ranks are hand-entered;
  - v1 to v3 have no per-case objective;
  - EVAL-055 is unconfirmed;
  - no B0-versus-grounded comparison exists;
  - the holdout is recorded as non-independent in the
    [fixtures README](../fixtures/benchmark/README.md#holdout-isolation)
    evaluation note.

## HARD-005 accepted, closeouts — 2026-11-30

**Status:** docs only, on branch
`docs/hard-005-acceptance-and-closeouts-2026-11-30`. No code, infra,
workflow, fixture, evidence or `apps/web` file changed. No apply, build, push
or deploy was run from this change. The reads are the owner's, not re-checked
here.

- **HARD-005 ACCEPTED, (c) DEFERRED** (OWNER DECISION 2026-11-30, owner
  amendment). (a), (b), (d), (e) and (f) have dated evidence; "accepted" means
  the amended acceptance was applied, not that every deliverable was done.
  Whether plan summaries were pasted into the (a) and (b) PRs is
  **NOT VERIFIED**. Details: [BACKLOG](BACKLOG.md), HARD-005.
- **ADR-018 and ADR-020:** each now carries a dated pointer to the ADR-021
  correction (90 days, not 30). ADR-019's 30-day line is unchanged.
- **SG-07 register item 10: CLOSED** (owner-read evidence). The "Deploy owner
  app" run #4 log (2026-11-16) shows Next.js 16.4.5. The run is identified by
  date and duration, not by a run number or SHA in the log view. The
  static-export reasoning stays **NOT verified**.
- **Base digest, 2026-11-30:** the tag resolves to the rejected `50ce5712…`;
  no build; the pin stays `00632c00…`.
- **README Limitations:** the /demo copy limitation, the shared API throttle,
  no high availability and password-only owner sign-in. The /demo note is
  also in PORT-003 and PORT-008; the PORT-008 checklist gains the README
  SG-07 and gate-row check and a top-to-bottom read of the SG-07 register.
- **Remaining:** PORT-007, PORT-006, PORT-005, PORT-008; base-digest checks
  2026-12-07 and 2026-12-14; freeze 2026-12-06; release 2026-12-20.
  Post-release candidates: MFA enrolment, and the /demo copy fix.

## HARD-005 (e) and (f) done as records — 2026-11-30

**Status:** docs only, on branch `docs/hard-005-e-f-records-2026-11-30`. No
code, infra, workflow, fixture or evidence file changed. No apply was run, and
no AWS or OpenAI call was made from this change. The reads are the owner's
(2026-11-29, not re-checked here).

- **(e) Cost guardrails:** recorded in [INFRASTRUCTURE](INFRASTRUCTURE.md),
  "Cost guardrails read, 2026-11-29 (HARD-005 e)".
  - `monthly-50-hard` alerts at greater than 80 and 100 percent and has no
    budget actions, so it is an alert, not a hard cap.
  - The OpenAI project limit of 6.00 USD, which is enforced, is the only
    enforced spend cap found.
  - The `monthly-35` notifications, and the OpenAI rate limits and model
    allow-list, are **NOT VERIFIED**.
- **(f) State-version retention:** ADR-021 now carries a dated correction.
  The live value is 90 days, matching the bootstrap default; the 30-day figure
  was a factual error, not a decision change. Old parser-credential values
  stay readable in noncurrent state versions for up to about 90 days after a
  rotation. ADR-018 and ADR-020 still repeat the 30-day figure (outside this
  change).
- **HARD-005:** complete except (c), which is deferred. Still PROPOSED;
  **owner acceptance pending** (the evidence to weigh is listed in
  [BACKLOG](BACKLOG.md), HARD-005).
- **Remaining:**
  - The owner's decision on accepting HARD-005.
  - The `/demo` copy question (A-04).
  - The item 10 deployment read.
  - PORT-005 to PORT-008.
  - The deploy freeze on 2026-12-06, then the release on 2026-12-20.

## HARD-005 (d) done: SG-07 scan evidence archived — 2026-11-30

**Status:** docs and evidence on branch
`docs/hard-005-d-scan-evidence-2026-11-30`. No code, infra, workflow or
fixture file changed, and no AWS call was made from this change. The files
were exported by the owner (owner-run, not re-checked here).

- **Archive:**
  [`docs/evidence/sg-07-scan-2026-11-30/`](evidence/sg-07-scan-2026-11-30/README.md)
  holds four redacted ECR scan-findings files (account ID replaced with
  `<ACCOUNT_ID>`) and one secret-scanning settings capture, with SHA-256
  hashes in its README.
- **Container:** the stored scan-on-push results for the four deployed
  digests each read `COMPLETE`, MEDIUM 2 (CVE-2026-76781, CVE-2026-114406),
  with no HIGH or CRITICAL. This agrees with SG-07 item 2. They are the scans
  stored on 2026-11-07, read on 2026-11-30, not a fresh scan.
- **Secret scanning:** the capture shows Secret Protection enabled and Push
  protection On. Open secret-scanning alerts are **NOT VERIFIED** by it.
- **SG-07:** unchanged, NOT met by the gate's literal text (item 11). The
  register's status text, and the README, now point to the archive.
- **HARD-005:** still PROPOSED. (a), (b) and (d) are done; (c) is deferred.
- **Remaining pre-freeze work:**
  - HARD-005 (e): the budget and OpenAI-limit records.
  - HARD-005 (f): the ADR-021 wording.
  - The `/demo` copy question (A-04).
  - The item 10 deployment read.
  - The deploy freeze on 2026-12-06, then the release on 2026-12-20.

## HARD-005 (b) applied: quarantine delete grant — 2026-11-30

**Status:** docs only, on branch `docs/hard-005-b-applied-2026-11-30`. The
plan, apply and live reads were owner-run (not re-checked here). No code,
infra, workflow, fixture or evidence file changed.

- **Applied (owner-run, 2026-11-30):**
  - **Plan:** a targeted plan on the function role policies showed "0 to add,
    1 to change, 0 to destroy". Only the `api` role policy changed, in place,
    by adding `DeleteQuarantine`.
  - **Apply:** "Apply complete! Resources: 0 added, 1 changed, 0 destroyed."
  - **Live re-read:** one `DeleteQuarantine` statement (`s3:DeleteObject`,
    Allow, the data bucket's `quarantine/*`).
  - **Drift check:** a plain plan afterwards showed "No changes."

  Details: [INFRASTRUCTURE](INFRASTRUCTURE.md), "Quarantine delete grant
  apply, 2026-11-30 (HARD-005 b)".
- **NOT VERIFIED live:** the compensating delete itself was not exercised;
  only the grant is verified. There is no expiry rule, so raw uploads are
  retained indefinitely.
- **HARD-005:** still PROPOSED. (a) and (b) are done; (c) is deferred.
- **Remaining pre-freeze work:**
  - **HARD-005 (d):** archive the ECR scan JSON for the deployed digests and
    a current secret-scanning capture under `docs/evidence/` (owner exports).
  - **HARD-005 (e):** record the budgets and the OpenAI limit in
    INFRASTRUCTURE as dated reads:
    - `monthly-50-hard` alerts at 80 and 100 percent, has two subscribers and
      has no budget actions;
    - the OpenAI project limit is 6.00 USD, enforced, with an alert at 100
      percent;
    - the `monthly-35` notifications are **NOT verified**.
  - **HARD-005 (f):** correct ADR-021 from 30 to 90 days.
  - The `/demo` copy question (A-04).
  - The owner's read of whether the owner app was redeployed after the `next`
    16.4.5 bump (SG-07 item 10).
  - The deploy freeze on 2026-12-06, then the release on 2026-12-20.

## HARD-005 (b) quarantine delete, code change only; (c) deferred — 2026-11-30

**Status:** code and docs on branch `infra/hard-005-b-c-quarantine-mfa`.
**NOT applied:** no `terraform plan` or apply was run, no AWS call was made,
and no image was built or pushed. No application code changed.

- **(b) Quarantine:** the API role gets `s3:DeleteObject` on `quarantine/*`
  only (statement `DeleteQuarantine`), so the compensating delete after a
  failed database insert is no longer denied. A new contract test pins the
  scope.
  - **No expiry rule (OWNER DECISION 2026-11-30):** an old object can still be
    referenced, by a deduplicated re-upload or by a redrive of up to about 14
    days. So raw uploads are retained indefinitely, which is now a known
    limitation.
  - **Cleanup gaps:** only `DocumentIntakeUnavailable` triggers the cleanup in
    `ingestion.py`. Whether other exception types occur there is **NOT
    VERIFIED**.
- **(c) Optional MFA: DEFERRED (OWNER DECISION 2026-11-30); the code is
  reverted.**
  - **Why:** with MFA OPTIONAL, managed login does not prompt enrolment.
    Enrolment needs the Cognito API with an access token carrying
    `aws.cognito.signin.user.admin`, but the web client requests only
    `openid`. How the owner would get such a token is **NOT VERIFIED**, and
    OPTIONAL without an enrolled device changes nothing.
  - **Live read (2026-11-29):** MFA OFF, deletion protection ACTIVE.
  - **New known limitation:** owner sign-in is password-only.
- **HARD-002:** no rerun; infrastructure only (OWNER DECISION 2026-11-29).
- **HARD-005:** still PROPOSED.
- **Next steps:**
  1. Merge.
  2. Run a targeted plan from `main` on the API role policy (one in-place
     change is expected; **NOT verified** until read) and review it in chat.
  3. Apply (owner-run).
  4. Re-read the policy live.
  5. Open the evidence PR.

## HARD-005 (a) applied: ECR keeps 10 images — 2026-11-29

**Status:** docs only, on branch `docs/hard-005-a-applied-2026-11-29`. The
plan, apply and live reads were owner-run (not re-checked here). No code,
infra, workflow, fixture or evidence file changed.

- **Applied (owner-run, 2026-11-29):**
  - **Plan:** a targeted plan from `main` at `d9a8fcd` showed "4 to add, 0 to
    change, 4 to destroy". The four lifecycle policies were replaced, and only
    the description and `countNumber` (5 to 10) differed. The expected "0 to
    add, 4 to change" was wrong.
  - **Apply:** "Apply complete! Resources: 4 added, 0 changed, 4 destroyed."
  - **Live re-read:** all four function repositories keep 10. The `api`
    repository still holds five images, including the deployed one (digest
    prefix f31929c1).
  - **Drift check:** a plain plan afterwards (2026-11-30 local time) showed
    "No changes."

  Details: [INFRASTRUCTURE](INFRASTRUCTURE.md), "ECR retention apply,
  2026-11-29 (HARD-005 a)".
- **No-push rule:** lifted for `api`, `parser`, `general` and `executor`. It
  stays in force for `migrate`, which is unchanged and whose deployment is
  **NOT VERIFIED**. Any deploy of new images to a deployed function still
  requires a HARD-002 rerun before the 2026-12-06 freeze (HARD-002 rerun rule
  of 2026-11-25; SG-07 item 2).
- **HARD-005:** still PROPOSED overall. Deliverable (a) is done.
- **Remaining pre-freeze work:**
  - HARD-005 (b) quarantine and (c) Cognito MFA, as one bundled plan next;
    then (d), (e) and (f).
  - The `/demo` copy question (A-04).
  - The owner's read of whether the owner app was redeployed after the `next`
    16.4.5 bump (SG-07 item 10).
  - The 2026-11-30 base-digest read.
  - The deploy freeze on 2026-12-06, then the release on 2026-12-20.

## HARD-005 (a) ECR retention, code change only — 2026-11-29

**Status:** code and docs on branch `infra/ecr-keep-10-hard-005-a`. **NOT
applied:** no `terraform plan` or apply was run, no AWS call was made, and no
image was built or pushed.

- **Change:** the production root's `data_plane` module call passes
  `ecr_images_to_keep = 10` (the module default is 5), so the deployed image
  and the rollback target stay inside the retained set
  ([BACKLOG](BACKLOG.md), HARD-005 deliverable (a)). Only the lifecycle policy
  of the four function repositories should change. That is **NOT verified**
  until a targeted plan is read.
- **OWNER DECISION (2026-11-29), HARD-002 rerun rule:** the HARD-005 changes
  are infrastructure and documentation only, so they do not trigger the
  2026-11-25 rerun rule. A HARD-005 change that alters a running image or a
  dependency does require the rerun.
- **No-ECR-push rule:** still in force until the apply is done and the policy
  and image list are re-read live.
- **HARD-005:** still PROPOSED, NOT accepted.
- **Next steps:**
  1. Merge.
  2. Run a targeted plan from `main` and review it in chat.
  3. Apply (owner-run).
  4. Re-read the live policy and image list.
  5. Open the evidence PR.

## SG-07 register rule aligned with the gate text, items 2 and 11 decided — 2026-11-29 (later)

**Status:** docs only, on branch `docs/sg-07-decision-2026-11-29`. No code,
infra, workflow, fixture, evidence, test, ADR, THREAT_MODEL or `apps/web`
file changed. No apply, deploy, push or AWS call was made.

- **OWNER DECISIONS (2026-11-29)**, all in
  [INFRASTRUCTURE](INFRASTRUCTURE.md), "SG-07 disposition register":
  1. **Register rule (a change of the register's rule):** Critical and High
     findings block release; Medium and Low findings need a documented
     disposition. This aligns the register with the SG-07 gate text in
     THREAT_MODEL section 14, which is unchanged. The stricter rule (an
     accepted risk blocks release until closed) dated from 2026-10-20, when
     item 2 still carried HIGH findings. It is kept as history, marked
     superseded.
  2. **Item 11** (`zod`, GHSA-mrhx-c7xc-m3w5, high, dev-only under
     `eslint-plugin-react-hooks`) is accepted as dev-only, with no bump.
     - **Reasons:** it is not in the production build or the owner-app
       export, and `npm audit --omit=dev` reports 0. A lockfile bump would
       change `package-lock.json`, which is a HARD-002 rerun trigger.
     - **Revisit:** when `eslint-plugin-react-hooks` allows a fixed `zod`.
     - **What it is:** a High finding **accepted, not resolved**.
  3. **Item 2:** the acceptance of CVE-2026-76781 (`libxml2`) and
     CVE-2026-114406 (`ca-certificates`) on the running 2026-11-07 images
     moves from 2026-12-18 to **2027-01-15**.
     - Weekly checks continue.
     - Any deploy of new images needs a HARD-002 rerun.
     - The package-update fallback stays **NOT decided and NOT verified**.
     - The two Mediums are dispositioned and no longer block release.
  4. **SG-07 status:** "SG-07 is NOT met by the gate's literal text: one
     dev-only High (item 11, zod) is accepted, not resolved. Every other
     finding is dispositioned. The owner accepts this exception and does not
     treat it as blocking the 2026-12-20 release (OWNER DECISION 2026-11-29).
     Container and secret scan evidence is still pending archive (HARD-005
     deliverable (d))."
  5. **Release:** the item 11 exception is the owner's and is not the register
     rule's result. Under the rule, a High finding blocks release.
- **Register rows, also on 2026-11-29:**
  - **Item 6:** closed for the four deployed functions, on item 7's recorded
    text (pypdf 6.21.4, later than 6.21.2, verified in the images, with item 7
    closed).
  - **Item 10:** dispositioned as a Medium, not closed. Whether the owner app
    was redeployed from `main` after the `next` 16.4.5 bump is **NOT
    VERIFIED**.
- **Still UNMET:** SG-02, the SG-03 allowed path, SG-08 and the EVAL-007
  clause. HARD-002 was accepted under the amendment, which means the amended
  acceptance was applied, not that all gates passed.
- **Remaining pre-freeze work:**
  - HARD-005 deliverables (a) to (f); no ECR push before (a) is applied.
  - The `/demo` copy question (A-04, separate web pull request).
  - Weekly base-digest checks on 2026-11-30, 2026-12-07 and 2026-12-14.
  - The deploy freeze on 2026-12-06, then the release on 2026-12-20.

## HARD-005 proposed from the security audit — 2026-11-29

**Status:** docs only, on branch `docs/hard-005-backlog-entry-2026-11-29`. No
code, infra, workflow, fixture, evidence or test file changed. No apply or
deploy was done, and no AWS call was made from this change.

- **HARD-005 PROPOSED, NOT accepted** ([BACKLOG](BACKLOG.md), HARD-005): the
  pre-freeze hardening from the 2026-11-28 security audit. It has six
  deliverables: ECR retention, quarantine cleanup, optional Cognito MFA,
  archived SG-07 scan evidence, cost-guardrail records, and state-version
  retention. The estimate is about 5.5 h. The audit report is kept **outside
  the repository** and is not committed.
- **Sequencing rule (2026-11-29):** **no ECR push** happens before HARD-005
  deliverable (a) is applied. This includes any build from a new base digest
  found at the 2026-11-30 weekly check. Today, the next push to the `api`
  repository would expire the deployed 2026-11-07 image, which is also the
  rollback target (owner's live read, 2026-11-29).
- **SG-07:** the owner decision is still due by 2026-12-04. This change does
  not touch it.
- **`/demo` served (owner's live read, 2026-11-29; not re-checked here):** the
  `/demo` page is served at a `*.vercel.app` address and on the `www`
  subdomain of the owner's domain. The domain name stays out of the repository
  (ADR-022 Decision 4). This confirms audit finding A-04. It supersedes the
  "NOT verified" in the A-04 line of the 2026-11-28 claims-audit entry below,
  which is kept as history.
  - The separate web pull request for A-04 is still pending.
  - Whether Vercel skips docs-only pushes is **NOT VERIFIED**.

## Claims audit fixes (audit lens 1) — 2026-11-28 (later)

**Status:** docs only, on branch `docs/audit-claims-fixes-2026-11-28`. No
code, infra, workflow, fixture, evidence, test or `apps/web/src` file changed,
and no AWS or model call was made. The only network call was the advisory
lookup of `npm audit --omit=dev --audit-level=high` ("found 0
vulnerabilities").

- **Input:** a read-only claims-versus-evidence audit (lens 1). The audit
  report is kept **outside the repository** and is not committed.
- **Fixed:**
  - **A-01:** the README status box is dated 2026-11-28. It records HARD-002 as
    run on 2026-11-20 and accepted on 2026-11-21 under the 2026-11-13
    amendment, and says that "accepted" means the amended acceptance was
    applied, not that all gates passed. The Security table is copied from
    EVALUATION_REPORT section 4. The SG-07 item 2 date is 2026-12-18, with the
    decision due by 2026-12-04. The base-scan paragraph now covers all three
    rejected bases, from the SG-07 register.
  - **A-07:** the README Problem paragraph says "is designed to", and names
    the parts that are not deployed (INFRA-013 retrieval and embeddings,
    INFRA-004 execution, OpenAPI and PDF parsing).
  - **A-03:** the README Evaluation section says that production B1/v1
    (`gpt-5.6-terra`) was never benchmarked, and that no validation or holdout
    case and no EG gate has a result.
  - **A-05 and A-09:** EVALUATION_REPORT section 4 says that no gate result
    was measured against production, and that the tested dependency set
    differs from the deployed images. It notes that the evidence README
    predates the 2026-11-21 acceptance and the 2026-11-27 extension. The
    evidence folder is unchanged.
  - **A-06:** the DEMO_SCENARIO and ARCHITECTURE_DIAGRAMS headers read
    "Accepted" and point to the BACKLOG limits; the draft lines are kept as
    history. "(draft)" is removed from the two README links.
  - **A-08:** `py scripts/tasks.py ci` was run on 2026-11-28 on this branch
    (base `e9f8090` plus these uncommitted docs changes) and exited 0. Pytest
    reported "collected 2248 items" and "2167 passed, 81 skipped, 8 warnings
    in 232.80s". "Manifest check passed: 93 files." and "Documentation
    validation passed." were also printed. The counts equal the README's
    2026-11-14 figure, which is now dated 2026-11-28.
- **Deferred:**
  - **A-02:** the SG-07 release-outcome wording waits for the owner's SG-07
    decision, due by 2026-12-04.
  - **A-04:** the `apps/web` `/demo` page caveats go in a separate web pull
    request. Whether `/demo` is served from any deployed host is **NOT
    verified**.
  - **A-10:** the stale evaluation-plan text is post-release work.
- **HARD-002 rerun rule and web source:** [BACKLOG](BACKLOG.md), HARD-002,
  OWNER DECISION (2026-11-25), requires a rerun before the freeze if
  "application source, dependencies (`pyproject.toml`, `uv.lock`,
  `package-lock.json`) or the running images change". It does not say whether
  `apps/web/src` counts as application source: **NOT verified**. This
  docs-only change touches none of those paths.

## INFRA-005 exception amended, INFRA-005 accepted under the reduced scope — 2026-11-28 (later)

**Status:** docs only, on branch `docs/infra-005-exception-wording-2026-11-28`.
No code, infra, workflow, fixture, evidence or test file changed, and no AWS
call was made.

- **OWNER DECISION (2026-11-28): the local-credential exception is amended**
  ([INFRASTRUCTURE](INFRASTRUCTURE.md), "Local-credential apply exception"; the
  original wording is kept there as history).
  - **End condition:** the exception **stays in force** until a CI-driven
    apply path exists, that is, until the deferred remainder of INFRA-005 (CI
    plan job from a protected environment, least-privilege deploy role, manual
    approval before apply) or a successor item is accepted. That remainder is
    deferred past the 2026-12-20 release. Accepting INFRA-005 under its
    reduced scope does not end the exception.
  - **Scope:** the `infra/bootstrap` and `infra/environments/production`
    roots. The database and compute tiers, among others, were applied under the
    exception by the owner with local credentials; a complete list of every
    apply is **NOT verified**. On ADR-005, the database gate condition is
    recorded as met before the database apply (ADR-020), and the validation
    conditions as unmet; the compute and verification gate status at each
    apply is **NOT verified**.
- **OWNER DECISION (2026-11-28): INFRA-005 ACCEPTED under the reduced scope**
  (the documented exception only; [BACKLOG](BACKLOG.md), INFRA-005). This
  resolves conflicts (a) and (b) of the earlier 2026-11-28 entry, whose OPEN
  status is kept as history. TM-IAM-005 and TM-DATA-007 remain **UNMET**; the
  CI plan job, the protected environment and the deploy role remain deferred.

**SG-07:** **UNMET** and blocking release; the decision is due by 2026-12-04,
before the 2026-12-06 freeze (the item 2 risk acceptance runs until
2026-12-18).

**Open:** PORT-005, PORT-006, PORT-007 and PORT-008 before the 2026-12-20
release; the SG-07 decision by 2026-12-04; weekly base-digest checks on
2026-11-30, 2026-12-07 and 2026-12-14; SG-07 item 11; Dependabot pull requests
#270, #282 and #283 (by hand) and #272 and #273 (after the release); the first
monthly bill and Cognito charge; the deploy freeze on 2026-12-06.

## SKEL-007 accepted, INFRA-005 open, HARD-002 SG-07 date, status title — 2026-11-28

**Status:** docs only, on branch `docs/record-skel-007-infra-005-2026-11-28`.
No code, infra, workflow, fixture, evidence or test file changed, and no AWS
or model call was made.

- **OWNER DECISION (2026-11-28): SKEL-007 ACCEPTED** ([BACKLOG](BACKLOG.md),
  SKEL-007). It was merged to `main` in PR #261 (`d66f741`, 2026-11-13); the
  2026-11-13 "implemented on a branch" notes are corrected without deleting
  them, and the earlier 2026-11-28 "OPEN" line is kept there as history.
  - **Without paid model calls:** the code on `main` (fake model adapter and
    an environment allowlist in the launcher; no secrets in the workflow).
  - **CI:** owner-reported: the `e2e-smoke` check passed on PR #261 / merge
    commit `d66f741`; run number not captured.
  - **Local:** owner-run `py scripts/tasks.py e2e` on 2026-11-28, on `main` at
    `bcaca2877f3e1269b02f3f8bb9142de286449e70` plus the uncommitted docs-only
    changes of this branch: Ruff "All checks passed!", "1 file already
    formatted"; mypy "Success: no issues found in 1 source file"; Playwright
    "ok 1 [chromium] › e2e\project-analysis.spec.ts:7:1 › creates a project
    and saves a fake-model synthetic analysis (1.2s)", "1 passed (8.9s)".
  - **Limits:** `e2e-smoke` is **NOT a required check**, and the test does not
    exercise the environment-based production wiring.
- **INFRA-005: OPEN, NOT accepted;** owner decision pending on the
  exception's end condition and scope wording ([BACKLOG](BACKLOG.md),
  INFRA-005). (a) The exception in [INFRASTRUCTURE](INFRASTRUCTURE.md),
  "Local-credential apply exception", applies "Until INFRA-005 (plan and apply
  path) is accepted", so accepting would end it while owner applies continue.
  (b) Its scope says "no database or compute resource", although both tiers
  were applied under it. TM-IAM-005 and TM-DATA-007 remain **UNMET**; the CI
  plan job, the protected environment and the deploy role stay deferred.
- **HARD-002:** a dated update line notes that the SG-07 result line's
  "accepted until 2026-12-04" predates the 2026-11-27 extension to 2026-12-18.
  Every other `2026-12-04` hit in `docs/` is a dated history entry, already
  carries a 2026-11-27 pointer, or is in the evidence folder; none was edited.
- **Title:** line 1 of this file was double-encoded (`â€”` for an em dash) and
  is restored as UTF-8. The "Next action" footer has a current 2026-11-28
  paragraph; the old one is kept as history.

**SG-07:** **UNMET** and blocking release. The item 2 risk acceptance runs
until 2026-12-18, but the decision is due by 2026-12-04, because a fix found
after the 2026-12-06 freeze cannot be deployed without a freeze exception.

**Dependabot (as stated by the owner on 2026-11-28; not re-checked here):**
#270, #282 and #283 are dev-dependency bumps with failing checks, to be handled
by hand; #272 and #273 (AWS provider 6.73) stay open until after the release.

**Open:** PORT-005, PORT-006, PORT-007 and PORT-008 before the 2026-12-20
release; INFRA-005 (OPEN: owner decision on the exception's end condition and
scope wording); the SG-07 decision by 2026-12-04; weekly base-digest checks on
2026-11-30, 2026-12-07 and 2026-12-14; SG-07 item 11; the first monthly bill
and Cognito charge; the deploy freeze on 2026-12-06.

## Base pin reverted, SG-07 item 2 acceptance extended, PORT-004 accepted — 2026-11-27

**Status:** Dockerfile pin and docs on branch
`build/revert-base-pin-2026-11-27`. No build, push, deploy, AWS or network
call was made here; no code, infra, workflow, fixture or evidence file changed.

- **Scan of the `50ce5712…` base (owner-run, 2026-11-25 to 2026-11-27; not
  re-checked here):** five images built from `main` at `0f9e225`, with certifi
  2026.10.19 and pypdf 6.21.4 in all five, Mako 1.4.3 in `migrate`, and the
  preflight and archived-upload code in `api`. Pushed once (single OCI
  manifests, ECR digest equal to local); scans `COMPLETE` for all five, with
  identical findings by name. **Gone:** CVE-2026-76781 (`libxml2`) and
  CVE-2026-114406 (`ca-certificates`). **Present:** HIGH CVE-2026-95520 and
  CVE-2026-95521 (`rpm`, `rpm-libs`); MEDIUM CVE-2026-119371, -119372,
  -119373, -119375, -119376, -119378 and LOW CVE-2026-119377 (`sqlite-libs`).
  The same list as the rejected `add56ac7…` and `ed82e3ff…` bases: three bases
  in a row. Whether the Lambda runtime uses `rpm`, and whether fixed packages
  exist, is **NOT verified**.
- **Not deployed:** `production.tfvars` still holds the 2026-11-07 digests.
- **Change:** `apps/api/Dockerfile.lambda` pin set back to the 2026-11-09 base
  `sha256:00632c00…`; header comment date 2026-11-27. No test pins the value
  or date.
- **ECR (owner, 2026-11-27, `api` repository only):** six images (2026-10-22,
  2026-11-07 deployed, 2026-11-09, 2026-11-13, 2026-11-16, 2026-11-27); not yet
  pruned. **No further push:** the next one would remove the deployed
  2026-11-07 image and the rollback target.
- **OWNER DECISION (2026-11-27):** the SG-07 item 2 risk acceptance (MEDIUM
  CVE-2026-76781 and CVE-2026-114406 on the running 2026-11-07 images) is
  **extended from 2026-12-04 to 2026-12-18**. Weekly digest checks continue on
  2026-11-30, 2026-12-07 and 2026-12-14; only a fifth digest (not `00632c00…`,
  `add56ac7…`, `ed82e3ff…` or `50ce5712…`) is worth building; any deploy of
  new images needs a HARD-002 evidence rerun; the package-update fallback
  remains **NOT decided and NOT verified**. SG-07 stays **UNMET**, and an
  accepted risk still blocks release until closed. The 2026-12-06 freeze is
  unchanged. Details: [INFRASTRUCTURE](INFRASTRUCTURE.md), SG-07 register
  item 2 and "Refresh the base image digest".
- **OWNER DECISION (2026-11-25), recorded 2026-11-27: PORT-004 ACCEPTED** on
  `docs/DEMO_SCENARIO.md` ([BACKLOG](BACKLOG.md), PORT-004), with limits: the
  basis for "guest cannot mutate or create spend" is the static viewer plus the
  401 without a token, no new test; a second publication and a rollback were
  never exercised live; reset means re-publish (guest) and
  archive-then-new-project (owner app), not a delete command.
- **HARD-002:** the 2026-11-25 rerun clarification applies unchanged.
- Earlier entries below are kept as history.

**Open:** weekly base-digest checks on 2026-11-30, 2026-12-07 and 2026-12-14;
SG-07 item 2, decision date now 2026-12-18; SG-07 item 11; Dependabot pull
requests for after the freeze; PORT-005 to PORT-008; the first monthly bill
and Cognito charge; the deploy freeze on 2026-12-06.

## HARD-002 rerun rule clarified — 2026-11-25

**Status:** docs on branch `docs/hard-002-rerun-rule`. No code, infra,
workflow, fixture, test or evidence file changed.

- **OWNER DECISION (2026-11-25):** the rerun rule and the ECR push rule are
  clarified in [BACKLOG](BACKLOG.md), HARD-002, under the 2026-11-21
  acceptance.
  - A change to application source, dependencies or the running images
    requires a rerun before the 2026-12-06 freeze. A change only to the
    pinned base-image digest does not by itself.
  - Deploying images built on a new base does require a rerun.
  - The ECR push rule of 2026-11-18 is superseded: one push, and deploy only
    if the scan is clean.
- The 2026-11-21 entry below is kept as history and is not edited.

## Lambda base digest refresh — 2026-11-25

**Status:** pin changed on branch `build/base-refresh-2026-11-25`; the new base
is **NOT yet built, scanned or verified**. No build, push, deploy, AWS or
network call was made here.

- **Owner's read (2026-11-25, not re-checked here):** the `3.13-arm64` tag is
  at `sha256:50ce5712…`, a fourth digest: neither the pinned 2026-11-09 base
  (`sha256:00632c00…`) nor the rejected `add56ac7…` and `ed82e3ff…` bases. The
  2026-11-23 weekly check was missed; this read is the next one.
- **Change:** only the `sha256:` value of the `ARG LAMBDA_PYTHON_BASE=` line
  and the header comment date (now 2026-11-25) in `apps/api/Dockerfile.lambda`.
- **SG-07 item 2:** stays **OPEN**; the risk acceptance still runs until
  2026-12-04. Next is the owner's build and scan, with **one ECR push only**,
  then a comparison by CVE name with CVE-2026-76781, CVE-2026-114406, the
  rejected bases' CVE-2026-95520, CVE-2026-95521 and `sqlite-libs` findings,
  and anything new. Deploy only if both old MEDIUM findings are gone and
  nothing HIGH or new appears. Nothing here shows the new base fixes anything.
- **HARD-002:** if the new images are deployed, the evidence must be rerun
  before the 2026-12-06 freeze.

**Open:** SG-07 item 2 and the 2026-11-30 base-digest check; SG-07 item 11;
Dependabot pull requests for after the freeze; PORT-004 to PORT-008; the first
monthly bill and Cognito charge; the deploy freeze on 2026-12-06.

## PORT-004 demo scenario draft — 2026-11-21

**Status:** docs on branch `docs/port-004-demo-scenario`; **NOT accepted**:
owner review pending. No code, infra, workflow, fixture, test or `demo/` file
changed, and no AWS or network call or deploy was made.

- **New doc:** `docs/DEMO_SCENARIO.md`, with every step citing a committed
  doc or source file. It contains:
  - a five-minute guest script on the public guest demo;
  - an optional owner-only segment;
  - prerequisites;
  - a reset checklist, what not to show, known limits and a sources table.
- **Reset:**
  - Guest demo: the documented re-publish procedure.
  - Owner app: archive the demo project and create a new one. Archive is
    one-way, and no delete or unarchive route exists.
  - A second publication and a rollback were never exercised live, and the
    rollback's Cloudflare deletion step is unverified.
- **Stated plainly:**
  - The demo's execution results come from an offline in-process mock, not
    the disabled production executor.
  - The provenance reads "This is not a model result."
- **Owner-reported (2026-11-21):** `demo/fixture/requirements.md`, uploaded
  to an existing project, reached parsed with parser: accepted. Section and
  requirement counts were not observed.
- **Acceptance basis:** "guest cannot mutate or create spend" rests on the
  static viewer and on the API's 401 without a token, not on a new test.
- **Links:** one line added to the README Links section.

## Evaluation report wording corrected after acceptance — 2026-11-21

**Status:** docs on branch `docs/evaluation-report-leftovers`. Wording only,
in `docs/EVALUATION_REPORT.md`; no figure, table, limit or "not recorded"
entry changed.

- **The two stale lines:**
  - The opening now reads "Accepted (PORT-003)" instead of "Draft (PORT-003)".
  - The artifact paragraph now records the owner decision of 2026-11-21: the
    v4 run artifacts stay outside the repository, the report cites their
    recorded SHA-256 hashes, and the artifacts are not committed. It no longer
    says the owner has not decided.
- **Related wording fixed with them:** that paragraph's lead-in ("open owner
  decision" became "owner decision"), the Limitations pointer to "the open
  decision at the top", and "in this draft" at the end of the report.

## PORT-003 accepted — 2026-11-21

**Status:** docs on branch `docs/port-003-acceptance`. No code, infra,
workflow, fixture, test or evaluation file changed, and no AWS or network call
was made.

- **OWNER DECISION (2026-11-21):** PORT-003 is **ACCEPTED**, on
  `docs/EVALUATION_REPORT.md`. The report's status line now says so; nothing
  else in the report changed.
- **Limits:**
  - The v4 run artifacts are outside the repository, so quantitative claims
    about them are linked to recorded SHA-256 hashes, not to openable files.
  - "Accepted" does not mean any evaluation gate passed: EG-02 to EG-09 have
    no recorded result.
  - The results are design-set and not independently validated.
  - The production model (B1/v1, `gpt-5.6-terra`) was never benchmarked.

**Open:**

- SG-07 item 2: OPEN; accepted until 2026-12-04.
  - Base-digest checks on 2026-11-23 and 2026-11-30; only a fourth digest is
    worth building.
  - No ECR push unless a deploy replaces the running set.
- SG-07 item 11: the owner's decision on the dev-only `zod` finding.
- Dependabot pull requests, left for after the freeze.
- PORT-004 to PORT-008; the PORT-005 demo video link is still a
  `TODO(owner)` in the README.
- The Cognito charge, to be rechecked on the first monthly bill.
- The deploy freeze on 2026-12-06.

## PORT-003 evaluation report draft — 2026-11-21

**Status:** docs on branch `docs/port-003-evaluation-report`; **NOT
accepted**: owner review pending. No code, infra, workflow, fixture or test
changed, and no AWS, network or provider call was made.

- **New doc:** `docs/EVALUATION_REPORT.md` covers problem, method, results,
  safety, quality, cost, latency and limitations.
  - Every figure is copied from a committed document and linked to it.
  - The only computed content is the SHA-256 of three committed files
    (`evaluation-cases.v1.yaml`, `evaluation-cases.v2.yaml`,
    `retrieval-baseline.v1.json`); there are no totals, sums or derived
    counts.
- **What it reports:**
  - The three recorded evaluation run sets: the ADR-014 B0 smoke, the ADR-015
    informed smoke and the v4 provider comparison.
  - The HARD-002 gate table and the RAG-005 baseline.
  - Recorded evaluation spend and production cost.
- **Not recorded, and marked so:** evaluation gate results EG-01 to EG-09,
  latency for evaluation and the workflow, cost per workflow, and a monthly
  production total.
- **Artifact-link limit:** the v4 run artifacts are outside the repository.
  The draft cites their committed SHA-256 values as the result artifacts;
  whether that meets PORT-003's acceptance, or the artifacts must be
  committed, is the owner's decision.
- **Links:** one line added to the README Links section.

## HARD-002 accepted under the owner amendment — 2026-11-21

**Status:** docs on branch `docs/hard-002-acceptance`. No code, infra,
workflow, fixture, test or evidence file changed, and no AWS or network call
was made.

- **OWNER DECISION (2026-11-21):** HARD-002 is **ACCEPTED** under the owner
  amendment of 2026-11-13.
  - **Evidence:** `docs/evidence/hard-002-2026-11-20/`, run commit
    `6aca5a1f0016b068b9761bac99c2f4952a6ed314`. The deployed images were built
    from `23c59a88f6f30b54e16acde433ce3caa2830d45e`; the API digest prefix
    f31929c1 was re-confirmed by the owner on 2026-11-20.
  - **Limits:** SG-02, the SG-03 allowed path (SEC-NET-006), SG-07 (item 2
    open), SG-08 and the EVAL-007 clause are reported UNMET. The SG-06
    history, image-layer and log scans are NOT RUN. The harness is a
    fixture-versus-table consistency check, not proof of enforcement.
  - **Meaning:** "accepted" means the amended acceptance was applied, not that
    all gates passed.
  - **Rerun:** the evidence must be rerun if code on `main` or the running
    images change before the 2026-12-06 freeze.

**Open:**

- SG-07 item 2: OPEN; accepted until 2026-12-04.
  - Base-digest checks on 2026-11-23 and 2026-11-30.
  - Only a fourth digest is worth building: not `00632c00…`, `add56ac7…` or
    `ed82e3ff…`.
  - No ECR push unless a deploy replaces the running set.
- SG-07 item 11: the owner's decision on the dev-only `zod` finding.
- Dependabot pull requests, left for after the freeze.
- PORT-003 to PORT-008.
- The Cognito charge, to be rechecked on the first monthly bill.
- The deploy freeze on 2026-12-06.

## HARD-002 final run archived — 2026-11-20

**Status:** evidence on branch `docs/hard-002-evidence`; HARD-002 is **NOT
accepted** (applying the amended acceptance is the owner's decision). No AWS
call, deploy, apply, image build or paid model call was made; the only
network traffic was installing the pinned scanners and the pip-audit and
npm audit advisory lookups.

- **Where:** `docs/evidence/hard-002-2026-11-20/`, with a README that holds
  the commands, tool versions, artifact SHA-256 hashes and the gate table.
- **Commits:** run commit `6aca5a1f0016b068b9761bac99c2f4952a6ed314`. Image
  build commit (owner-stated) `23c59a88f6f30b54e16acde433ce3caa2830d45e`, the
  2026-11-07 image set. Between the two, `apps/api/src` is identical;
  `pyproject.toml`, `uv.lock` and `Dockerfile.lambda` differ.
- **Results:**
  - SG-01, SG-04 and SG-05: tests pass on the run commit (35, 27 and 128,
    with no failures or skips).
  - SG-06: partial (33 tests, db-check 151, 0 canary matches); the history,
    image-layer and log scans are NOT RUN.
  - UNMET: SG-02, the SG-03 allowed path, SG-07 (item 2 open), SG-08 and the
    EVAL-007 clause.
  - Every count matches the 2026-11-14 dry run.
- **Tools:** Node.js 24.21.0 and npm 11.19.0, newer than the pins (24.18.0,
  11.16.0); everything else matches.
- **Archiving notes:** JUnit hostnames are redacted, and local paths are made
  repository-relative. Three JSON files were converted from CRLF to LF.
  `db-check.log` was force-added past the `*.log` ignore rule and keeps its
  raw trailing spaces.

**Open:** the owner's decision on HARD-002 acceptance; SG-07 item 2
(accepted until 2026-12-04; weekly checks 2026-11-23 and 2026-11-30); SG-07
item 11; PORT-005 video; the first monthly bill and Cognito charge; the
deploy freeze on 2026-12-06.

## PORT-001 and PORT-002 accepted; ARCHITECTURE.md supersession note — 2026-11-20

**Status:** docs on branch `docs/architecture-supersession-note`. No code,
infra, workflow, fixture or test changed, and no AWS or network call was
made.

- **OWNER DECISION (2026-11-20):** PORT-001 is **ACCEPTED**, with one limit:
  the demo video link (PORT-005) is still a `TODO(owner)` in the README.
- **OWNER DECISION (2026-11-20):** PORT-002 is **ACCEPTED**, with one limit:
  "matches the deployed system" is verified against committed docs and
  source, not by inspecting the live account. The owner confirmed on GitHub
  that the five Mermaid diagrams render (owner-reported; not re-checked here).
- **`docs/ARCHITECTURE.md`:** a dated 2026-11-20 note under the title block
  points to `docs/ARCHITECTURE_DIAGRAMS.md` for the deployed system and lists
  three superseded points, each checked against the cited ADRs: the section
  12.1 hosting and authorizer nodes (ADR-022, ADR-019 Decision 13), the
  general worker calling OpenAI (ADR-018 keeps the model call in the API
  function), and the parser sending to the general-job queue (ADR-018 option
  A). No heading or earlier text changed.
- **Correction of a date in earlier entries:** the original SG-07 item 2 risk
  acceptance ran to 2026-11-20. The owner replaced that date on 2026-11-09
  with 2026-12-04, so nothing expires today.

**Open:**

- SG-07 item 2: OPEN; accepted until 2026-12-04. Weekly base-digest checks
  on 2026-11-23 and 2026-11-30; only a fourth digest is worth building. No
  further ECR push unless a deploy replaces the running set.
- HARD-002: the final run, planned for 2026-12-01 to 2026-12-04.
- SG-07 item 11: the owner's decision on the dev-only `zod` finding.
- Dependabot: two open Python pull requests and two AWS provider pull
  requests, left for after the freeze (owner-reported; not checked here).
- PORT-005: the demo video.
- The Cognito charge, to be rechecked on the first monthly bill.
- The deploy freeze on 2026-12-06.

## PORT-002 architecture diagrams draft — 2026-11-19

**Status:** docs on branch `docs/port-002-diagrams`; **NOT accepted**: owner
review pending. No code, infra, workflow, fixture or test changed, and no AWS
or network call was made.

- **New doc:** `docs/ARCHITECTURE_DIAGRAMS.md` has five Mermaid diagrams:
  context, deployment, the upload-and-parse sequence (with status polling and
  the deduplicated response), the retrieval pipeline, and the approval and
  execution sequence. Each has a Source line and a Status line. Disabled or
  not-created parts are dashed and labelled: the executor and its queue
  mapping (INFRA-004, SG-08 unmet), indexing and retrieval (INFRA-013),
  Claude in production, the migrate function between runs, and CloudFront.
- **Basis:** derived from committed docs and source on 2026-11-19, not from
  the live accounts. `docs/ARCHITECTURE.md` keeps the planned design and is
  unchanged.
- **Links:** one line in the README Links section; the validator needs no
  registration (the manifest picks up `docs/*.md`).
- **Not checked:** the diagrams were not rendered here; GitHub's Mermaid
  rendering of them is to be confirmed on the pull request.

## Lambda base pin reverted after the 2026-11-16 scan — 2026-11-18

**Status:** pin set back on branch `build/revert-base-pin-2026-11-18`. No
build, push, deploy, AWS or network call was made here; the build and scan
below are owner-run (2026-11-16 to 2026-11-18) and not re-checked here.

- **Build and scan:** the `ed82e3ff…` base (PR #268) was used for all five
  images from `main` at `7b42671ba57c16ce3914c45192bcc86df926d36d`, which also
  includes `next` 16.4.5. Each was pushed once and scanned `COMPLETE` with the
  same findings by name. CVE-2026-76781 (`libxml2`) and CVE-2026-114406
  (`ca-certificates`) are gone, but HIGH CVE-2026-95520 and CVE-2026-95521
  (`rpm`, `rpm-libs`) and six MEDIUM and one LOW `sqlite-libs` findings are
  present: the same list as the rejected `add56ac7…` base. Whether the Lambda
  runtime uses `rpm`, and whether fixed packages exist, is **NOT verified**.
- **Pin:** set back to the 2026-11-09 base (`sha256:00632c00…`); the header
  comment now reads "last refreshed 2026-11-18". Nothing was deployed from
  the `ed82e3ff…` images; `production.tfvars` still holds the 2026-11-07
  digests.
- **ECR push rule:** the `api` repository holds five images (2026-10-22,
  2026-11-07 deployed, 2026-11-09, 2026-11-13, 2026-11-16). One more push
  would prune 2026-10-22 and the next the deployed 2026-11-07 image, so no
  further push unless a deploy replaces the running set.
- **Docs:** `docs/INFRASTRUCTURE.md` (runbook note and SG-07 item 2 update).
- **Conflict markers removed:** three Git conflict-marker lines around the
  two 2026-11-16 entries below were committed by mistake in the `next` 16.4.5
  rebase. They are removed here; no other text in those entries changed.

**Open:**

- SG-07 item 2: OPEN; accepted until 2026-12-04; a clean base is still
  needed; the package-update fallback is NOT decided and NOT verified.
- Monday base-digest checks on 2026-11-23 and 2026-11-30; only a fourth
  digest is worth building.
- HARD-002: the run, planned for 2026-12-01 to 2026-12-04.
- SG-07 item 11: the owner's decision on the dev-only `zod` finding, which
  comes through `eslint-config-next`.
- Upload deduplication UX: a repeat upload of identical content returns
  deduplicated, and the panel keeps showing "Checking its status".
- The Cognito charge, to be rechecked on the first monthly bill.
- The deploy freeze on 2026-12-06.

## Lambda base digest refresh — 2026-11-16

**Status:** pin changed on branch `build/base-refresh-2026-11-16`; the new base
is **NOT yet built, scanned or verified**. No build, push, deploy, AWS or
network call was made here.

- **Owner's read (2026-11-16, not re-checked here):** the weekly Monday check
  found the `3.13-arm64` tag at `sha256:ed82e3ff…`, a third digest: neither
  the pinned 2026-11-09 base (`sha256:00632c00…`) nor the `add56ac7…` base
  that was built, scanned and rejected on 2026-11-13 and never deployed.
- **Change:** only the `sha256:` value of the `ARG LAMBDA_PYTHON_BASE=` line
  and the header comment date (now 2026-11-16) in `apps/api/Dockerfile.lambda`.
- **SG-07 item 2:** stays **OPEN**. Next is the owner's build and scan, then a
  comparison by CVE name with CVE-2026-76781, CVE-2026-114406 and anything
  new; deploy only if both are gone and nothing HIGH or new appears. The risk
  acceptance still runs until 2026-12-04. Nothing here shows the new base
  fixes anything.
- **Docs:** `docs/INFRASTRUCTURE.md` (runbook note and SG-07 item 2 update);
  ADR-022's 2026-11-14 note had an unclosed italic, now closed.
## Next.js 16.4.5 for GHSA-mfr8-8qww-v76h — 2026-11-16

**Status:** lockfile bump on branch `build/next-16.4.5`; **not yet deployed**.
No app code, infra or workflow changed, and no AWS call was made.

- **Finding:** GHSA-mfr8-8qww-v76h (moderate; `next` 16.3.0 to 16.4.4, patched
  in 16.4.5), published 2026-11-16. `main` locked 16.4.2. It surfaced when
  `next build` stopped a local `ci` run with the Next.js upgrade reminder for
  coding agents; no command from that reminder was run.
- **Reading (not verified):** the app has no `'use cache'`, `unstable_cache`
  or root params, and the owner app is a static export with no Next.js
  server, so the export does not exercise the advisory.
- **Change:** `next` is `^16.4.5` in `apps/web/package.json`, locked at
  16.4.5. Only `next`, `@next/env` and the eight `@next/swc-*` packages
  changed in `package-lock.json`. `eslint-config-next` stays at 16.2.11.
- **Audit after the bump:** `npm audit --omit=dev` reports 0. `npm audit`
  still lists dev-only findings: `zod` (high) and `minimatch` with six
  `typescript-eslint` packages (moderate).
- **SG-07 register:** item 10 (this advisory) and item 11 (`zod`, disposition
  proposed, **not decided**) in `docs/INFRASTRUCTURE.md`.

## PORT-001 README draft — 2026-11-14

**Status:** README and docs on branch `docs/port-001-readme`; **NOT
accepted**: owner review pending. No code, infra, workflow, fixture or test
changed, and no AWS or network call was made.

- **README:** rewritten for a reviewer: a dated status box (what is live, what
  is disabled on purpose, the evaluation limit, SG-07 item 2, HARD-002 not run,
  SG-08 unmet), then Problem, Demo, Architecture, Setup (local), Evaluation,
  Security, Limitations, Costs and Links. Each claim links to a committed doc;
  costs are the recorded estimates and the 2026-11-01 to 11-12 Cost Explorer
  reading, with no monthly total.
- **Preserved:** no validator pins README headings. The validator checks its
  manifest hash, that its relative links resolve, and an obsolete-claims
  pattern list; no other doc links to a README anchor. The guest demo URL was
  already in the committed README. The earlier local-setup detail (IAM
  boundaries, PostgreSQL and migrations, the manifest hook) is no longer in
  the README.
- **Update (2026-11-14, later):** that detail, with the Claude provider setup,
  moved to `docs/LOCAL_DEVELOPMENT.md`, copied from the old README and linked
  from the README's Setup (local) and Links sections. Two statements are
  marked "(updated 2026-11-14)": the later-work list no longer names project
  repositories or an owner publication workflow, and the pgvector digest is
  referenced in `compose.yaml` instead of repeated. PORT-001 stays NOT
  accepted.

**TODO(owner) items in the README:** The demo video link (PORT-005).

**Open:** PORT-001 acceptance (owner); HARD-002 run (2026-12-01 to
2026-12-04); SG-07 item 2 (accepted until 2026-12-04); the deploy freeze on
2026-12-06.

## Form fields get an id and a name — 2026-11-14

**Status:** web code, tests and docs on branch `web/form-field-ids`; **NOT
deployed**. Deploying is the owner-run owner-app deploy workflow. No API,
Lambda, infra, workflow or Dockerfile change, and no AWS call was made. No
visible text, behaviour, request payload or CSP changed, and no dependency was
added.

- **Notice:** the owner identified the browser console's notices on 2026-11-13
  in the DevTools Issues panel as "form field element should have an id or
  name", listing 14 resources.
- **Fields:** `apps/web/src` has 16 `<input>`/`<textarea>` fields and no
  `<select>`. With a project open, 15 render at once; the approval comment
  appears only after a plan preview. The 14-versus-16 difference was not
  investigated; the owner chose to fix all 16.
- **Fix:** each component that renders fields calls `useId()` once. Each field
  gets ``id={`${fieldId}-<name>`}`` and a kebab-case `name` (for example
  `project-name`, `synthetic-text`, `document-file`). The existing wrapping
  `<label>` elements still name the fields; no `htmlFor` was added. Every form
  calls `preventDefault()` and builds its request from state, so the names do
  not reach any payload. No `autoComplete` was added (no credential fields).
- **Tests:** `apps/api/tests/test_web_form_fields.py` adds 19 tests: the field
  count (16), one per field (a `useId()`-based id whose suffix equals a
  kebab-case name, no `autoComplete`), unique names, and a `useId()`
  declaration in each file. All but the count test fail on the previous source.
  The Playwright smoke test still finds its fields by label and passes.

**Open:**

- Deploying the fix, then re-reading the DevTools Issues panel.
- SG-07 item 2: OPEN; accepted until 2026-12-04; Monday base-digest checks on
  2026-11-16, 2026-11-23 and 2026-11-30.
- HARD-002: the run, planned for 2026-12-01 to 2026-12-04.
- SKEL-007: whether `e2e-smoke` becomes a required check (owner decision).
- The Cognito charge, to be rechecked on the first monthly bill.
- The deploy freeze on 2026-12-06.

## Lambda base pin reverted after the 2026-11-13 scan — 2026-11-13

**Status:** On branch `build/revert-base-pin-2026-11-13`; Dockerfile pin and
docs only. No build, push, AWS or network call was made here; the build and
scan below are owner-run and were not re-checked. Nothing is deployed, and
nothing is marked met.

- **Scan of the newer base (owner-run, 2026-11-13):** after PR #263, five
  images were built from `main` at `150f00f5b8f14f65197b3999a241f38d7cd5e297`,
  verified inside, pushed once and scanned (`COMPLETE`, the same findings by
  name in all five). CVE-2026-76781 (`libxml2`) and CVE-2026-114406
  (`ca-certificates`) are gone. New: HIGH CVE-2026-95520 and CVE-2026-95521
  (`rpm`, `rpm-libs`); six MEDIUM and one LOW on `sqlite-libs` (listed in SG-07
  item 2). The owner did not read the new CVEs; whether the Lambda runtime uses
  `rpm`, and whether fixed packages exist, is NOT verified.
- **Pin:** set back to the 2026-11-09 base (`sha256:00632c00…`), because the
  newer base scanned worse. Only the `sha256:` value changed; the header
  comment already read "last refreshed 2026-11-13".
- **Tests:** the digest test checks only the format, and no test pins the
  comment, so no test changed.
- **Not deployed:** `production.tfvars` still holds the 2026-11-07 digests. The
  push rotated the oldest image out of each repository (ECR keeps five); the
  owner states the deployed 2026-11-07 images remain, and a check is pending.

**Open:**

- SG-07 item 2: OPEN; accepted until 2026-12-04 (unchanged); a clean base is
  still needed. The package-update fallback is NOT decided and NOT verified.
- Monday base-digest checks: 2026-11-16, 2026-11-23 and 2026-11-30.
- HARD-002: the run, planned for 2026-12-01 to 2026-12-04.
- SKEL-007: whether `e2e-smoke` becomes a required check (owner decision).
- The browser console's informational notices on the owner app, believed to be
  the form-field id/name notice, not yet read (ADR-022).
- The Cognito charge, to be rechecked on the first monthly bill.
- The deploy freeze on 2026-12-06.

See INFRASTRUCTURE.md, "Refresh the base image digest" and the SG-07 register.

## Lambda base image digest refreshed in the Dockerfile — 2026-11-13

**Status:** On branch `build/base-refresh-2026-11-13`; **not built, scanned,
verified or deployed.** No build, push, AWS or network call was made. Nothing is
marked met, and nothing here shows that the refresh fixes any finding.

- **Pin:** the owner's registry read on 2026-11-13 showed the `3.13-arm64` tag at
  a newer digest than the one pinned on 2026-11-09. Only the `sha256:` value of
  the `ARG LAMBDA_PYTHON_BASE=` line and the refresh date in the Dockerfile
  header comment changed; both digests are in the runbook note.
- **Tests:** the digest test checks only the format, not the value, and no test
  pins the comment, so no test changed.
- **SG-07 item 2:** the owner's weekly check on 2026-11-13, earlier than the
  Monday schedule, found this newer base. The item stays OPEN until the images
  are rebuilt on it and the scan findings are compared by CVE name with
  CVE-2026-76781 (`libxml2`) and CVE-2026-114406 (`ca-certificates`). The images
  are deployed only if both are gone. The risk acceptance still runs until
  2026-12-04.

See INFRASTRUCTURE.md, "Refresh the base image digest" and the SG-07 register.

## SKEL-007 Playwright smoke test — 2026-11-13

**Status:** test code, a new CI workflow and docs, on a branch. **NOT
accepted**: the owner decides. The new `e2e-smoke` job is **NOT a required
check**. No application behaviour, infra, Dockerfile or pinned workflow
changed. No AWS call and no model call was made; the only network traffic was
package and browser installation.

- **Test:** `apps/web/e2e/project-analysis.spec.ts` uses Chromium and
  `@playwright/test` 1.65.0, pinned exactly as an `apps/web` devDependency. It
  creates a project with a synthetic name, runs and saves a synthetic analysis,
  and asserts that the saved run shows `e2e-fake-model · E2E-FAKE/v1 · 7 tokens`.
  It uses role and label locators and Playwright's auto-waiting, with no sleeps.
- **Servers:** `apps/web/playwright.config.ts` starts both servers on dedicated
  ports and never reuses a running server:
  - `apps/web/e2e/api_launcher.py` on 127.0.0.1:8131;
  - `next dev` on localhost:3131, forwarding `/api` to the launcher, with
    Cognito disabled.
- **Launcher:** `apps/web/e2e/api_launcher.py` is test-only. It calls `create_app(...)`
  with local-bypass auth, SQLite in a temporary folder, and a fixed fake model
  adapter. It refuses to start without `AI_QA_COPILOT_E2E=1`. Before importing
  the app, it reduces its environment to an operating-system allowlist, so it
  never reads model keys, `DATABASE_URL` or AWS settings.
- **Limits:** this smoke test does not exercise the environment-based
  production wiring. The provenance it asserts comes from the launcher's fake.
  The stock local API cannot run this flow without PostgreSQL and a provider
  key.
- **Run locally:** `py scripts/tasks.py e2e`, which installs Chromium and runs
  the test. It is not part of `ci`.
- **CI:** `.github/workflows/e2e-smoke.yml`:
  - runs on ubuntu-24.04, with the same action SHAs as the existing jobs;
  - `contents: read`, no secrets, `timeout-minutes: 15`;
  - uploads the report only on failure.

  The `upload-artifact` SHA is the one the evaluation workflows use; the
  repository does not record its release tag.
- **Deploy correction:** the parse_failed hint entry below says "NOT
  deployed". The owner-app deploy workflow (run #2, on commit 2d2b237)
  deployed it. The hint was seen live on the rejected sample file and was
  absent on parsed files.

**Open:**

- SKEL-007 acceptance: owner decision, and whether `e2e-smoke` becomes a
  required check.
- HARD-002: runs last, against the final deployed revision.
- SG-07 item 2: accepted until 2026-12-04, with Monday checks on 2026-11-16,
  2026-11-23 and 2026-11-30.
- The Cognito charge, to be rechecked on the first monthly bill.
- INFRA-006 follow-up: the missing `s3:DeleteObject` grant.
- The deploy freeze on 2026-12-06.

## parse_failed hint and accepted Markdown format — 2026-11-13

**Status:** web code, docs and tests on a branch; **NOT deployed**. Deploying
is the owner-run owner-app deploy workflow. No AWS or network call was made.
The parser rules and `fixtures/sample-requirements.md` are unchanged (owner
decision 2026-11-12).

- **Hint:** the document status panel adds one plain-text line under a
  document whose status is `parse_failed` with parser stage `rejected`:
  "Likely reason: No requirement lines were found. Use lines like -
  REQ-ORDER-001: text. See the accepted format in the docs." It is worded as a
  likely reason, because the API returns no parser rejection reason
  (`rejection_code` is set only for upload-time rejections) and other failures
  can also end as `parse_failed`.
- **Docs:** a new INFRASTRUCTURE.md section, "Accepted Markdown requirement
  format", quotes the parser's two rules. It explains that heading-form
  requirements are not recognized, so the sample fixture parses to zero
  requirements, and states the 2 MiB effective cap. The parser finding links
  to it and stays OPEN.
- **Tests:** three static tests were added in `test_web_upload_panel.py`.
- **Runbook:** the HARD-004 runbook now notes that step (c) matches the
  restore the owner ran.

**Open:**

- Deploying the hint: owner-run owner-app deploy workflow.
- HARD-002: runs last, against the final deployed revision.
- SKEL-007: not started.
- SG-07 item 2: accepted until 2026-12-04, with Monday checks on 2026-11-16,
  2026-11-23 and 2026-11-30.
- The Cognito charge, to be rechecked on the first monthly bill.
- INFRA-006 follow-up: the missing `s3:DeleteObject` grant.
- The deploy freeze on 2026-12-06.

## Restore and rollback exercised; HARD-003, INFRA-003 and HARD-004 accepted — 2026-11-12

**Status:** Docs only, on a branch. These are **owner decisions on owner-run
evidence**; no step was re-run here and no AWS or network call was made.

- **HARD-003: ACCEPTED.** The test alarm's ALARM and OK emails were received,
  and a 60-request burst returned 52 × 200 and 8 × 429. Gaps:
  - the `4xx` alarm's email path was not exercised;
  - the token-bucket behavior is not verified;
  - the KMS key cost (about 1 USD a month) is an unverified estimate;
  - the second budget's subscribers were not checked.
- **Restore exercise (2026-11-12 evening):**
  - A temporary `-restore-test` copy was restored from the newest automated
    snapshot (05:34 UTC), with private, Single-AZ, IAM-authentication and
    deletion-protection settings.
  - It reached `available` in about 10 minutes: 17.10, 20 GiB, encrypted.
  - It was then deleted. Production was not modified.
  - Data integrity and the restored copy's master-secret behavior were not
    checked.
  - It cost about 20 minutes of a db.t4g.micro (an estimate).
- **INFRA-003: ACCEPTED**, with the limit that data integrity was not checked.
  ADR-020 estimates 13.98 USD per month; Cost Explorer showed RDS at 5.32 USD
  for 2026-11-01 to 2026-11-12.
- **Image rollback (parser only):** forward to the never-deployed 2026-11-09
  image and back to 2026-11-07. Each plan was 0/1/0 (`image_uri` only), each
  apply took about 20 s and ended `Active` / `Successful`, and an upload reached
  `parsed` each time. In PowerShell the target had to be the whole function
  set.
- **HARD-004: ACCEPTED** on that evidence. Limits: no data-integrity check, and
  only the parser was rolled back.
- **Runbook:** INFRASTRUCTURE.md, "Restore and rollback procedures (HARD-004),
  2026-11-12".

**Open:**

- HARD-002: runs last, against the final deployed revision.
- SKEL-007: not started.
- The web hint for `parse_failed`: not done.
- SG-07 item 2: accepted until 2026-12-04, with Monday checks on 2026-11-16,
  2026-11-23 and 2026-11-30.
- The Cognito charge, to be rechecked on the first monthly bill.
- INFRA-006 follow-up: the missing `s3:DeleteObject` grant.
- The deploy freeze on 2026-12-06.

See BACKLOG.md and INFRASTRUCTURE.md for each item.

## HARD-003 applied; test alarm and quota rejection observed — 2026-11-12

**Status:** Docs only, on a branch. Recorded from the owner's report; no step
was re-run here and no AWS or network call was made. HARD-003 is **not marked
Accepted**: that is the owner's decision.

- **Apply (owner-run, evening of 2026-11-12):** the plan showed 8 to add, 2 to
  change and 0 to destroy, with nothing outside the alarm path. The apply had
  the same counts.
- **Subscription:** `PendingConfirmation`, then confirmed by the owner. A test
  alarm fired while it was unconfirmed delivered nothing, as expected.
- **Test alarm:** `set-alarm-state` on the API Lambda `Errors` alarm.
  - Emails arrived for ALARM (03:23:16 UTC on 2026-11-13) and OK (03:24:24
    UTC), and the alarm history shows "Successfully executed action".
  - This verifies that CloudWatch publishes to the topic encrypted with the
    customer managed key under `aws:SourceAccount`.
  - OK came about a minute later because no datapoints arrived
    (`notBreaching`), not after a full 5-minute period.
- **Quota rejection:** 60 simultaneous health requests returned 52 × 200 and
  8 × 429, with no 5xx. The token-bucket behavior is NOT verified.
- **Not exercised:** the `4xx` alarm (threshold 10, so not reached by 8) and its
  email path. This is optional.
- **Cost:** the KMS key's monthly cost is still an unverified estimate.

**Open:**

- The HARD-003 acceptance decision (owner).
- HARD-004 and the INFRA-003 restore test: not done.
- HARD-002: runs last.
- SKEL-007: not started.
- The web hint for `parse_failed`: not done.
- SG-07 item 2: accepted until 2026-12-04, with Monday checks on 2026-11-16,
  2026-11-23 and 2026-11-30.
- The Cognito charge, to be rechecked on the first monthly bill.
- The deploy freeze on 2026-12-06.

See INFRASTRUCTURE.md, "Apply and observations, 2026-11-12 (owner-run)".

## HARD-003 notification path and alarms in Terraform — 2026-11-12

**Status:** code on a branch; **not planned or applied**, and no AWS call was
made. HARD-003 stays **NOT Accepted**.

- **New module `alarm_notifications`:**
  - a customer managed KMS key (rotation on, 7-day deletion window, alias);
  - an SNS topic encrypted with that key, which only CloudWatch in this account
    may publish to;
  - one email subscription from the new sensitive root variable `alarm_email`.
    It has no default; the example tfvars uses the placeholder
    `alerts@example.invalid`.

  The AWS managed key `alias/aws/sns` cannot serve CloudWatch alarms, per the
  SNS Developer Guide read on 2026-11-12. Whether the email arrives is **NOT
  verified**. The key costs about 1 USD per month, an unverified estimate.
- **Alarms:** the two RDS alarms gain alarm and OK actions; their names,
  metrics and thresholds are unchanged. Three new alarms cover the API: Lambda
  `Errors` >= 1, Lambda `Throttles` >= 1, and HTTP API `4xx` >= 10 per 5
  minutes. HTTP APIs publish no throttle metric, so `4xx` stands in for
  throttling.
- **Checks:** Checkov passes with no new skip. One contract test was added in
  `test_infra_contracts.py`.
- **Owner-read today:**
  - Two budgets exist outside Terraform.
  - The RDS alarms had zero actions.
  - Costs from 2026-11-01 to 2026-11-12 total 10.40 USD including tax (RDS
    5.32). Cognito shows 0, but Cost Explorer lags.
  - Bills and Cost Explorer now load for the owner's IAM user. This supersedes
    "not enabled yet" in the entry below on that point; which setting caused it
    is not recorded.

**Open:**

- HARD-003 owner steps: targeted plan and apply, confirm the subscription, a
  test alarm email, an observed 429.
- The cause of the VPC cost line is not verified.
- The Cognito charge is to be checked on the first monthly bill.
- The other open items in the entry below are unchanged.

See INFRASTRUCTURE.md, "HARD-003 alarms, 2026-11-12".

## Deferred items, HARD-002 amended acceptance and the parser plan — 2026-11-12

**Status:** Docs only, on a branch. These are **owner decisions of 2026-11-12**
and owner-read evidence; no step was re-run here and no AWS or network call was
made.

- **INFRA-004: recorded exception, NOT Accepted.** Deferred past the 2026-12-06
  freeze and not built; the executor stays disabled in production and SG-08
  stays disclosed as unmet.
- **INFRA-013 and INFRA-014: recorded exceptions, NOT Accepted.** Deferred past
  the freeze: production retrieval and indexing, and asynchronous Claude, are
  outside the minimum live demo, and ADR-018 excludes them from production.
- **OBS-003: still Deferred**, confirmed by the owner for the reasons already
  recorded.
- **HARD-002: owner-amended acceptance recorded.** The matrix runs against the
  final deployed revision for every gate the live demo exposes; SG-08 and the
  live-execution parts are reported as unmet; PORT-003 states the limitation;
  the evidence is the existing scorer, validator and scanner outputs. HARD-002
  is **NOT yet run**.
- **INFRA-006 gap (a) CLOSED.** CloudWatch `DatabaseConnections` one-minute
  maximums, read by the owner, were 0 from 15:32 to 17:19 (UTC-05:00) on
  2026-11-12, including the 14 minutes after an upload at 17:05 that reached
  `parsed`. Limit: a sampled gauge, so connections shorter than the sampling
  interval are not visible. The cap and `s3:DeleteObject` gaps stay open.
- **Parser finding: still OPEN, with a plan.** The parser rules and the
  hash-pinned sample fixture are not changed before the freeze. A web-only hint
  for Markdown files that end as `parse_failed` and a docs section on the
  accepted format are planned and **NOT done**; heading-form requirements and a
  clearer API rejection reason are post-freeze design work.
- The owner-app runbook's "neither is marked Accepted" sentence now carries a
  dated note that it predates the 2026-11-09 acceptance.

**Open:**

- SG-07 item 2: accepted until 2026-12-04, with Monday checks on 2026-11-16,
  2026-11-23 and 2026-11-30.
- HARD-003, HARD-004 and the INFRA-003 restore test: not done.
- HARD-002: runs last.
- SKEL-007 (P1, a local fake-model Playwright test): not started.
- PORT items: after the freeze.
- The Cognito charge check.
- The root billing setting: owner-reported as not enabled yet.
- The deploy freeze on 2026-12-06.

See BACKLOG.md and INFRASTRUCTURE.md for each item.

## INFRA-006, 007, 009, 011 and HARD-001 accepted; remaining plans — 2026-11-12

**Status:** Docs only, on a branch. These are **owner decisions on the recorded
evidence**; no step was re-run here and no AWS or network call was made. The
Terraform and scanner facts below come from a read-only look at the repository
on 2026-11-12.

- **INFRA-006: ACCEPTED.** The owner API, upload and status routes were evidenced
  live. Two gaps stay open:
  - The idle pooled connection was never measured.
  - Terraform does not set `DOCUMENT_UPLOAD_MAX_BYTES`, so the 3 MiB
    recommendation is not applied. The application's 10 MiB maximum and the
    2 MiB Markdown/text limit apply.

  Open follow-up: the API role has no `s3:DeleteObject` for orphan cleanup.
- **INFRA-007: ACCEPTED.** The API and parser handlers ran live. The general
  handler is a no-op until INFRA-013, and the executor is disabled and has never
  run. The parser wake-up is on, and the general wake-up is not set.
- **INFRA-009: ACCEPTED.** Four rounds of arm64 images were built and pushed (digests
  private). The emulator start was shown only for the parser, the executor has
  never run in Lambda, and the general worker has never received a message.
- **INFRA-011: ACCEPTED.** The first publication is live and verified, and tests
  cover refusing unsanitized input and never overwriting. A second publication
  has never been observed live.
- **HARD-001: ACCEPTED.** All five categories have a configured scanner:
  - secret: GitHub secret scanning;
  - SAST: Bandit;
  - dependency: pip-audit, npm audit and Dependabot;
  - container: ECR scan on push;
  - IaC: Checkov.

  The SG-07 register records triage and the blocking rule. Limitations:
  container scanning is not in CI, SAST is Bandit only, and secret scanning
  evidence dates from 2026-07-21.
- **INFRA-003: still NOT Accepted.** Connectivity, migration and the estimate
  are evidenced; the backup/restore test (shared with HARD-004) remains.
- **HARD-002, HARD-003, HARD-004:** notes only, no status change.
  - HARD-002 runs last and needs an owner-amended acceptance.
  - HARD-003 has the throttle as its quota control, but the alarm and budget
    are not done and billing access is blocked.
  - HARD-004 is the restore test plus an image rollback demonstration.

**Open:**

- SG-07 item 2: two MEDIUM findings accepted until 2026-12-04, with Monday
  checks on 2026-11-16, 2026-11-23 and 2026-11-30.
- INFRA-006 gaps: the idle pooled connection, `DOCUMENT_UPLOAD_MAX_BYTES` not
  set, and the missing `s3:DeleteObject` orphan-cleanup grant.
- INFRA-003 and HARD-004: the restore test and the image rollback demonstration.
- HARD-003: the test alarm, the quota-rejection demonstration, the budget, and
  billing access.
- HARD-002: the final matrix run, and the owner's amended acceptance.
- The Dependabot/uv finding, the Markdown parser/sample finding and the Cognito
  charge check.
- The deploy freeze on 2026-12-06.

See BACKLOG.md for each item.

## Findings, Mako closure and Dependabot limits recorded — 2026-11-12

**Status:** Docs only, on a branch. Recorded from the owner's report of
2026-11-12; no step was re-run here and no AWS or network call was made.

- **SG-07 item 8 (Mako, alert #124): CLOSED.** The lock bump is merged (PR #247).
  `security-scans` passed on `main` at `ca54170` and `c7fff6b` (read by the
  owner from the public GitHub check-runs API). The alert is shown Closed, and
  Mako 1.4.3 is verified inside the `migrate` image built on 2026-11-09. That
  image is not deployed, and no deployed function ever contained Mako.
- **SG-07 item 9 (`minimatch`, alert #126):** the dismissal was made in GitHub on
  2026-11-12, with the reason recorded on 2026-11-09.
- **New finding (OPEN): Dependabot cannot maintain the Python lock.**
  - On PRs #230, #235, #250, #251 and #252, `uv sync --locked` fails in CI, and
    Dependabot does not support the pinned uv 0.11.16. Those updates were
    applied by hand (PR #253) and the PRs closed.
  - Its `github-actions` updates to `docs-validation.yml` need a manual manifest
    regeneration and a hash update.
  - Three options are recorded, none decided: raise the pinned uv, stop
    Dependabot on the Python lock, or drop `docs-validation.yml` from the
    pinned-hash test. To be decided after the 2026-12-06 freeze.
- **Note:** pytest 9.2.0 shows a `PytestRemovedIn10Warning` from anyio's plugin;
  it will become a failure under pytest 10, and it is not a defect in this
  repository.
- **Billing access:** the owner's IAM user cannot read Cost Explorer or Bills,
  because the root user's "IAM user and role access to Billing information"
  setting is off. Plan, not done: turn it on in early December and read the
  first bill's Cognito line.
- **BACKLOG.md:** a dated line marks the INFRA-010 stages header and the stage 6
  note's "neither is marked Accepted" as predating the 2026-11-09 acceptance.
- **HANDOFF-core.md:** not changed. It is a dated snapshot report (inspected
  2026-10-02, describing `main` at `488c989`), not a standalone version table;
  its other rows are just as old.

**Open:**

- SG-07 item 2: the two MEDIUM findings are accepted until 2026-12-04, with
  Monday checks on 2026-11-16, 2026-11-23 and 2026-11-30.
- The Dependabot/uv finding.
- The Markdown parser/sample finding.
- The Cognito prefix-domain charge check (early December).
- The deploy freeze on 2026-12-06.

See INFRASTRUCTURE.md: the SG-07 disposition register, "Dependabot and the Python
lock, 2026-11-12", and the owner-app runbook's billing-access note.

## Five Python dev-tool bumps applied by hand — 2026-11-12

**Status:** On branch `chore/dev-tool-bumps-2026-11`; not merged. No AWS call
was made.

- **Why by hand:** the Dependabot PRs' `uv.lock` failed `uv sync --locked` under
  the pinned uv 0.11.16 ("The lockfile at uv.lock needs to be updated, but
  --locked was provided"). The pins in the root `pyproject.toml` were updated
  and the lock regenerated with `uv lock` (uv 0.11.16).
- **Versions:** ruff 0.15.22 to 0.17.4 (#250), mypy 2.3.0 to 2.4.1 (#235),
  types-pyyaml 6.0.12.20260518 to 6.0.12.20261103 (#251), pytest 9.1.1 to 9.2.0
  (#252), and alembic 1.19.0 to 1.20.1 in both the `dev` and `migrate` groups
  (#230). The only other lock changes are two direct dependencies of mypy:
  `ast-serialize` 0.6.0 to 0.13.1 and `librt` 0.13.0 to 0.16.0. No dependency
  was added or removed, and `mako` stays at 1.4.3.
- **Checks:** ruff and mypy report no new findings, so no source file changed;
  ci passes. `py scripts/tasks.py db-check` was **not run**: Docker was not
  available on the workstation, so alembic 1.20.1 is not checked against a
  real database here. CI's `db-check` job runs it.
- **Images:** besides the local `scripts/tasks.py` migration and `db-check`
  tasks (`dev` group), alembic is used only by the `migrate` image
  (`lambda_migrate.py`), and the migration runner is off. The `migrate` image built on 2026-11-09
  carries alembic 1.19.0; 1.20.1 reaches an image only at the next rebuild. No
  SG-07 item changes: none of these packages has a recorded finding.

## SG-07 dispositions, INFRA-010 and INFRA-002 accepted — 2026-11-09

**Status:** Docs only, on a branch. Recorded from the owner's report of
2026-11-09; no step was re-run here and no AWS or network call was made. The
acceptances and dispositions are **owner decisions on the recorded evidence**.

- **SG-07 item 2:** the six HIGH CVEs of the 2026-10-22 triage are absent from
  the scans of the 2026-11-07 images, so the HIGH part is cleared. Two MEDIUM
  findings remain: CVE-2026-76781 (`libxml2`) and CVE-2026-114406
  (`ca-certificates`). The base pinned on 2026-11-09 (PR #248) was built from
  `main` at `c7fff6b`, pushed and scanned. All five images list the same two
  findings, so that base does not carry the Amazon Linux fixes. The images are
  **not deployed**. Owner decision: the two MEDIUMs are risk-accepted until
  2026-12-04, replacing the 2026-11-20 deadline, with base-digest checks every
  Monday. This does **not** close SG-07.
- **SG-07 item 7:** closed for the four deployed functions. pypdf 6.21.4 is
  verified in the 2026-11-07 and 2026-11-09 images, and `security-scans` passed
  on `main` (owner-reported).
- **SG-07 item 8 (Mako, alert #124):** merged (PR #247), and Mako 1.4.3 is
  verified inside the `migrate` image built on 2026-11-09, which is not
  deployed. Still OPEN.
- **SG-07 item 9 (new; `minimatch`, alert #126):** a dev-only lint dependency.
  The owner dismissed it in GitHub as "risk is tolerable"; it is marked
  dismissed, revisit.
- **INFRA-010:** ACCEPTED by the owner, with the evidence mapped to its
  acceptance text in BACKLOG.md. One gap: any Cognito prefix-domain charge is
  not confirmed.
- **INFRA-002:** ACCEPTED by the owner. The owner workflow over HTTPS (M2) and
  the guest read-only demo are met. SG-08 remains disclosed as unmet, and
  execution stays disabled.
- **ADR-022:**
  - The token-scope item records the second Cloudflare account (created
    2026-11-06), the Pages project and the scoped CI token; it stays PARTIALLY
    RESOLVED.
  - The CSP row records the deployed hash-based policy and no console
    violations on the pages exercised; it is not verified on every page.

**Open:**

- SG-07 item 2: the two MEDIUMs, accepted to 2026-12-04, with Monday checks on
  2026-11-16, 2026-11-23 and 2026-11-30.
- SG-07 item 8: `security-scans` on `main` after the merge, and the GitHub alert
  shown closed; neither is confirmed.
- The Markdown parser/sample finding.
- Dependabot PRs #230, #231, #234, #235 and #236: all have failing checks, cause
  not yet identified.
- The Cognito prefix-domain charge: check the first monthly bill (early
  December).
- The deploy freeze on 2026-12-06.

See INFRASTRUCTURE.md, the SG-07 disposition register, and BACKLOG.md, INFRA-010
and INFRA-002.

## Lambda base image digest refreshed in the Dockerfile — 2026-11-09

**Status:** On branch `build/base-refresh-2026-11-09`; **not built, scanned,
verified or deployed.** No build, push, AWS or network call was made. Nothing is
marked met, and nothing here shows that the refresh fixes any finding.

- **Pin:** the owner's registry read on 2026-11-09 showed the `3.13-arm64` tag at
  a newer digest than the one pinned on 2026-11-07. Only the `sha256:` value of
  the `ARG LAMBDA_PYTHON_BASE=` line and the refresh date in the Dockerfile
  header comment changed; both digests are in the runbook note.
- **Tests:** the digest test checks only the format, not the value, and no test
  pins the comment, so no test changed.
- **SG-07 item 2 (owner-run, 2026-11-09):** the ECR scan of the 2026-11-07 images
  (`api`, `parser`, `general`, `executor`) shows MEDIUM 2 each, with no HIGH or
  CRITICAL; none of the six HIGH CVEs of the 2026-10-22 triage remains. The two
  findings are CVE-2026-76781 (`libxml2`, fix ALAS2023-2026-3341) and
  CVE-2026-114406 (`ca-certificates`, fix ALAS2023-2026-3337). The new base may
  carry both fixes; that is not verified.

**Open:** SG-07 item 2 stays OPEN until the images are rebuilt on the new base
and the scan findings are compared by CVE name. The owner's risk acceptance
runs until 2026-11-20.

See INFRASTRUCTURE.md, "Refresh the base image digest" and the SG-07 register.

## Mako bumped to 1.4.3 for Dependabot alert #124 — 2026-11-09

**Status:** On branch `chore/mako-1-4-2`; **not merged, built or deployed.** No
AWS call was made.

- **Alert:** GitHub Dependabot alert #124, `mako` <= 1.4.1, a Windows-only path
  traversal through a drive-letter URI in `TemplateLookup`, severity Moderate,
  patched in 1.4.2 (summary read from the alert, 2026-11-09).
- **Change:** `uv.lock` moves Mako from 1.4.1 to 1.4.3, the latest release (owner
  choice), with `uv lock --upgrade-package mako` (uv 0.11.16). Only `mako`
  changes in the lock; no `pyproject.toml` pin was needed, and `alembic`'s
  constraint allows it.
- **Exposure:** Mako comes in only through `alembic` (the `migrate` and `dev`
  groups), so only the `migrate` image carries it. The migration runner is off
  (`migration_enabled = false`), and the Lambdas run Linux.
- **pip-audit:** run as CI's `security-scans` job runs it, it reported no known
  vulnerabilities before and after. That job audits the runtime set, which does
  not include Mako; an audit of the `migrate` group export also flagged nothing.

**Open:** SG-07 item 8, owner disposition pending, no acceptance recorded. The
bump reaches an image only at the next `migrate` rebuild.

## Rebuild, owner-app verification and findings recorded — 2026-11-09

**Status:** Docs only, on a branch. Recorded from the owner's report of
2026-11-07 to 2026-11-09; no step was re-run here and no AWS, Cloudflare or
network call was made. INFRA-010 and INFRA-002 are **not** marked Accepted:
acceptance is the owner's decision.

**Rebuild:** five images were built from `main` at `23c59a8` on the base pinned
on 2026-11-07, with pypdf 6.21.4 and certifi 2026.10.19 verified inside all five.
They were pushed, and a targeted apply reported 0 added, 4 changed, 1 destroyed:
four image updates and the removed `OPTIONS` route. The four functions read back
Active and Successful on the pushed digests, and a follow-up plan showed no
changes. The live preflight now returns 204, with the allowed-origin header once
for the allowed origin and none for another; `/health` returns 200 and
`/projects` 401 without a token.

**Owner app (M2 evidence):**

- Hosted UI sign-in over HTTPS worked, and the token exchange returned 200.
- Only an access-token key and an expiry key were in `sessionStorage`.
- Project create (201), upload (202), document status and a synthetic analysis
  (about 90 tokens) worked from the owner-app origin.
- Direct Upload and the CSP from `_headers` are verified.
- The cross-account custom domain is Active with SSL.

**Docs updated:**

- SG-07 item 7 records the rebuild, but stays open because a `security-scans` pass
  on `main` after the 6.21.4 merge is not recorded. Items 3, 4 and 6 point to it.
- The ADR-022 CORS item is closed for the interaction question.
- The token-scope item gains its two sources, and a Cognito prefix reserved-word
  item is added.
- The runbook has corrections found in the 2026-11 run.
- The Dockerfile header comment now gives the 2026-11-07 refresh date; the pin is
  unchanged.

**Not verified:** `sessionStorage` after sign-out; the 3 s polling spacing and the
5 requests per second throttle under real polling; the Cognito prefix-domain
charge; CSP on pages not exercised; the ECR scan results for `general` and
`executor`; the Hosted UI version.

**Open:**

- SG-07 item 2: no by-name comparison against the six HIGH CVEs; the risk
  acceptance runs until 2026-11-20.
- The parser finding: `fixtures/sample-requirements.md` yields 0 Markdown
  requirements and is rejected as `PARSER_EVIDENCE_INVALID`.
- The two MEDIUM scan findings, not yet named.
- The 2 moderate GitHub vulnerabilities, not yet identified.

See INFRASTRUCTURE.md, "Rebuild and owner-app verification, 2026-11-07 to
2026-11-09 (owner-run)".

## Lambda base image digest refreshed in the Dockerfile — 2026-11-07

**Status:** On branch `build/base-refresh-2026-11-07`; **not built, scanned,
verified or deployed.** No build, push, AWS or network call was made. Nothing is
marked met.

The owner's registry read on 2026-11-07 showed `public.ecr.aws/lambda/python:3.13-arm64`
resolving to
`sha256:d2f137e6fe7085cf5ee22c4b618c2f34d05860a4587e44f1be8076dfc0ed8af4`. Only
the `sha256:` value on the `ARG LAMBDA_PYTHON_BASE=` line of
`apps/api/Dockerfile.lambda` changed, from
`sha256:02f57ee32abc4b34f77d30b9f00555d37eaa2fd6b8b10c2d3e6b79542255ac06`
(refreshed 2026-10-22). No test pins the digest value; the existing test checks
only its form. Nothing here shows that the new base fixes any finding.

SG-07 item 2 stays OPEN until the images are rebuilt and the ECR scan findings are
compared by CVE name against the six HIGH CVEs in the 2026-10-22 triage. The next
rebuild and apply would also carry the 204 preflight change, the archived-project
upload refusal and the pypdf 6.21.4 bump, all already on `main` and not deployed.

Next action: owner review and merge, then the rebuild, scan comparison and apply.

## Document uploads to archived projects refused — 2026-11-07

**Status:** On a branch; **NOT deployed.** No AWS call was made. Nothing is
marked met.

`POST /projects/{project_id}/documents` now refuses an archived project with 409
and `{"detail":{"code":"PROJECT_ARCHIVED","message":"Project is archived","retryable":false}}`,
the same shape as the other upload rejections, with the `X-Correlation-ID`
header. The check runs after authorization and the project lookup, so a non-owner
still gets 403 and an unknown project 404, and before the request body is read.
A refused upload creates no intake row, document, parser job, storage write or
wake-up, and its audit trail is the same as any other rejected upload's. A new
helper, `_require_project_accepting_uploads`, does the lookup for this route
only; `_require_project` and its other callers are unchanged. No other route
refuses archived projects, and the document list and status routes are
unchanged.

Verified by tests against the app only. The fix takes effect only after the
Lambda images are rebuilt and applied, together with the 204 preflight change and
the pypdf 6.21.4 bump already on `main`.

Possible later web change: the owner app has no 409 mapping for uploads, so it
shows its generic "The upload failed. Try again." message for this refusal.

## HTTP API preflight: 204 from the API, OPTIONS route removed — 2026-11-07

**Status:** Code on a branch. **The app-level 204 is a HYPOTHESIS, NOT deployed
and NOT verified.** No AWS call was made. Nothing is marked met.

The `OPTIONS /{proxy+}` route was applied by the owner and **failed live**:
`OPTIONS /projects` still returned 405 with `allow: POST` from FastAPI, and the
request reached the Lambda. API Gateway does add the configured CORS headers to
that response for the allowed origin and none for another origin, so the missing
piece appears to be a 2xx status.

The API now answers a preflight, exactly method `OPTIONS` with an
`Access-Control-Request-Method` header, with 204 and no body, before routing and
authentication. It keeps `X-Correlation-ID` and sets no `Access-Control-*` header.
Any other `OPTIONS` request still gets 405, and other methods are unchanged, with
401 without a token. `aws_apigatewayv2_route.preflight` and its `CKV_AWS_309` skip
are removed. `tfplan` is added to `.gitignore`.

This takes effect only after the next image rebuild and apply, and removing the
route is a destroy of one route on apply. Tests ran against the app and a
simulated Lambda event, not the live API. The cause of the one 500 seen on
`/projects` on 2026-11-06 is not recorded, and this change does not address it.
The retest commands are in INFRASTRUCTURE.md, "HTTP API preflight: route experiment
failed, app-level 204 hypothesized, 2026-11-07".

Next action: owner review and merge, then an image rebuild, apply and the retest.

## HTTP API preflight: hypothesized OPTIONS route — 2026-11-06

**Status:** Terraform code on a branch. **The route is a HYPOTHESIZED fix, NOT
applied and NOT verified.** No AWS call was made. Nothing is marked met.

The owner's live checks on 2026-11-06, after the stage 2 apply, showed `OPTIONS`
on `/health` and `/projects` returning a non-2xx (405 from FastAPI on `/health`,
500 once on `/projects`), with the request reaching the Lambda function. This
contradicts the stage 2 claim that API Gateway answers preflight itself.

`aws_apigatewayv2_route.preflight` adds `OPTIONS /{proxy+}` with no authorization
and the same integration as `$default`, with one new inline `CKV_AWS_309` skip
because browser preflight requests carry no token. The `$default` route and the
CORS block are unchanged. The route may still pass `OPTIONS` to FastAPI, and it
does not match a preflight to the bare path `/`.

Fallback: if the route does not work, handle `OPTIONS` in the application in the
next image rebuild and remove this route. See INFRASTRUCTURE.md, "HTTP API
preflight: live finding and hypothesized route, 2026-11-06".

Next action: owner review and merge, then a targeted apply and a repeat of the
live checks.

## INFRA-010 stage 6a: owner-app deploy workflow, ADR-022 amendment and runbook — 2026-11-06

**Status:** On a branch. **Nothing is deployed and nothing is applied, and no
secrets, Cloudflare account or GitHub environment for it exist yet.** No AWS,
Cloudflare or GitHub-settings call was made and Terraform is unchanged. Nothing
is marked met. Stage 6b is owner-run and has not started.

`.github/workflows/deploy-owner-app.yml` deploys the owner app, never the guest
demo. It runs only by manual dispatch and deploys only from `main`; a run from
another ref prints why and does nothing. It waits on the owner-created
`owner-app-deploy` environment. It validates the build variables with the
`next.config.ts` rules, builds with the npm script so the CSP is written, and
refuses output with no `_headers` or `index.html`, or with `unsafe-inline`. The
two Cloudflare secrets reach only the deploy step. The workflow has never run;
actions were pinned from `application-ci.yml` and, for `wrangler-action` and
Wrangler, from the owner's brief, and those two pins were not re-checked here.

ADR-022 now records the owner decisions of 2026-11-05: a separate Cloudflare
account for the owner app, the address `app.<owner-domain>`, and the split of
stage 6. The token-scope item is PARTIALLY RESOLVED. The runbook is in
INFRASTRUCTURE.md, "Owner-app deployment runbook (INFRA-010 stage 6b, owner-run)".

Verified locally only: the workflow parses as YAML, its contract tests pass, and
its validation and output-check scripts behaved as intended when extracted and
run on placeholder values. Unverified until stage 6b: the Wrangler action on
Pages, Direct Upload, `_headers` serving by Cloudflare, CORS live, the Hosted UI
default style, the 5 requests per second throttle under polling, and the
prefix-domain charge.

Next action: owner review and merge; then the runbook, step by step.

## INFRA-010 stage 5: upload form and document-status panel — 2026-11-05

**Status:** Code on a branch; **not deployed.** **Never run against the real
API**, and sign-in has still never run against real Cognito. No AWS or Cloudflare
call and no Terraform or `apps/api/src` change. Nothing is marked met.

When signed in, or with auth disabled in development, a selected project now
shows an upload form and a document list; both call the API through `apiFetch`.
The form takes `.md` and `.txt` only and checks extension, name and size in the
browser. The size limit is 2 MiB, the server's per-type limit for those types,
which is below its 10 MiB maximum. These checks are for convenience; the server
decides. Error messages come only from the status code and known rejection codes.
The list renders server values as text, newest first.

The list polls one request at a time: right after an upload or on opening a
project, then every 3 seconds while any document is `quarantined`,
`parser_queued` or `parsing` (`DocumentStatus` in `document_status.py`), up to 3
minutes. A 429, a 5xx or a network error doubles the delay up to 30 seconds, and
a success returns it to 3 seconds. Polling pauses while the page is hidden and
stops on sign-out, a 401, project change or unmount.

**Measured worst case, not against the live throttle:** a simulated-timer run gave
60 requests in 180 seconds, 0.333 per second with a minimum gap of 3,000 ms,
against the shared limit of 5 per second. An upload adds one POST and an immediate
list request, and the rate is per open page.

Checked locally with placeholder values only, on the built export in one
Chromium-based browser behind the generated CSP, with a same-origin mock API, a
fabricated token and the API host rewritten to the mock in the page. Upload was
accepted and polling stopped on `parsed`. Three 429 responses gave gaps of 6, 12
and 24 seconds, then 3 again. A hidden page sent no request. Sign-out and a 401
each stopped polling. Oversized, non-text and non-ASCII-named files were refused
with no request sent, an HTML-like filename rendered as text, and there were no
CSP violations. Not verified: the real API, CORS, the live throttle, whether a
gateway 429 is readable by the browser (either way it backs off), and Cloudflare
Pages serving the header.

The CSP generator now also fails above 100 header rules. The limits of 2000
characters per line and 100 rules are **VERIFIED**: stated in the Cloudflare Pages
"Headers" docs (<https://developers.cloudflare.com/pages/configuration/headers/>),
checked 2026-11-05 by the owner. The stage 5 line is 1,443 characters.

Next action: owner review and merge; then stage 6 (deploy workflow, apply and the
M2 acceptance run).

## INFRA-010 stage 4: Hosted UI sign-in, PKCE and token handling — 2026-11-05

**Status:** Code on a branch; **not deployed.** **The sign-in flow has never
been run against a real Cognito domain.** No AWS or Cloudflare call and no
Terraform change. Nothing is marked met.

`apps/web/src/lib/auth/` holds small modules using WebCrypto only, with no new
npm package: PKCE S256, state, the authorize and logout URLs, the code exchange,
a UX-only read of the JWT `exp` claim, and `sessionStorage` handling. Only the
access token and its expiry are kept; the verifier and state are removed as soon
as a callback reads them. Cognito may still return other tokens in the exchange
response; the code reads `access_token` and drops the rest. The callback and
logout URLs are the site root, as in the Terraform example values. All 16 API
calls now go through `apiFetch` (`apps/web/src/lib/api-fetch.ts`), which adds the
bearer token only for the configured API base and, on a 401 or an expired token,
clears it and returns to the sign-in prompt, with no retry and no refresh.

An export build fails unless `NEXT_PUBLIC_COGNITO_DOMAIN`,
`NEXT_PUBLIC_COGNITO_CLIENT_ID`, `NEXT_PUBLIC_AUTH_REDIRECT_URI` and
`NEXT_PUBLIC_AUTH_LOGOUT_URI` are valid. Demo-mode builds and the development
server do not check them; without them auth is disabled and no header is sent.
`python scripts/tasks.py ci` builds with `.invalid` placeholders. The export
build also writes a hash-based CSP to `out/_headers`, with no `'unsafe-inline'`;
see the ADR-022 open items for the policy and what was verified.

Checked locally with placeholder values only: unit-style runs of the real modules
in Node with a mocked `fetch`, including the RFC 7636 Appendix B vector, and the
built export in one Chromium-based browser behind the generated header, where the
CSP blocked three negative controls. In that browser a successful sign-in was not
run; the signed-in page was reached with a fabricated token in storage, and the
401 path used a mocked response. Not verified: Cognito accepting these requests,
the real API accepting the token, CORS, and Cloudflare Pages serving the header.

Next action: owner review and merge; then stage 5 (upload form and status panel).

## INFRA-010 stage 3: static export and build-time API base URL — 2026-11-05

**Status:** Code on a branch; **not deployed.** No AWS or Cloudflare call and
no Terraform change. Nothing is marked met.

`apps/web/next.config.ts` now selects its configuration by Next phase. A
production build uses `output: "export"` with no rewrite or redirect, and fails
unless `NEXT_PUBLIC_API_BASE_URL` is set, starts with `https://` and has no
trailing slash (rejected, not normalized). The development server keeps the
`/api/:path*` rewrite to `API_BASE_URL`, which no build reads.
`PUBLIC_DEMO_MODE=true` keeps its temporary redirect from `/` to `/demo` and
does not export. Every `fetch` in `apps/web/src/app` goes through
`apiUrl()` (`apps/web/src/lib/api-url.ts`), which replaces the `/api` prefix
with the base URL when one is set; methods, bodies, headers and response
handling are unchanged. Sign-in and tokens remain stage 4; polling and upload
remain stage 5.

`python scripts/tasks.py ci` now runs the web build with the placeholder
`https://api.example.invalid`, set for that command only, and the
`application-ci` `quality` job reaches it through that target. Local builds
showed: export mode wrote `out/` including `index.html` and `demo.html`, demo
mode wrote no `out/`, and an unset, `http://` or trailing-slash value failed
with the error above. The step has not yet run on GitHub, so the ADR-022 open
item stays OPEN. A local `ci` run now leaves a regenerated
`apps/web/next-env.d.ts` to revert.

The public Vercel showcase page (`/demo` and `PUBLIC_DEMO_MODE`, PR #232) is
already merged to `main`. The `docs-validation` runner pin to `ubuntu-24.04`
(PR #233) is also already merged.

Next action: owner review and merge; then stage 4 (Hosted UI sign-in).

## pypdf bumped to 6.21.4 for seven pip-audit advisories — 2026-11-05

**Status:** On branch `chore/pypdf-6-21-4`; not merged. Nothing deployed
changes.

The application-CI `security-scans` job failed on `pip-audit --strict`:
`pypdf` 6.21.2 has seven new advisories, each a denial of service through a
crafted PDF (long runtimes, large memory use or an infinite loop); four are
fixed in 6.21.3 and three in 6.21.4. The failure comes from the `main`
lockfile, not from the INFRA-010 stage 3 branch where it was seen.
`apps/api/pyproject.toml` and `uv.lock` move to pypdf 6.21.4; no other package
changes. Recorded as SG-07 item 7 in INFRASTRUCTURE.md, open with owner
disposition pending.

Next action: owner review and merge, then rerun `security-scans` on the open
pull requests.

## pypdf bumped to 6.21.2 for three pip-audit advisories — 2026-10-24

**Status:** On branch `chore/pypdf-6-21-2`; not merged. Nothing deployed
changes.

The application-CI `security-scans` job failed on `pip-audit --strict`:
`pypdf` 6.21.1 has GHSA-6c7f-9265-g8fw, GHSA-jr96-gvgh-j3r4 and
GHSA-gmh7-3g9r-mjh5, each a crafted-PDF long-runtime issue fixed in 6.21.2.
The failure comes from new advisories against the `main` lockfile, not from
the INFRA-010 stage 2 change. `apps/api/pyproject.toml` and `uv.lock` move to
pypdf 6.21.2; no other package changes. Recorded as SG-07 item 6 in
INFRASTRUCTURE.md, open with owner disposition pending. The deployed images
still contain pypdf 6.21.1 until the next rebuild.

Next action: owner review and merge, then rerun `security-scans` on the open
pull requests.

## INFRA-010 stage 2: HTTP API CORS and Cognito OAuth (Terraform code) — 2026-10-23

**Status:** Code on a branch; **not planned, not applied.** No AWS or
Cloudflare call. Nothing is marked met.

`infra/modules/compute_api` and the production root gain HTTP API CORS for
the owner web origins (`DELETE`, `GET`, `POST`; `authorization`,
`content-type`, `x-upload-filename` allowed; `x-correlation-id` exposed; no
credentials), a Cognito prefix domain with managed login (version 2) and a
default managed-login style for the web client, the authorization code flow
with the `openid` scope and HTTPS callback and logout URLs on the existing
public client (SRP, refresh-token and token settings unchanged), and
`user_pool_tier = "ESSENTIALS"` pinned to match the deployed pool (owner
read-only check, 2026-10-23). Four new required variables (`web_origins`,
`cognito_domain_prefix`, `cognito_callback_urls`, `cognito_logout_urls`) are
validated in the module; their values belong in the private tfvars.

Finding: a Terraform-created app client has no managed-login style, and
managed login is not available to it until one exists, so the module creates
one. Uncertain until apply: the page shown before a style exists, and the
API's acceptance of `use_cognito_provided_values` alone.

Checks: `terraform validate` passed; Checkov 381 passed, 0 failed, 63 skipped
(unchanged); six new contract tests in `test_infra_contracts.py`. ADR-022 open
items updated (pool tier read; CORS documentation read; prefix-domain charge
and Pages versus Workers still OPEN).

Next action: owner review and merge; the plan and apply are stage 6.

## ADR-022: owner-app frontend host (docs only) — 2026-10-23

**Status:** Owner decisions of 2026-10-23, recorded in documentation only. No
code, Terraform, package, AWS or Cloudflare change.

[ADR-022](adr/ADR-022-owner-app-frontend-host.md) (Accepted) decides the
INFRA-010 host: a separate Cloudflare Pages project on the Free plan serving
the static export of `apps/web`; Cognito Hosted UI with authorization code and
PKCE on a prefix domain (no custom Cognito domain, which needs CloudFront and
an ACM certificate in us-east-1); the access token in `sessionStorage` and no
refresh token in the browser; a subdomain of the owner's domain through a
Pages CNAME (the `pages.dev` address stays reachable unless redirected); and a
CI deploy for the owner app only from a protected GitHub environment, which
amends ADR-019 Decision 13 for that app. Amplify Hosting, an S3 website
endpoint and serving from the API Lambda are not chosen. Sources read
2026-10-23 are cited in the ADR.

Dated notes added to ADR-017, ADR-018 and ADR-019; INFRA-010 gets a
correction and a six-stage list (this is stage 1; nothing is met); stale
statements corrected with dated notes in BACKLOG (M2 address, the INFRA-011
dependency on INFRA-010), INFRASTRUCTURE.md (the `compute_api` CloudFront
description, the `demo_cdn_enabled` dependency line, two open-host lines) and
ARCHITECTURE 12.1 and 12.4. Open: the pool tier and managed-login availability,
the prefix-domain charge, whether a Cloudflare token can be limited to one
project, the domain's registrar and cost, Pages versus Workers, HTTP API CORS
behavior, the throttle against polling, and the unbuilt export.

Next action: owner review and merge; INFRA-010 stage 2 (Terraform, plan only).

## INFRA-012 and INFRA-008 accepted; INFRA-002 status rewritten (docs only) — 2026-10-22

**Status:** Owner decisions of 2026-10-22, recorded in documentation only.

- **INFRA-012: Accepted.** Migrated to head and read back (2026-10-17 and
  2026-10-19 runs); the application role connects from a function
  (2026-10-20). The failed-run criterion is covered by tests only
  (`test_lambda_migrate.py`, `test_lambda_migrate_postgres.py`); no failed
  run was staged in production.
- **INFRA-008: Accepted**, with four open follow-ups: `verify-full` from the
  general function (waits for INFRA-013), the OpenAI call (a live call), the
  ADR-020 `FreeableMemory` alarm threshold (still OPEN, needs new readings),
  and what a Lambda timeout does to an open transaction (a live test).
- **INFRA-002: NOT Accepted.** Met: the API over HTTPS with an owner token,
  uploads parsed end to end, and the guest read-only demo over HTTPS on
  Cloudflare Pages (ADR-019 Decision 13), a deliberate deviation from the
  CloudFront plan. Not met: the owner workflow in a browser over HTTPS
  (M2), which depends on INFRA-010.

Stale lines corrected with dated notes in BACKLOG and INFRASTRUCTURE.md (the
parser login, the parser queue grant, the OpenAI key, the RDS master-secret
keys, the two buckets, `compute_api`, and the "no HTTPS host" statements); the
migrate image digest in the INFRA-012 history is replaced by a role
description. ADR-018 Validation gets a dated note pointing to the recorded
evidence.

Next action: owner review and merge; INFRA-010 for the remaining INFRA-002
criterion.

## Next.js bumped to 16.4.2 for a critical npm advisory — 2026-10-22

**Status:** **Closed 2026-10-22 (SG-07 item 5):** the bump merged to `main` on 2026-10-22, and `security-scans` on `main` passed (owner-reported from the Actions run, 2026-10-22).
Nothing deployed contains Next.js.

On 2026-10-22 the application-CI `security-scans` job failed on
`npm audit --omit=dev --audit-level=high`. Re-run against the `main`
lockfile, the audit printed package `next`, range `16.0.0 - 16.4.0`,
severity critical, with exactly two advisories, each `>=16.0.0 <=16.4.0`:
GHSA-2464-fhr4-w9xw (critical, remote code execution in the Image
Optimization API with SVG files) and GHSA-p3m5-59mp-jv5r (high, denial of
service in the App Router through Server Actions). The public release notes
were not read here, so whether they list more advisories than the audit
printed is to be checked against the Next.js advisory. No public reports of
exploitation as of 2026-10-15, according to a news report.

`main` locked `next` 16.3.8 before the bump. The first fixed release is 16.4.1; the bump
moves the lockfile to 16.4.2 (owner choice, the latest 16.x patch), which
adds no security fixes according to a third-party report (reported by a
third party; verify against the Next.js advisory). `apps/web/package.json`
declares `^16.4.2`, and only `next` and its `@next/*` packages change in the
lockfile; `eslint-config-next` stays at 16.2.11. The web build passes and the
production audit reports 0 vulnerabilities.

Exposure evidence only: the owner web app is not deployed (INFRA-010), and
the guest demo is not a Next.js app. The advisories require Cache Components
with `use cache`, SVG processing through the image optimizer or `next/og`, or
a Server Action. A grep of `apps/web` finds none of `use cache`, `use server`,
`cacheComponents`, `dangerouslyAllowSVG`, `next/og`, `ImageResponse` or
`<Image`; the only `next/image` match is the generated type reference in
`apps/web/next-env.d.ts:2`. Recorded as SG-07 register item 5 in
INFRASTRUCTURE.md; its close condition (the bump merged to `main` and
`security-scans` passing there) is met, so it is closed on 2026-10-22.

Next action: update open branches from `main` so `security-scans` passes
on them. SG-07 item 2 stays open (risk accepted until 2026-11-20).

## SG-07 item 2 triaged; risk accepted until 2026-11-20 — 2026-10-22

**Status:** Owner decision, recorded in documentation only. SG-07 is **not**
closed: an accepted risk is still unresolved and blocks release until closed.

The ECR scan of the image built from `e1d3692` (same counts on all five)
lists HIGH 12 rows = 6 CVEs and MEDIUM 20 rows = 13 CVEs, in the base OS
packages (OpenSSL, curl, rpm, pcre2, libxml2). The HIGH set is identical on
the old and new images, so the 2026-10-22 base refresh changed none of them.
Amazon Linux 2023 has published fixes for 12 of the CVEs (ALAS2023-2026-3204,
-3128 and -3125); 7 are Pending Fix (the pcre2 CVE and six libxml2 CVEs). The
deployed base still has the unfixed versions. AWS's Lambda Python page does
not say how often base images are updated or whether updating OS packages in
a Lambda image is supported. A grep finds no XML or document library in the
Python dependencies or source. The owner's exposure reasoning is recorded as
"owner-accepted reasoning, not tested"; whether any process loads libpcre2 or
libxml2 is an open check.

**Disposition:** risk accepted by the owner until 2026-11-20 (option 1: take
the next AWS base refresh; no Dockerfile package updates for now).

Dated entries: weekly base-digest checks on 2026-10-29, 2026-11-05,
2026-11-12 and 2026-11-19 (re-scan after any digest change); a proposed
checkpoint on 2026-11-13 (if unchanged, evaluate a package-update layer on a
branch); the owner decision on 2026-11-20. The release freeze is December 6.

Next action: owner review and merge; the 2026-10-29 base-digest check.

## Five-image rebuild done; SG-07 items 1, 3 and 4 closed — 2026-10-22

**Status:** Owner-run on 2026-10-22 UTC; recorded in documentation only.
INFRA-009 stays **not Accepted** until the owner records acceptance. SG-07 is
**not** closed: item 2 is open.

- **Build:** five images (`api`, `parser`, `general`, `executor`, `migrate`)
  from `main` at `e1d3692` (PR #221) with the new base pin, on Docker Desktop
  (amd64 engine, QEMU); `api` 126.6 s, `migrate` 97.3 s, the other three
  reused the `api` layers.
- **In-image checks before the push, all five:** certifi 2026.10.19, pypdf
  6.21.1, `PARSER_OUTCOME_EVENT` = `parser.outcome`.
- **Push:** immutable tags (the commit SHA), single OCI manifests, each ECR
  digest equal to the local digest; digests kept in the owner's private notes.
  The Windows credential-helper failure recurred; the fallback worked with the
  `.docker\contexts` folder copied too, and the temporary folders were removed
  after `docker logout`.
- **Scan on push** (`COMPLETE`, all five): HIGH 12, MEDIUM 20, LOW 5,
  UNDEFINED 1 each, identical counts to the `109a4e0` images; finding names
  were not compared.
- **Apply:** 4 in-place updates (`image_uri` of the four functions, and
  `DEMO_BUCKET_NAME` removed from the API environment); 0 added, 4 changed, 0
  destroyed; no changes on a follow-up plan; all four `Active`/`Successful`.
  The migration runner is not deployed (`migration_enabled = false`), so the
  migrate image is pushed but unused until the runner is on.
- **Upload test:** `202`; one parser line `event=parser.outcome
  outcome=accepted reason=none sections=2 requirements=2 exc_type=none` with a
  clean `START`/`END`; `REPORT` Duration 2323.60 ms, Billed 4792 ms, Max
  Memory 197 MB of 512 MB, Init 2467.82 ms (a single reading). The `202` also
  confirms the post-apply status check of the `PublishDemoRevision` removal.
- **SG-07:** items 1, 3 and 4 closed for the four deployed functions; item 2
  open (refresh applied, counts unchanged; HIGH findings still need triage
  and a documented disposition).

Next action: owner review and merge; then SG-07 item 2 triage, the next
weekly base-digest check, parser and general memory under load, and the
general worker's first message.

## Five-image rebuild prepared; demo-bucket grant removal applied — 2026-10-22

**Status:** Branch `build/base-refresh-rebuild-prep` prepares the rebuild;
nothing is built, pushed or applied from it. SG-07 is **not** closed.

- **Base refresh required.** The owner's anonymous registry read on
  2026-10-22 showed the `3.13-arm64` tag at
  `sha256:02f57ee32abc4b34f77d30b9f00555d37eaa2fd6b8b10c2d3e6b79542255ac06`
  instead of the pinned
  `sha256:beebf5d3bf90deef2a7620801edc811b7922163023358c8471fc4d92409e873f`.
  The branch changes only the `sha256:` value in `Dockerfile.lambda`.
- **Unused variable dropped.** `DEMO_BUCKET_NAME` (no API code reads it) is
  removed from the API function's environment, with the compute module input
  and the root argument; a contract test pins its absence.
- **Verified read-only:** `uv.lock` on `main` pins certifi 2026.10.19 and
  pypdf 6.21.1 (PRs #204, #212 and #214 merged), and the `parser.outcome` log
  line is on `main` (PR #206). All five images are affected by the base pin.
- **SG-07 register:** items 1 to 4 now say the rebuild is prepared; the stale
  "not merged" pypdf wording is corrected; every item stays open until the
  images are built, scanned and verified.
- **Owner apply, 2026-10-22 UTC:** the API role's `PublishDemoRevision` grant
  is removed in the live environment (targeted apply, 0 added, 1 changed, 0
  destroyed; a follow-up targeted plan showed no changes). Post-apply status
  check: pending owner confirmation.

Next action: owner review and merge; then the owner rebuild checklist in
INFRASTRUCTURE.md ("Combined five-image rebuild, 2026-10-22").

## API role's demo-bucket write grant removed in code — 2026-10-22

**Status:** Terraform and contract-test change on a branch; **not planned and
not applied**. The owner's targeted plan and apply are a separate step.

The API execution role's `PublishDemoRevision` statement (`s3:PutObject` on
the demo bucket's `publications/*`) is removed from the data-plane module,
with the unused `demo_bucket_arn` local (least privilege; ADR-019 open item).
No API code uses the demo bucket: publishing is the owner's local script
(ADR-019 D4), and `GET`/`HEAD /demo` reads no S3 object, so no read grant is
needed. No other role, the demo bucket or its policy changed.
`test_infra_contracts.py` now pins that the API role has no demo-bucket
statement and keeps its five other statements, that no function or
migration role has a demo-bucket grant, and that the API source never names
the demo bucket. `terraform validate` succeeds and the tracked files pass
`terraform fmt`.

Next action: owner review and merge; then the targeted plan in
INFRASTRUCTURE.md (expected: 0 to add, 1 to change, 0 to destroy) and apply.

## Guest demo publish script prints `--branch main` — 2026-10-22

**Status:** Code fix on a branch. INFRA-011 stays **not Accepted**.

The deploy command printed by `scripts/publish_demo_site.py` now ends with
`--branch main`. Outside a Git workspace Wrangler cannot detect a branch, so
the previous command would have created a preview deployment (seen at the
first deployment). Only the printed line changed: what is built, archived or
written is unchanged, the content hash is unchanged, and the script still
makes no network, AWS or subprocess call. `test_guest_demo_publish.py` pins
the command for a publish and a rollback. The runbook warning and the
matching BACKLOG and ADR-019 rows are closed.

Owner-confirmed on the live page: browser check done on 2026-10-22 (owner): report renders, theme toggle works, console clean, mobile OK. The
pending browser-check rows in ADR-019, BACKLOG and INFRASTRUCTURE.md are
closed.

Next action: owner review and merge.

## INFRA-011 stage 5: first guest demo deployment (docs only) — 2026-10-22

**Status:** Owner-run on 2026-10-21 local time (2026-10-22 UTC); recorded in
documentation only. INFRA-011 is **not Accepted** until the owner records
acceptance.

The guest demo is live at <https://ai-qa-copilot-demo.pages.dev/> with
content hash `a29b6274…26faac` (publish history date 2026-10-22). The owner
read the full `snapshot.json` before passing `--owner-reviewed`; a pattern
search for paths, URLs, identifiers and secrets matched nothing. The S3
record (five publication objects, then `current.json`) was written before
the deploy as D4 requires, and the SHA-256 of the downloaded `snapshot.json`
equalled the content hash. AWS CLI 2.35.8 accepts `--if-none-match`, and a
repeated put failed with `PreconditionFailed` on the versioned bucket, which
closes that unverified item. Deployed by Cloudflare Pages Direct Upload with
`--branch main` from a neutral folder (Wrangler 4.151.3); the command the
script prints lacks `--branch` and would create a preview deployment.

Verified with `curl.exe -D` on the live site: the `/` 302 to `/<hash>/`, the
directory index (`/<hash>` 308 to the trailing slash), the six security
headers on every response including the 302, 308 and 404, the immutable
cache on hash paths and `no-cache` on `current.json`, `404.html` for unknown
paths with no single-page-app fallback, and `/_headers` and `/_redirects`
not served. Cloudflare adds `Access-Control-Allow-Origin: *`, `Report-To` and
`Nel`; `pages.dev` sends no HSTS and none is set. ADR-019 Decision 13 is
marked exercised and its answered open items are moved to a verified list.

Runbook additions: deploy with `--branch main` from a neutral folder, run
`npx wrangler logout` after every deploy (wide OAuth scopes), back up the
archive outside this machine after each publish, and delete the old
deployment after a rollback (per-deployment addresses are an unverified
inference).

Open: the owner browser check (pending), a second publication, the printed
deploy command fix, the phone-pattern exception for `_headers`, the
viewer-release hash table, the two private imports, the unused
`PublishDemoRevision` grant, and a recheck of Cloudflare's Pages-versus-Workers
guidance.

Next action: owner review and merge; the browser check; then the
`--branch main` code fix.

## INFRA-011 stage 4: guest demo publish script — 2026-10-21

**Status:** Implemented on a branch. INFRA-011 is **not Accepted**: nothing is
deployed, and no S3 record is written (owner-run steps).

`scripts/publish_demo_site.py` (logic in
`apps/api/src/ai_qa_copilot_api/guest_demo_publish.py`) is offline: no
network, AWS, Cloudflare or subprocess. It keeps an owner archive outside the
repository (every publication and an append-only publish history) and writes
a new site folder for Cloudflare Pages: every non-withdrawn publication,
`current.json`, a root `_redirects` 302 to the current publication, a
generated `_headers` (security headers on `/*`, immutable caching on hash
paths only, no HSTS yet) and a static `404.html`. Before any write it builds
twice and compares, checks the fixture hashes, every manifest and the viewer
release, and re-runs the secret, e-mail, URL and identifier scanners on the
final bytes. `--owner-reviewed` is required and recorded; it attests the D4
manual review, which the script cannot verify. Owner decisions recorded in
ADR-019 Open items: rollback withdraws the publication it leaves (D7), the
scanner masking policy, the `404.html`, and the S3 record as an owner-run
conditional put (CLI support unverified). The content hash is unchanged
(`a29b6274…26faac`).

Evidence: `test_guest_demo_publish.py` (tamper refusals with no writes,
idempotent re-publish, same hash with other bytes, archived publications
copied unchanged, `_headers` and `_redirects` contents and limits,
`current.json` and history, rollback and withdrawal refusals, path and link
checks, and a child-process write, socket and subprocess audit); the
Decision 12 separation test now covers the publish module and launcher.

Next action: owner review and merge; then stage 5, the S3 record and the
first Cloudflare deploy by the owner, with the first-deploy checks in
INFRASTRUCTURE.md.

## Guest demo host: Cloudflare Pages; CloudFront declined (docs only) — 2026-10-21

**Status:** Owner decision, documentation only. No code, Terraform, tfvars,
fixture or validator change; no AWS or Cloudflare access. INFRA-011 is
**not Accepted** and nothing is published.

AWS declined the account's CloudFront verification request "at this time";
a re-evaluation can be requested after the account has a history of paid
billing, and no second request is to be opened before then.
`demo_cdn_enabled = false` is therefore the intended state; the gated
CloudFront resources stay in Terraform unchanged (INFRASTRUCTURE.md).

The owner chose **Cloudflare Pages** by Direct Upload (`wrangler pages
deploy <folder>` after an interactive `wrangler login`, run locally; no CI
secret) on the default `*.pages.dev` HTTPS address as the guest demo host,
recorded as [ADR-019](adr/ADR-019-guest-demo-snapshot.md) Decision 13 with
the documentation pages checked on 2026-10-21 during the host review and the
hosts not chosen (Netlify, Vercel Hobby, GitHub Pages); items marked
unverified were not checked. Dated notes added to ADR-017, ADR-018 (the "Amplify Hosting or an
external static host" row), ARCHITECTURE.md 12.1 and BACKLOG INFRA-011. The
owner-app frontend host (INFRA-010) stays open.

Open (verify on the first deploy): whether a deploy replaces the whole site,
HSTS on `pages.dev`, immutable and short cache headers through `_headers`,
the entry page that reads `current.json`, and a recheck of Cloudflare's
Pages-versus-Workers guidance.

Next action: INFRA-011 stage 4 (local publish script, entry page, `_headers`
generator); stage 5 is the first Cloudflare deploy by the owner.

## pypdf bumped to 6.21.1 for a new pip-audit advisory — 2026-10-21

**Status:** Lockfile change on a branch; the deployed images are unchanged.

Later on 2026-10-21 the application-CI `security-scans` job failed again:
GHSA-5hx5-vpf9-5wcv ("Unvalidated JPEG image data loading", severity low,
published that day) affects `pypdf` below 6.21.1, so the 6.20.1 pin from
PR #212 is flagged. The pin in `apps/api/pyproject.toml` moves to 6.21.1, the
lowest fixed release (not yanked; released 2026-10-17); `uv.lock` changes for
pypdf only. The upstream changelog for 6.20.1 to 6.21.1 adds stream and field
work limits and opens /DCTDecode data only with the Pillow JPEG plugin;
Pillow is not a dependency here, and no API the PDF parser uses changed. The
PDF parser and parser adversarial tests pass on 6.21.1.

The deployed images (`109a4e0`) still contain pypdf 6.19.0. Recorded as SG-07
disposition register item 4 in INFRASTRUCTURE.md, open with no risk
acceptance.

Next action: merge, update open branches from `main`, then verify pypdf
6.21.1 or later in each image at the planned five-image rebuild.

## INFRA-011 stage 3: static guest demo viewer — 2026-10-21

**Status:** Implemented on a branch. INFRA-011 is **not Accepted**: no
`current.json`, no publish step and no host (stage 4); nothing is published.

Owner decisions recorded in ADR-019 Open items: the four stage 2b proposals
(demo-only executor registry with in-memory approval, job and result; the
`guest-demo-sanitization/v1` excerpt rules; the allowlist and dropped fields;
the content hash naming the directory with the date in the publish manifest)
are **confirmed** on 2026-10-21.

`demo/viewer/` is a standalone static page (`index.html`, `viewer.js`,
`viewer.css`; no dependency). It fetches `snapshot.json` from its own
directory, checks its SHA-256 against the directory name with WebCrypto, and
renders nothing from the data on a mismatch or any error. It renders with
`textContent` only under a strict meta CSP, shows the scenario, the limits,
the provenance statement ("This is not a model result."), the summary, the
findings per requirement in document order, the derived traceability table and
the section states, and prints no evidence-ID lists. The builder now writes
`<output-dir>/<content-hash>/` with the viewer and a v2 manifest recording the
viewer version and file hashes. The snapshot content hash is unchanged
(`a29b6274…26faac`). The headers a host must send and the local preview are
documented in INFRASTRUCTURE.md.

Owner review fixes (same day): a theme toggle that sets `data-theme` for the
visit only (no storage of any kind), severity and state badges with fixed
classes, and a wider layout (up to 72rem, prose at about 75 characters, tables
and cards at full width).

Evidence: `test_guest_demo_viewer.py` (static scans, exact CSP, unchanged
hash, manifest and output layout, and nine Node DOM tests: hostile test
strings from `demo/viewer/tests/`, mismatch and error paths, the theme toggle
with storage traps, and the badge classes); the stage 2b write audit now
covers the viewer files. Previewed locally over `127.0.0.1` at 375, 768, 1366,
1920 and 2560 px in both themes: no horizontal scroll; container 343, 721 and
1120 px; prose about 77 characters per line from 768 px; contrast text 15.85
(light) and 14.4 (dark), badges at least 6.93 and 9.1, toggle 16.54 and 12.04.
The toggle is the second Tab stop with a visible focus ring and works with
Enter and Space; a copy under a wrong directory name showed the error and no
data.

Next action: stage 4, the publish script, `current.json` and the host choice.

## pypdf bumped to 6.20.1 for four pip-audit advisories — 2026-10-21

**Status:** Lockfile change on a branch; the deployed images are unchanged.

The application-CI `security-scans` job (pip-audit on the locked runtime
dependencies) failed on every branch: `pypdf` 6.19.0 has GHSA-qfv9-64jg-mh7p,
GHSA-7mh2-4gg2-979f, GHSA-9mx8-4j7g-633p and GHSA-39mj-jf6j-2qj3. The pin in
`apps/api/pyproject.toml` moves to 6.20.1, the lowest release fixing all four
(not yanked); `uv.lock` changes for pypdf only. The upstream changelog for
6.19.0 to 6.20.1 lists no API change to the `PdfReader`, `PdfReadError` or
generic objects the PDF parser uses; its tests pass on 6.20.1.

The deployed images (`109a4e0`) still contain pypdf 6.19.0 until the next
image rebuild. Recorded as SG-07 disposition register item 3 in
INFRASTRUCTURE.md, open with no risk acceptance.

Next action: merge, then verify the pypdf version in each image at the
planned five-image rebuild.

## INFRA-011 stage 2b: guest demo snapshot builder — 2026-10-21

**Status:** Implemented on a branch. INFRA-011 is **not Accepted**: no viewer
(stage 3), no `current.json` and no publish step (stage 4); nothing is
published.

`scripts/build_demo_snapshot.py <output-dir>` builds the ADR-019 snapshot
offline from `demo/fixture/`. The build (`guest_demo_build.py`) runs the
product's parser, rule-based analyzer, grounded test generator, restricted
executor and report builder in memory, with a fresh in-process mock order API
per seed and deterministic internal IDs. The projection
(`guest_demo_snapshot.py`) is an explicit allowlist into
`guest-demo-snapshot/v1`, with template-checked text, redacted excerpts,
public IDs derived from the body hash, the Decision 11 provenance statement
("This is not a model result."), and the derived traceability table labelled
as derived. Output is `snapshot.json` plus `manifest.json`; two builds give
the same bytes.

Recorded for owner confirmation in ADR-019 Open items: the excerpt cap and
redaction patterns, the allowlist field set, why the publication date and
content hash are not inside `snapshot.json`, and the execution composition
(a demo-only target registry and in-memory approval, job and result, because
the approval service and durable queue only accept the hosted sandbox origin).

Evidence: `test_guest_demo_snapshot.py` (14 offline tests) covers in-process
and fresh-interpreter reproducibility, no internal ID or timestamp in the
output, the key allowlist, excerpts equal to the fixture lines, redaction
including refusals, unknown-template refusal, provenance, traceability, fresh
mocks per seed, and the Decision 12 contract (imports, path strings, loaded
modules, no DNS or non-loopback socket, writes only into the output
directory).

Next action: stage 3, the static viewer page for one snapshot directory.

## INFRA-011 stage 2a: demo-only fixture — 2026-10-21

**Status:** Implemented on a branch; data and one test only. INFRA-011 is
**not Accepted**: no generator, allowlist projection, viewer or publish
script exists, and nothing is published.

`demo/fixture/` holds the ADR-019 Decision 8 fixture, authored for the demo
and not derived from any evaluation material:

- `requirements.md`: eight requirements for a fictional order service
  (`REQ-ORD-001` to `REQ-ORD-008`), one clear, the rest deliberately vague,
  incomplete or contradictory.
- `seeds.json`: five author-written test-generation seeds, each bound to a
  requirement and finding category and limited to operations the in-process
  mock order API implements.
- `demo-manifest.json`: fixture id, classification synthetic, schema version
  and the raw-bytes SHA-256 of both files. `.gitattributes` pins `demo/**`
  to LF so the hashes match on every OS.

`apps/api/tests/test_demo_fixture.py` (7 tests) checks the manifest hashes,
that the Markdown parser yields the eight IDs in order, that the rule-based
analyzer reports exactly 14 expected findings (none for `REQ-ORD-001`), that
every seed validates as a generated test, is bound to a real finding and
holds when sent to a fresh in-process mock, and that the demo files contain
no URL, e-mail address, key-like string, non-synthetic identifier or
evaluation path. It imports no evaluation module and makes no network or
model call.

Next action: INFRA-011 stage 2b, the deterministic build and allowlist
projection with the ADR-019 Decision 12 separation contract test.

## ADR-019 accepted (docs only) — 2026-10-21

**Status:** Owner decision. [ADR-019](adr/ADR-019-guest-demo-snapshot.md)
is **Accepted** by the project owner on 2026-10-21, with Decisions 1 to 12
unchanged. Documentation only: no code, Terraform, fixture or validator
change.

This meets the ADR-018 condition that ADR-019 be accepted before the guest
page ships, so INFRA-011 implementation can start: the demo-only fixture and
its manifest, the generator and allowlist projection, the separation
contract test, the viewer and the local publish script. INFRA-011 is not
started and nothing is published.

Still open: the static host choice, and the ADR-017/ADR-018 amendment if the
host is not CloudFront (`demo_cdn_enabled = false` stays); the ADR-019 open
items (demo fixture content and path, excerpt bound and redaction patterns,
entry-URL mapping, the unused `PublishDemoRevision` grant).

Next action: INFRA-011, starting with the demo-only fixture and the
separation contract test.

## ADR-019 amended: demo-only fixture and deterministic build (docs only) — 2026-10-21

**Status:** ADR-019 stays **Proposed**; documentation only. No code,
Terraform, tfvars, fixture or evaluation file changed. INFRA-011 is not
started.

The amendment adds Decisions 8 to 12 to
[ADR-019](adr/ADR-019-guest-demo-snapshot.md): a new demo-only synthetic
fixture in its own directory with a demo manifest of raw-bytes SHA-256 values
(the evaluation seeds and overlays are not used); a local build in memory or
in a throwaway SQLite database that reuses the end-to-end test composition,
with no production database, no new infrastructure and no provider call;
citations by the rule "one per parsed requirement unit, in document order"
and author-written test seeds; a fixed provenance statement that says the
demo is not a model result; and an import and path contract test that keeps
the demo build away from evaluation code and artifacts. Publish check 2 now
compares against the demo manifest. The page states that the report's own
traceability section is not available in v1.

Facts recorded from code reading (nothing was run): a `QualityReportV1`
contains no model output, production cannot build a demo report today, and
the evaluation requirements seed parses to zero units in Markdown mode
(unverified by a run; recorded as a finding, no fix).

Next action: owner review and acceptance (or amendment) of ADR-019; then
INFRA-011 writes the demo fixture.

## ADR-019 guest demo snapshot proposed (docs only) — 2026-10-21

**Status:** Proposed; documentation only. No code, Terraform or tfvars
changed. INFRA-011 is not started and waits for the owner to accept ADR-019.

[ADR-019](adr/ADR-019-guest-demo-snapshot.md) proposes: v1 snapshot contents
(report summary, a traceability table derived from claim evidence links, and
redacted citation excerpts); sanitization by an explicit allowlist projection
from `QualityReportV1` and its referenced citations, with opaque public
identifiers derived from the content hash; a `publications/<content-hash>/`
layout with `current.json` as the only mutable object; a local owner publish
script that runs the ADR-006 checks before writing to the demo bucket and
emits the same bytes for any static host; a standalone static viewer with a
strict CSP; and rollback per ADR-006.

Facts recorded while writing it: no snapshot generator, publish script or
viewer exists; the report's `traceability` section is always
`not_available` in v1, and citation excerpts live outside the report.

Open: the source fixture (candidates listed, none chosen), the static host
and the ADR-017/ADR-018 amendment it would need, and the API role's unused
`PublishDemoRevision` grant (removal recommended, not changed).

Next action: owner review and acceptance (or amendment) of ADR-019.

## First end-to-end uploads; parser wake-up applied; certifi risk accepted — 2026-10-20

**Status:** Owner-applied and owner-run. INFRA-002, INFRA-008 and INFRA-012
are **not Accepted** (acceptance is the owner's call).

Owner-observed: the compute stack runs the four function images from
`109a4e0`; API 1769 MB (Terraform-codified), parser 512 MB, general
1024 MB. Owner SRP sign-in works and `GET /projects` returned 200 `[]` for
the new owner. The application role and the **parser role** both log in to
RDS over `verify-full`; the parser claims `parser_jobs` and writes its
results (INFRA-008 Stage B evidence for the parser login).

Uploads: a Markdown file with no `REQ-…:` lines ended `parse_failed` /
`rejected`, which is correct; its reason is not stored, logged or returned
(the stored code is fixed by `ck_parser_jobs_failure_code`, so surfacing it
needs a log line or a migration). Valid files reached `parsed` / `accepted`
with `indexing_not_enabled`. After the parser wake-up flag (PR #204) was
applied with a targeted plan (0 add, 1 change, 0 destroy), status moved
`parser_queued` to `parsed` in about 6 s with no manual wake-up; the manual
`aws sqs send-message` stays the fallback. Intake deduplicates by a
project-scoped content hash, so a re-test needs changed bytes.

Single readings, not a baseline: API max 176 MB of 1769 MB; parser max
197 MB of 512 MB, parser init about 1.4 to 3.1 s; general not measured.

Security: PYSEC-2026-4320 (certifi, emSign ECC Root CA - G3). `uv.lock` is
fixed on `main` (certifi 2026.10.19, PR #204); the five deployed images
still contain certifi 2026.7.22. **Owner decision: risk accepted** until the
next image rebuild, combined with SG-07 (waiting on the AWS base-image
refresh), at the base-image refresh or before the December 6 freeze,
whichever comes first; the rebuild must verify the certifi version in each
image. Recorded in the SG-07 disposition register in INFRASTRUCTURE.md. An
accepted risk is still unresolved for SG-07.

Next action: rebuild all five images (certifi and SG-07) and verify certifi
in each; a sanitized parser outcome log line (outcome, fixed reason code,
section counts, exception type; no content, filenames or IDs); parser and
general memory under load; the general worker's first message; the
CloudFront case (`demo_cdn_enabled = false` stays).

## Compute apply; owner API check passes against RDS — 2026-10-20

**Status:** Owner-applied and owner-run. INFRA-002, INFRA-008 and INFRA-012
are **not Accepted**.

Owner-observed: with `demo_cdn_enabled = false` (the AWS CloudFront case was
still open, no reply as of 2026-10-20), a targeted apply added 2 (the
`tls_only` bucket policies), changed 3 (parser, api and general role
policies) and destroyed 1 (the origin access control). `get-role-policy`
shows the parser role with only `WriteOwnLogs`, `ConsumeParserQueue` and
`ReadQuarantine`: no `sqs:SendMessage`, closing that ADR-018 precondition
in AWS. `openai-api-key` set by secure prompt (`AWSCURRENT`, never read);
the four digests and `parser_database_url_enabled = true` in the private
tfvars. Full compute apply: plan 20 to add, apply 20 added (four functions,
HTTP API, Cognito, ECR pull policies, three event source mappings with
execution disabled, invoke permission, `FreeableMemory` alarm); no
CloudFront.

First requests: `/health` 200. At 512 MB the API's init hit the 10 s limit
(`Init Duration` 9999.62 ms, timeout; about 10.3 s); at 1769 MB, set with
the CLI and then codified in PR #201, a cold request took 2.7 s (`Init
Duration` 1357.77 ms) with Max Memory Used about 176 to 180 MB (CPU-bound).
After the owner-subject apply: cold 2.8 s (`Init Duration` 1422.54 ms);
warm 4.65 and 6.57 ms.

Owner user created with `--message-action SUPPRESS`; permanent password
via `admin-set-user-password` from a secure prompt but passed on the
command line (a known weakness; use a unique password); `CONFIRMED`; its
`sub` applied as `cognito_owner_subject` (1 changed). `/projects` without a
token: 401. With an SRP login (pycognito 2024.5.1 in a throwaway `uv`
environment, dummy AWS credentials so boto3 skips the `aws login` provider,
password from `getpass`, token in memory only): **200 `[]`** on a cold
request (`Init Duration` 1429.33 ms, `Duration` 1332.41 ms).

Shown: the owner check passes; the secrets bootstrap loaded both secrets;
the application role logged in to RDS over `verify-full` from the API and
ran a SELECT (INFRA-012 acceptance evidence; acceptance is the owner's
call). Not shown by this check: INSERT/UPDATE by the application role;
anything by the parser or general roles; the OpenAI call. **Update (later on
2026-10-20, entry above):** the application role's INSERT is now shown by the
accepted uploads (the intake inserted the document and version rows), and the
parser role's writes by the `parsed` / `accepted` results. Still not shown:
UPDATE by the application role, anything by the general role, the OpenAI
call.
The guest page has no HTTPS host while `demo_cdn_enabled` is false.

Next action: create a project and upload a synthetic Markdown file
(INSERT, quarantine, SQS wake-up, the parser's database login); measure
parser and general cold starts (parser timeout 15 s, init limit 10 s);
SG-07 disposition; weekly base-image digest check.

## API Lambda memory raised to 1769 MB in Terraform — 2026-10-20

**Status:** Merged to `main` in PR #201. Infra and docs only; no plan or
apply was run for this change.

Owner-observed: at 512 MB the API's init phase hit Lambda's 10 s init limit
(`Init Duration` 9999.62 ms, status timeout) and the first request took
about 10.3 s. After the owner set 1769 MB with the CLI, a cold request took
2.7 s end to end (`Init Duration` 1357.77 ms, `Duration` 598.21 ms) and a
warm one 4.65 ms. Max memory used stayed about 176 to 180 MB, so the cause
was CPU, not memory.

`compute_api` `memory_mb` now defaults to api 1769, parser 512, general
1024, executor 512 (only the API raised), with validation for exactly those
keys and 128 to 10240 MB each. Two new contract tests: every function has a
value in the Lambda range, and the API has at least 1024 MB. Checkov
unchanged (381 passed, 0 failed, 63 skipped).

Not measured: the parser, general and executor. The parser has a 15 s
timeout and the 10 s init limit applies; measure at its first message. No
cost figure is recorded for this change.

Next action: owner review and merge; the next compute plan should show no
memory change for the API (the CLI value now matches Terraform).

## INFRA-008 Stage B rollout: images pushed, runner run, parser role created — 2026-10-19

**Status:** Owner-applied and owner-run; the runner is off again.
INFRA-008 Stage B and INFRA-012 are applied and run, **NOT Accepted** until
the application and parser roles are shown to connect from functions. No
function of the application exists.

Owner-observed: all five images rebuilt from `main` at `109a4e0` and pushed
to the immutable ECR repositories (tag = commit SHA), single OCI manifests;
each image's `certs/rds-global-bundle.pem` has the recorded sha256. Full
digests and ECR sizes (about 243.7 MB for the four function images, 244.6 MB
for migrate) are in the INFRASTRUCTURE.md rollout record. ECR scan on all
five: HIGH 12, MEDIUM 20, LOW 5, UNDEFINED 1 (shared base layers, not
triaged; SG-07 context unchanged).

The first targeted plan failed with "Moved resource instances excluded by
targeting": `demo_cdn_enabled` moved the CloudFront origin access control
and two managed-policy data sources to `[0]`. **Correction:** the origin
access control was applied on 2026-10-13, so its `moved` block keeps it
from being replaced (earlier text said the old addresses were never
applied). The runbook's `module.migration` and `module.data_plane` targeted
plans now add three `-target` options while the flag is true.

Runner: targeted plan 7 to add (six runner resources plus the
`parser-database-url` container), apply 7 added. `status`: at head,
pgvector 0.8.2, the first real `verify-full` connection to RDS (migrate
image). `create_app_user` with rotate: password rotated, `database-url`
rewritten with `verify-full`, 27 tables, 20 append-only (tighter grants
applied on RDS). `create_parser_user`: role created, secret written, 8
tables, 2 read-only (values never read). Runner off: 6 destroyed;
repositories, secrets and images kept.

Readings 2026-10-19 (24 hourly points, no application connections):
`FreeableMemory` hourly minimum about 77 to 122 MiB, `SwapUsage` hourly
average about 191 to 217 MiB. Recorded, not a verdict; ADR-020 threshold
OPEN.

Not verified: the application and parser roles logging in to RDS;
`verify-full` from the api, general and parser images; the Lambda-timeout
effect on an open transaction. `openai-api-key` is still empty.

Next action: the compute apply needs the four function digests in
`image_uris`, the OpenAI key, `parser_database_url_enabled = true` and the
CloudFront decision (October 20: `demo_cdn_enabled = false` if the case is
unresolved); SG-07 disposition before the December 6 freeze; the weekly
base-digest check.

## INFRA-008 Stage B: parser credential, RDS CA bundle, verify-full — 2026-10-19

**Status:** Merged to `main` in PR #199; applied and run by the owner the
same day (see the entry above). INFRA-008 is not Accepted.

Owner decision 2026-10-18 (ADR-021): the parser uses the ADR-018 fallback, a
restricted role whose URL is in its Lambda environment; no IAM database
authentication. The RDS global CA bundle (114 roots, sha256 asserted) is
copied into all five images and every runner URL and connection uses
`sslmode=verify-full`, so every image digest changes. New runner action
`create_parser_user` with exact per-table grants (8 tables, 2 read-only, no
DELETE) writes a new `parser-database-url` secret; Terraform puts it into
the parser environment only when `parser_database_url_enabled` is true, so
the value lands in state (accepted exposure). Checkov 381 passed, 0 failed,
63 skipped. CI 1795 passed, 81 skipped (17 new unit tests). Owner checks on
2026-10-19: `db-check` passed locally (151 passed, including the
parser-role integration test) and a fresh download of the bundle matched
its sha256. Cost +0.40 USD per month (22.54 USD plus API calls).

Readings (no application connections): 2026-10-18 `FreeableMemory` hourly
minimum about 74 to 97 MiB, `SwapUsage` about 175 to 207 MiB; 2026-10-19
(24 hourly points) `FreeableMemory` hourly minimum about 77 to 122 MiB,
`SwapUsage` hourly average about 191 to 217 MiB, swap daily peak about 163,
207 and 217 MiB on October 17, 18 and 19, growth slowing. Recorded, not a
verdict; the threshold stays OPEN and IAM authentication's memory cost is
unmeasured.

Next action: owner review and merge; then the Stage B runbook: verify the
bundle, rebuild and push all five images, update the digests, apply the
parser secret and the runner, `create_app_user` with rotate (verify-full)
and `create_parser_user`, runner off. The compute apply then sets
`parser_database_url_enabled = true` and still waits for the
`openai-api-key` value and the CloudFront decision.

## Optional guest-demo CloudFront; parser queue grant removed — 2026-10-18

**Status:** Merged to `main` in PR #198. **Not planned or applied.**

The parser role's `sqs:SendMessage` on the general queue and the parser's
`GENERAL_QUEUE_URL` are removed: no parser code path uses SQS (ADR-018 option
A). New `demo_cdn_enabled` flag (default true, unchanged behaviour): when
false there is no CloudFront distribution, origin access control or data
lookup, the demo bucket policy has no CloudFront statement and is known at
plan time, the distribution outputs are null, and a targeted data-plane plan
no longer plans CloudFront. The demo bucket stays private. While the flag is
false the guest page has no HTTPS host. Checkov unchanged (381 passed, 0
failed, 61 skipped). Five new Terraform text contract tests.

Next action: owner review and merge; set `demo_cdn_enabled = false` in the
private tfvars if CloudFront stays unavailable after the October 20
decision; then the targeted role-policy plan (parser, api and general role
policies updated in place) and, later, the compute apply.

## INFRA-012 runner applied and run; INFRA-008 secret containers applied — 2026-10-17

**Status:** Merged to `main` in PR #197. Owner-applied and owner-run; the runner is off again. INFRA-012
and INFRA-008 are **not Accepted**. No function of the application exists.

Owner-observed: targeted applies without CloudFront created the two secret
containers (2), the migrate ECR repository and lifecycle policy (2), and the
runner (6), which was destroyed again after use (6; repository and image
kept). The migrate image from `main` at `a150616` is a single OCI manifest
of 244,510,788 bytes; its scan matches the function images (HIGH 12, MEDIUM
20, LOW 5, UNDEFINED 1; not triaged). One `docker login` returned HTTP 400
and succeeded on retry (cause unknown).

Invocations: `status` on the empty database (revision null), `migrate`
(`0021_analysis_run_provider`, at head, pgvector 0.8.2), `create_app_user`
(role created, `database-url` written, 27 tables, 20 append-only), final
`status` at head. Verified: master-secret keys `username`/`password`, a plain
`GetSecretValue` grant, Secrets Manager through the NAT instance, TLS to the
database, and the pgvector drift value for ADR-020 (0.8.2 vs local 0.8.6).
Not verified: the application role logging in to RDS, the API/general
bootstrap, the Lambda-timeout effect on an open transaction;
`openai-api-key` is still empty. A deleted secret name cannot be reused for
30 days.

Next action: the compute apply needs real image digests in `image_uris`,
the `openai-api-key` value, INFRA-008 Stage B (parser credential, CA bundle
and `verify-full`) and the CloudFront decision on October 20.

## INFRA-012 migration runner: Lambda, migrate image target, Terraform module — 2026-10-17

**Status:** Merged to `main` in PR #196. Applied and run by the owner on
2026-10-17 (see the entry above). INFRA-012 is not Accepted.

A manually invoked Lambda (`status`, `migrate`, `create_app_user`) runs
Alembic under an advisory lock through the unchanged `env.py`, which applies
all pending migrations in one transaction, so a failed run leaves the
revision unchanged; it reads the revision back. It creates the application
role (password sent only as a SCRAM-SHA-256 verifier, SQL composed with
`psycopg.sql`), grants SELECT/INSERT everywhere and UPDATE only on the 7
tables the application updates or row-locks (DELETE nowhere; unlisted and
future tables SELECT/INSERT), and writes the `database-url` secret last.
`apply_grants` re-runs the grants without a password change or secret write.
`status` and `migrate` report `pgvector_version` for ADR-020's drift item. Errors are sanitized; responses carry revisions,
booleans and counts only. New `migrate` image target and `migrate`
dependency group (Alembic); the four function images are unchanged.
Terraform module `infra/modules/migration`: ECR repository always, the
function and role only while `migration_enabled` (default false), reading
only the master secret and writing only the `database-url` secret; no other
role can read the master secret. Checkov 381 passed, 0 failed, 61 skipped.
Follow-up commit (2026-10-17): the grant policy above (no DELETE, fail-closed
default, SELECT/INSERT default privileges), `apply_grants`,
`pgvector_version`; `db-check` run locally and passed, including the five
runner integration tests. The parser user and `rds_iam` move to INFRA-008 Stage B.

Next action: owner review and merge; then the runbook in INFRASTRUCTURE.md:
secret containers, the migrate repository, build and push, runner on,
`status`/`migrate`/`create_app_user`, read back, runner off. Then INFRA-008
Stage B. The compute apply waits for those and the CloudFront decision.

## INFRA-008 Stage A: secrets bootstrap, secret containers, memory alarm — 2026-10-16

**Status:** Merged to `main` in PR #195. **Not planned or applied; no secret
exists and no value is set.** INFRA-008 is not Accepted; Stage B is open.

`secrets_bootstrap.py` reads the `database-url` and `openai-api-key` secrets
once per process from their ARNs and sets `DATABASE_URL` and `OPENAI_API_KEY`
before the API lifespan and the general worker composition; the parser and
executor never load secrets. It fails closed with sanitized errors (no
value, ARN or response body; no chained AWS exception), writes nothing
unless both secrets validate, uses 3 attempts in total, and leaves local and
test runs without ARNs unchanged. 36 new tests (fake client and botocore
`Stubber`, no network).

Terraform: two secret containers with no value in state, `GetSecretValue`
on exactly their ARNs for the api and general roles, the two ARN variables
in those environments, and a console-only `FreeableMemory` alarm whose MiB
threshold has no default, so every plan of the production root now needs the
owner's number (ADR-020 keeps it OPEN). Checkov 334 passed, 0 failed, 53
skipped (`CKV_AWS_149`, `CKV2_AWS_57` suppressed with reasons). Cost: +0.80
USD per month for two secrets plus API calls, 22.14 USD per month plus API
calls against ADR-020's 21.34 USD running total; not a total for everything.

Found while testing: `Config(retries={"max_attempts": 3})` means three
retries (four attempts); the bootstrap uses `total_max_attempts`, and the
unchanged S3 adapters make up to four attempts.

Next action: owner review and merge; owner chooses the alarm threshold,
creates the two containers (targeted plan, 2 to add) and sets the OpenAI
key; then INFRA-012 (application user, then the database-url value) and
INFRA-008 Stage B. The compute apply waits for those and the October 20
CloudFront decision.

## INFRA-009 images pushed to ECR (owner record) — 2026-10-16

**Status:** Merged to `main` in PR #194. The images are pushed; **nothing is
deployed**. INFRA-009 is **not Accepted**; acceptance is the owner's call on
the facts below.

Owner-observed on 2026-10-16: built from `main` at `4fdbfc2` (parser 130 s
under QEMU, 1.35 MB context; the other three targets reused cached layers)
and pushed to the four immutable ECR repositories, tagged with the commit
SHA, as single OCI image manifests whose ECR digests equal the local
manifest digests. Digests and sizes are in the INFRASTRUCTURE.md push
record. `boto3` precedence is verified (1.43.113 from `/var/task`). The
parser image started under the runtime interface emulator and returned an
empty `batchItemFailures` for an empty event: the handler loads, but no
parser check, database or S3 path ran. The other three handlers were only
imported inside their images.

ECR scan on push: HIGH 12, MEDIUM 20, LOW 5, UNDEFINED 1 in each image, all
Amazon Linux 2023 OS packages; not triaged. The base tag still resolved to
the pinned digest, so no refresh was available; a weekly digest check is
added to the runbook. The INFRA-009 acceptance sets no scan threshold; SG-07
and HARD-001 require zero unresolved Critical or High findings for release.
The push runbook gains a Windows credential-helper fallback (token
unencrypted in a temporary config until logout and deletion) and separate
scan queries. Correction: the earlier "243,606,244 bytes uncompressed"
label is withdrawn; how the local, ECR and disk-usage size figures relate
is unverified. The ECR lifecycle risk stays OPEN (the Lambda guide says a
function whose image is gone enters the `Failed` state; not observed). The
Alembic/migrations gap (INFRA-012) is unchanged.

Next action: owner decision on INFRA-009 acceptance; then INFRA-008 and
INFRA-012. The compute apply waits for those and the October 20 CloudFront
decision, and will use the four digests above.

## INFRA-009 Lambda container images: Dockerfile, build script, tests — 2026-10-16

**Status:** Merged to `main` in PR #193. Pushed by the owner on 2026-10-16
(see the entry above); nothing is deployed. INFRA-009 is not Accepted.

One multi-stage `apps/api/Dockerfile.lambda` on the AWS Lambda Python 3.13
arm64 base image (pinned by digest) builds four images, `api`, `parser`,
`general` and `executor`, which differ only in the handler `CMD`; one image
per ECR repository, as Terraform expects. Dependencies come from `uv.lock`
(no dev group, hashes required, wheels only); every compiled package has an
aarch64 wheel. No secret, credential, database setting or CA bundle is in
the images. A Dockerfile-specific allowlist ignore file keeps the parser
Compose build unchanged. `scripts/build_lambda_images.py` builds for
`linux/arm64` with `--provenance=false` and tags by commit SHA; pushing is a
documented owner step (PowerShell runbook in INFRASTRUCTURE.md).

Smoke build of the parser target only: 207 s under QEMU emulation on
Windows, 243,606,244 bytes uncompressed, `boto3` present in the base image
(whether the locked 1.43.113 takes precedence is OPEN until the runtime
interface emulator start); image, builder and cache removed; no container
run. 16 new Docker-free contract tests. No Terraform change. The images do
not contain Alembic or the migrations (`apps/api/alembic.ini`,
`apps/api/alembic/`; Alembic is dev-only), so INFRA-012 must add them.

Next action: owner review and merge; then build the four images, start one
under the runtime interface emulator, push them and record the digests;
then INFRA-008 and INFRA-012. The compute apply waits for the images and
the October 20 CloudFront decision.

## INFRA-003 first database apply and parameter-group drift fix — 2026-10-16

**Status:** Merged to `main` in PR #192. The database is applied; INFRA-003
is **not Accepted**.

The owner applied the database (targeted plan 14 to add, apply 14 added).
The instance is available: engine 17.10, us-east-1a, not public, Single-AZ,
encrypted, IAM database authentication enabled. An untargeted plan
afterwards showed 22 to add (compute stage, not applied), 1 to change and 0
to destroy; the change was `rds.force_ssl` reported by AWS with
`apply_method` `pending-reboot` against the provider default `immediate`.
Commit 1 sets `apply_method = "pending-reboot"` (rds.force_ssl is dynamic;
pending-reboot is valid for dynamic parameters; no reboot is pending). The
earlier bucket-tag and NAT `source_dest_check` drift did not appear. The
runbook now targets `module.network` and `module.database` only, because
targeting `module.data_plane` pulled in CloudFront and the bucket policies.

First memory readings with no application connections: `FreeableMemory`
about 65 to 70 MiB at idle after the first 15 minutes (about 223 MiB right
after creation), `SwapUsage` about 129 to 138 MiB and rising slowly. First
readings, not a verdict; the ADR-020 threshold stays OPEN, and they lean
toward the ADR-018 fallback.

Checks: `terraform fmt -check`, `validate` in both roots, Checkov 3.3.20 338
passed, 0 failed, 49 skipped.

Next action: INFRA-009 images, then INFRA-008 (repeat the memory readings
after a day and under a connection load), then INFRA-012. The compute apply
waits for the images and the October 20 CloudFront decision.

## INFRA-003 Terraform for RDS for PostgreSQL (ADR-020) — 2026-10-16

**Status:** Merged to `main` in PR #191. Applied by the owner on 2026-10-16
(see the entry above). INFRA-003 is not Accepted.

New `infra/modules/database`: DB subnet group over two zones, a PostgreSQL 17
parameter group with the family defaults and only `rds.force_ssl = 1` pinned
(already the RDS default for PostgreSQL 15+), and the db.t4g.micro instance
(engine version a validated variable, 17.10 or later; gp3 20 GiB; Single-AZ;
encrypted; not public; RDS-managed master password, so no password in
variables or state; IAM database authentication enabled but still unverified
on 1 GiB; 7-day backups; deletion protection; final snapshot; no Performance
Insights, Enhanced Monitoring or storage autoscaling), plus a console-only
`CPUSurplusCreditsCharged` alarm. `infra/modules/network` adds the two
database subnets, a route-less route table and the database security group
with 5432 only from the API/worker and parser groups, and matching egress
rules to that group only; the parser keeps no internet route.

Checks: `terraform fmt -check`, `init -backend=false` and `validate` pass in
both roots; Checkov 3.3.20 reports 338 passed, 0 failed, 49 skipped (5 new
suppressions with reasons: Single-AZ, Enhanced Monitoring, Performance
Insights, log export cost, cross-module security-group attachment). No
Terraform contract tests exist in the repository, so none were added.

Confirmed on 2026-10-16 by the owner's `describe-db-engine-versions` output:
PostgreSQL 17.5 to 17.11 are offered in us-east-1 with family `postgres17`;
the default engine version stays 17.10. Provider 6.68.0 would plan an
in-place downgrade after an automatic minor upgrade (no diff suppression on
`aws_db_instance`), so the instance ignores later `engine_version` changes;
the version applies at creation only. The instance is placed in the compute
zone, checked by a precondition. Recurring cost per ADR-020: 13.98 USD per
month.

Next action: owner review and merge; then the owner's first database apply
by the runbook in INFRASTRUCTURE.md, then INFRA-008 and INFRA-012.

## INFRA-003 provider decided: RDS for PostgreSQL db.t4g.micro (ADR-020) — 2026-10-16

**Status:** Merged to `main` in PR #190. Nothing is deployed.

The owner decided the production database: RDS for PostgreSQL 17 (minor 17.10
or later), db.t4g.micro, Single-AZ in a two-AZ DB subnet group, gp3 20 GiB,
`us-east-1`, master password managed by RDS in Secrets Manager. ADR-020
records it; Aurora Serverless v2 at 0 ACU is rejected for now (resume and
wake-up handling, revisit if idle cost near zero is needed). The decision
was made without the benchmark ADR-005 describes. Database gate condition met
(provider recorded in ADR-020); the database is not deployed and ADR-005's
validation conditions are unmet.

Cost (AWS Price List `AmazonRDS` us-east-1, publication 2026-10-06, read
2026-10-16; 730 h, no CPU-credit surcharge): instance 11.68 USD, gp3 2.30
USD, database tier 13.98 USD; with the 7.36 USD NAT instance 21.34 of the 35
USD target.

Parser credential: IAM database authentication is the planned method,
**unverified on a 1 GiB instance**; AWS states it needs 300 to 1000 MiB extra
memory for reliable connectivity. The ADR-018 environment-variable fallback
is pre-approved, and INFRA-008 applies a decision rule after the first apply
(threshold OPEN, set from the first measurement). The ADR-017 auto-pause and
resume items are not applicable, closed by the provider change and not by
evidence. Open items include the pgvector drift (RDS at most 0.8.2, local
0.8.6), `CREATE EXTENSION vector` needing `rds_superuser`, `max_connections`
and API reserved concurrency, the CA bundle, CPU credits (Unlimited mode only
documented) and the single-AZ restore procedure.

A new offline test shows boto3 signs an RDS IAM token with no network call;
it does not show IAM authentication is stable on a 1 GiB instance.

Next action: owner review and merge; then INFRA-003 Terraform for the RDS
instance and INFRA-008.

## INFRA-007 stage 3 of 3: parser credential check and parser wake-up — 2026-10-15

**Status:** Merged to `main` in PR #189. INFRA-007 is implemented (3 of 3) and **not Accepted**.

Commit 1 implements the ADR-018 amendment to ADR-009 in `parser_worker.py`
(`lambda_parser_credentials_allowed`): the parser accepts
`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` and `AWS_SESSION_TOKEN` only when
`AWS_LAMBDA_FUNCTION_NAME` is set, all three are present with an `ASIA` key
and a non-empty session token, the role is `restricted-parser` with network
`none`, and neither model provider key is present. There is no switch; every
other configuration, including Compose and CI, keeps the strict rule.
`test_parser_runtime_lambda.py` covers every accepted and rejected
combination, credential-free error messages, and the real parser handler
inside and outside a Lambda-shaped environment. The security harness still
passes all 57 fixtures.

Commit 2 adds `parser_wakeup.py`: after an accepted upload the API sends one
fixed, identifier-free message with `DelaySeconds=0` to `PARSER_QUEUE_URL`,
off the event loop, only if `AI_QA_COPILOT_PARSER_WAKEUP_ENABLED=true`
(default off). Rejected uploads send nothing; send failures never affect the
upload. Status reads re-send at most once per 60 s while a document is
`parser_queued`. The general and parser senders now share one `QueueWakeup`
base; the general sender's behavior is unchanged.

Remaining gaps: real Lambda behavior is unproven until the compute apply;
the general handler is a no-op until INFRA-013; execution claims have no
lease (INFRA-004); the Terraform delta (remove the parser's
`sqs:SendMessage` on the general queue, which the amendment's security
review assumes, and set the new flag and claim-duration variables) is
INFRA-008/INFRA-009 work and must land before the parser runs in production.

Next action: owner review and merge; then INFRA-008.

## INFRA-007 stage 2 of 3: SQS worker handlers and general wake-up — 2026-10-15

**Status:** Merged to `main` in PR #188.

New `lambda_workers.py` provides the parser, general and executor handlers
(CMD strings in INFRASTRUCTURE.md). Each SQS message is a wake-up only: the
body, attributes and receipt handle are never read and a hostile body cannot
select a job. One worker turn runs per record. A `messageId` is reported in
`batchItemFailures` only when the database or queue is unavailable before a
claim; after a claim the worker records a terminal state and the message
succeeds; idle or duplicate wake-ups succeed. Malformed events run no work.
Dependencies are built once per process on the shared NullPool engine; a
missing `DATABASE_URL` (or, for the parser, `DATA_BUCKET_NAME`) is reported
as unavailable without claiming. Abandoned parser and indexing claims are
reaped with the existing `expire_claims()` before each turn. Only fixed event
names and counts are logged.

`PARSER_CLAIM_DURATION_SECONDS` and `INDEXING_CLAIM_DURATION_SECONDS` make
the leases configurable (default 60, accepted 1 to 3600). Execution claims
have no lease, so no execution setting exists (reaper: INFRA-004). The
executor handler claims nothing unless
`AI_QA_COPILOT_EXECUTION_WORKER_ENABLED=true`; approval, SSRF and replay
controls are unchanged (`compose_restricted_execution_worker` is the single
executor composition, shared with the CLI).

`general_wakeup.py` sends one fixed, identifier-free message with a 60 s
delay to `GENERAL_QUEUE_URL` when a document status read shows a parsed
document, only with `AI_QA_COPILOT_GENERAL_WAKEUP_ENABLED=true` (default
off). Send failures are logged as a fixed event and never affect the
response. The SQS delay maximum is 900 s.

Plainly: the parser handler cannot run in real Lambda until stage 3 relaxes
the credential check, and nothing yet sends parser-queue wake-ups, so uploads
are not parsed in Lambda yet. The general handler claims nothing until an
embedding adapter and a general-worker runtime check exist (INFRA-013).
Tested with simulated SQS events and SQLite only; no Lambda runtime or AWS
call. ADR-018 has a dated note.

Next action: INFRA-007 stage 3 (parser credential-check amendment, parser
wake-up, Terraform changes).

## INFRA-007 stage 1 of 3: API Lambda entry point — 2026-10-15

**Status:** Merged to `main` in PR #186.

`mangum==0.22.0` is a new locked runtime dependency (released 2026-08-22, the
version ADR-018 names; no newer release exists). It adds one package; its
only dependency, `typing-extensions`, was already locked. The CI runtime audit
now covers 35 packages with no known vulnerabilities.

New `lambda_api.py` exposes `ai_qa_copilot_api.lambda_api.handler` for the
HTTP API (payload 2.0, `$default` stage, base path `/`). Finding: Mangum
0.22.0 enters the ASGI lifespan on every invocation unless lifespan is
`off`, so per request it would rebuild the engine, repositories and JWKS
cache and dispose the engine. The handler runs the application lifespan once
per process on the first invocation and calls Mangum with lifespan `off`.
Tests show one app, one engine and one set of repositories across
invocations, that Mangum's own `auto` lifespan would build two engines for
two invocations, and that skipping startup entirely leaves the app unusable
(500). ADR-018 has a dated note; `main.py` is unchanged.

Tested through simulated HTTP API v2 events: health, the unauthenticated 401,
a JSON body, a base64 upload larger than one chunk arriving byte-for-byte,
over-cap rejection with and without `Content-Length`, the correlation ID
header, 503 without configuration, startup failure and retry, and no
environment values in responses. Not tested: the Lambda runtime, the runtime
interface emulator or a real HTTP API.

Next action: INFRA-007 stage 2 (SQS wake-up handlers and claim duration).

## INFRA-006 stage 3 of 3: document status routes and upload cap — 2026-10-14

**Status:** Merged to `main` in PR #185.
INFRA-006 is implemented (3 of 3) and **not Accepted**.

Upload cap: `DOCUMENT_UPLOAD_MAX_BYTES` is read once at startup. Unset keeps
the 10 MiB default; a non-integer, zero, negative or larger value stops
startup with a fixed message. The cap is enforced where the limit already
was (declared `Content-Length` and the streamed byte count in the intake
service) and passed to the S3 quarantine storage. Per-type limits still apply.
The payload arithmetic (base64 plus a 16 KiB envelope against 6,000,000
bytes) gives 29.8 percent margin at 3 MiB and 6.5 percent at 4 MiB, so the
recommended production value is 3 MiB; it is recorded in INFRASTRUCTURE.md
for INFRA-009 or INFRA-010 to set. Which content types API Gateway
base64-encodes is not documented in the pages read; a measured request after
the compute apply should confirm it.

Status routes (owner only, `project.read`, audited with the response
correlation ID): `GET /projects/{project_id}/documents` lists at most 100
uploads newest first, and `GET /projects/{project_id}/documents/{document_id}`
returns one by the upload `id`. Status is derived from the intake outcome and
the parser job: `rejected`, `quarantined`, `parser_queued`, `parsing`,
`parsed`, `parse_failed`; parsed documents also report
`indexing_not_enabled` until INFRA-013. Responses carry no storage key,
bucket or content hash. A foreign or missing document returns the same 404;
non-owners get 403, guests 401, and a database outage the existing 503. The
status reader uses the stage 1 shared engine; no schema change.

Evidence: Docker- and network-free tests only. Not proven: live PostgreSQL
and S3 behavior, the real API Gateway envelope, and `db-check`. Open: the API
role's `s3:DeleteObject` for orphan cleanup (INFRA-008 Terraform).

Next action: owner review and merge; then INFRA-007.

## CI Python dependency audit now covers the project — 2026-10-14

**Status:** Merged to `main` in PR #184.

Finding: the required `security-scans` job ran
`uv tool run --from pip-audit==2.9.0 pip-audit --strict` with no input.
pip-audit then audits the environment it runs in, which is its own isolated
tool environment (27 packages such as `pip-api` and `cyclonedx-python-lib`).
No project dependency was ever audited by that step, including at the
SEC-001 verification on 2026-08-29 (correction note added there). The npm
audit, Bandit and the security harness were not affected.

Fix (workflow step only, same pinned tools): export the lock with
`uv export --quiet --locked --no-dev --no-emit-workspace --format
requirements.txt` (hashed, no dev group, no editable workspace members) and
run `pip-audit==2.9.0 --strict --disable-pip -r` on that file. `--locked`
fails the step if `uv.lock` is out of date. pip-audit 2.10.1 (2026-06-10) is
the latest release; 2.9.0 already supports these flags, so the pin is kept.

Local evidence: the new commands audit 34 runtime packages (including
boto3, fastapi, sqlalchemy, cryptography, pyjwt, pypdf) with no known
vulnerabilities; a negative control pinning `requests==2.19.0` exited 1 with
five advisories, so the gate blocks on findings. Including the dev group
would audit 50 packages, also with no known vulnerabilities.

Decision: audit runtime only. The dev group (pytest, mypy, ruff, alembic and
their dependencies) is not deployed. Exception to track: INFRA-012 plans to
run Alembic in production for migrations; when that job ships, Alembic (with
Mako and MarkupSafe) must move to runtime dependencies or the audit must
include it.

Not yet verified on GitHub: the first `application-ci` run of this change is
the evidence for the required check.

## INFRA-006 stage 2 of 3: S3 quarantine adapters and intake composition — 2026-10-14

**Status:** Merged to `main` in PR #183.

`boto3==1.43.113` is a new locked API dependency (the lock adds boto3,
botocore, s3transfer, jmespath, python-dateutil, six and urllib3; nothing
else changed). New `s3_quarantine.py`:

- `S3QuarantineStorage` (API) writes with `PutObject` and `If-None-Match: *`,
  so an existing key is never overwritten; it sends no encryption header (the
  bucket default SSE-S3 applies) and checks the size against the 10 MiB upload
  limit before upload.
- `S3QuarantineReader` (parser) only reads; it refuses a declared size above
  the limit and reads at most the limit plus one byte.
- Both accept only `quarantine/` keys without empty, `.` or `..` segments,
  read the bucket from `DATA_BUCKET_NAME` (the name Terraform sets), and
  create one client lazily from a dedicated session and the default AWS chain
  (no credentials, region or endpoint in code). Every S3 service error and
  every botocore transport or credential error becomes
  `DocumentIntakeUnavailable` with only the operation and S3 error code; the
  bucket name, key and content never appear in error text.

`create_app` now builds the database intake repository and
`SqlAlchemyParserJobQueue` on the stage 1 shared engine, plus the S3 storage,
when both `DATABASE_URL` and `DATA_BUCKET_NAME` are set. With either missing,
the `Unavailable*` intake defaults are unchanged. No new engine is created.

Verified while writing the adapters (2026-10-14): botocore 1.43.113 takes the
region from `AWS_DEFAULT_REGION`, not `AWS_REGION`; Lambda sets both, so no
region code was added.

Open: the API execution role has `s3:PutObject` but not `s3:DeleteObject` on
`quarantine/*`. When the database insert fails after an upload, the intake's
best-effort cleanup is denied and swallowed (the request still fails closed),
leaving an unreferenced private quarantine object. This needs a Terraform
change or a cleanup job; it is not fixed here. The `compute_api` comment that
the application does not read the bucket variables yet is now out of date for
`DATA_BUCKET_NAME`.

Evidence: Docker- and network-free tests with botocore `Stubber` and fakes.
No live S3 call, `db-check` or PostgreSQL integration test was run.
INFRA-006 is **not Accepted**.

Next action: INFRA-006 stage 3 (document-status route and production upload
cap).

## INFRA-006 stage 1 of 3: shared database engine — 2026-10-14

**Status:** Merged to `main` in PR #182.

New `database_engine.py` builds one SQLAlchemy engine with `NullPool` and
`pool_pre_ping` off; PostgreSQL URLs get `connect_timeout` from the URL or a
10 s default, and a missing or invalid `DATABASE_URL` fails closed without
echoing the URL. The default `create_app` composition previously built ten
pooled engines (one per database-backed default); it now builds the shared
engine once at startup when `DATABASE_URL` is set, injects it through a new
optional `engine` argument on the `*_from_environment` factories, and disposes
it on shutdown. Without `DATABASE_URL` the `Unavailable*` defaults are
unchanged. `from_database_url`, the retrieval, evaluation-review and
restricted-execution worker engines, and B1/v1 OpenAI behavior are unchanged.

Evidence: Docker-free unit tests for the helper and the composition; the
PostgreSQL integration tests stay skipped and `db-check` was not run, so "no
idle pooled connection after a request" is shown against SQLite only.
INFRA-006 is **not Accepted**.

Next action: INFRA-006 stage 2 (production composition root and S3 adapters).

## INFRA-002 first apply findings — 2026-10-13

**Status:** Fix and documentation on branch `fix/infra-002-first-apply-findings`,
not yet merged. No apply was run for this change.

The owner's first apply (us-east-1, local credentials): `infra/bootstrap`
created 7 resources; a targeted production apply of `naming`,
`github_oidc_plan_role`, `network`, `nat_instance` and `data_plane` created 63
resources. Both `data_plane` buckets failed with `InvalidTag` because their
`Purpose` values contained parentheses and commas, which S3 tag values do not
allow. A drift plan proposed `source_dest_check` `false -> true` on the NAT
instance, which would have broken NAT forwarding.

Fixed in code: the two `Purpose` values use only allowed characters (references
moved to a comment), and the NAT instance ignores `source_dest_check` so the
persistent network interface keeps it false. `terraform fmt`, `init
-backend=false` and `validate` pass in both roots; Checkov 300 passed, 0
failed, 44 skipped.

Live checks: NAT instance running with both status checks ok, online in
Systems Manager, network interface `SourceDestCheck` false, outputs present.
Not proven: NAT forwarding for another host (no client in the egress subnet),
CloudFront and the demo bucket policy, and all of `compute_api` (not applied).
INFRA-002 is **not Accepted**.

Next action: re-run the targeted production apply after merge (owner) to create
the two buckets and confirm the NAT plan shows no change; then INFRA-006.

## Deployment plan and ADR-018 — 2026-10-13

**Status:** Documentation only, on branch `docs/deployment-plan`, not yet merged.
No code, Terraform, workflow or test change; no AWS credentials, resource or spend.
Nothing here is deployment, cost or security-gate evidence.

Trigger: a read-only review on 2026-10-13 of what the application needs to run on
the INFRA-002 infrastructure found that it has no production composition (the
default wiring uses `Unavailable*` classes for document intake, quarantine
storage, the parser queue, retrieval and the demo repository), no `boto3` use, no
Lambda handlers or ASGI adapter, about 11 SQLAlchemy engines per API process, a
parser credential check that Lambda's injected credentials would always trip, no
demo persistence or publish path, and no Cognito login or upload form in the web
app.

Owner decisions recorded: (1) minimum live demo: guest page on CloudFront HTTPS
showing a sanitized snapshot, owner login through Cognito, synthetic-text analysis
with OpenAI only, Markdown or text upload with status; no retrieval, execution
(disabled, SG-08 disclosed as unmet), Claude or PDF in production. (2) Deploy
freeze 2026-12-06; Phase 7 Dec 7 to Dec 20. (3) Demo published by a local script
writing a pre-sanitized snapshot. (4) Parser-to-general handoff through the
database with an API-sent wake-up (option A). (5) Upload cap 4 MiB pending
verification. (6) S3 and CloudFront static frontend with Cognito Hosted UI and
PKCE. (7) First apply and image pushes with local credentials; INFRA-005 reduced to
the documented exception. (8) Database provider decided in INFRA-003. (9) Parser
database credential: prefer RDS IAM authentication, with the environment-variable
fallback and its state exposure accepted explicitly.

Delivered: [ADR-018](adr/ADR-018-production-composition-lambda-runtime-and-secrets.md)
(Accepted; validation planned only), which also corrects ADR-017's "no application
code change" claim, amends ADR-009 for the parser credential check under four
stated conditions, and adds planned-design notes to ARCHITECTURE 12.2; BACKLOG
items INFRA-006 to INFRA-012 (P0, 69 h), INFRA-013 (P1) and INFRA-014 (post-MVP),
scope notes on INFRA-002, INFRA-004, INFRA-005, HARD-002, PORT-004 and PORT-005, a
re-baselined calendar with milestones M1 (Nov 15), M2 (Nov 22) and M3 (Nov 29),
an ordered cut list, and a new "Current next work".

Schedule risk: Phase 6 work is about 87 h against about 92 h available before the
Dec 6 freeze, so about 5 h of slack. HARD-002 and INFRA-004 cannot meet their
written acceptance for SG-08 and execution; they are marked open, not Accepted.

Verified 2026-10-13 from official sources (details in ADR-018): Lambda synchronous
payload 6 MB; Python 3.13 base image on Amazon Linux 2023 with the SDK documented
as part of the runtime (container image presence not tested because the Docker
daemon is not running); aarch64 wheels exist for the locked `psycopg-binary`,
`cryptography` and `pydantic-core`; a Cognito user pool domain is required for the
OIDC authorize endpoint (cost of a prefix domain not stated); RDS IAM database
authentication supports Aurora PostgreSQL 11 to 17 (Serverless v2 not stated).
Open: Aurora Serverless v2 and IAM authentication, token signing without a network
call, the 4 MiB cap against base64 expansion, Cognito domain cost and user pool
tier, `boto3` in the container base image, the execution-job reaper, SG-08.

Next action: INFRA-006 (production composition root and shared engine), the
owner's INFRA-003 database provider decision, and the first apply of the bootstrap,
network and data plane under the local-credential exception.

## INFRA-002 stage 4 of 4: compute, API, guest demo and Cognito — 2026-10-13

**Status:** Implemented on branch `feat/infra-002-compute-api`, not yet merged.
Terraform code and documentation only: no `terraform plan` or `apply`, no AWS
credentials, no AWS resource and no spend. All four INFRA-002 stages are
implemented; INFRA-002 is **not Accepted** because its criterion needs an apply.

Delivered: `infra/modules/compute_api` with four Arm Lambda container functions
in the VPC (image URIs without defaults; timeouts 29, 15, 300 and 60 s;
non-secret environment variables only), SQS event source mappings (batch 1,
`ReportBatchItemFailures`, maximum concurrency 2; the execution trigger and the
executor enable flag are off because SG-08 is not met), ECR repository policies
for Lambda pulls scoped to this deployment's functions, an HTTP API with a Lambda
proxy integration (rate 5/s, burst 10, access logs without headers), a CloudFront
distribution with Origin Access Control serving only `publications/` from the
private demo bucket (bucket policy statement scoped to the distribution ARN;
Block Public Access stays on), and a Cognito owner user pool with a public client
and no domain. Checkov: 300 passed, 0 failed, 44 skipped (15 new, confirmed
necessary). No conflict with ADR-005, ADR-006, ADR-008 or ADR-017.

Step 0 findings: the API validates Cognito tokens itself, so no API Gateway
authorizer is used; INFRA-002 owns the user pool. The repository has no Lambda
handlers (adapters needed) and reads `DATABASE_URL` and the model keys from the
environment, so they are not set and the functions cannot serve real work yet.
Open: adapters, secrets (INFRA-003 for `DATABASE_URL`), images, frontend hosting
and OAuth domain, Aurora resume vs the 30 s API limit, the parser enqueue path,
SG-08 (INFRA-004), plan-role read access (INFRA-005). Next action: Lambda
adapters and secret handling in the application, then the first apply under the
local-credential exception.

## INFRA-002 stage 3 of 4: data plane — 2026-10-13

**Status:** Implemented on branch `feat/infra-002-data-plane`, not yet merged.
Terraform code and documentation only: no `terraform plan` or `apply`, no AWS
credentials, no AWS resource and no spend.

Delivered: `infra/modules/data_plane` with ECR repositories for the API,
parser, general worker and executor (immutable tags, scan on push, AES256,
keep five images); `parser`, `general` and `execution` SQS queues with DLQs
(SSE-SQS, visibility 6 x function timeout: 90 s, 1,800 s assumed, 360 s;
`maxReceiveCount` 5; retention 4 days and 14 days); a private data bucket
(`quarantine/`, `accepted/`, `exports/`) and a private guest-demo bucket
(`publications/`), each with public access block, versioning, SSE-S3, a
TLS-only policy and noncurrent-version expiry; 14-day log groups; and one
execution role per function class scoped to exact ARNs and prefixes, with
`AWSLambdaVPCAccessExecutionRole` as the only wildcard-resource policy. The
parser security group gains its only egress rule: HTTPS to the S3 gateway
endpoint prefix list. Checkov: 276 passed, 0 failed, 29 skipped (20 new,
confirmed necessary). No conflict with ADR-005, ADR-006, ADR-008 or ADR-017.

Owner decision (2026-10-13): a single compute Availability Zone is accepted;
the ADR-017 open item is closed, with the risk and the managed NAT gateway
fallback recorded. Open: the general worker timeout assumption, ECR pull and
CloudFront access (stage 4), the executor secret (INFRA-004), plan-role read
access (INFRA-005). Next action: INFRA-002 stage 4 (Lambda functions, API
Gateway, CloudFront).

## INFRA-002 stage 2 of 4: NAT instance — 2026-10-13

**Status:** Implemented on branch `feat/infra-002-nat-instance`, not yet
merged. Terraform code and documentation only: no `terraform plan` or `apply`,
no AWS credentials, no AWS resource and no spend.

Delivered: a public subnet, internet gateway and public route table in
`infra/modules/network`, and `infra/modules/nat_instance`: a t4g.nano from the
AL2023 arm64 SSM parameter, configured at first boot by `user_data` (IP
forwarding and MASQUERADE for the egress-compute subnet only), on a persistent
network interface with the source/destination check off that holds the Elastic
IP and is the egress default route target; IMDSv2 required, encrypted gp3 root
volume, `standard` CPU credits, simplified automatic recovery at its default,
no key pair or SSH, and an instance profile with only
`AmazonSSMManagedInstanceCore`. The NAT security group allows HTTPS in only
from the egress-compute security group and HTTPS out. Replacement is explicit
through `nat_replacement_generation`, with a monthly runbook. The parser route
table still has no routes. Price List figures are unchanged on 2026-10-13:
3.07 + 0.64 + 3.65 = about 7.36 USD per month. Checkov: 121 passed, 0 failed,
9 skipped (two new, both documented).

Open: the runbook is unexecuted; the plan-only role cannot yet read EC2, IAM or
the SSM parameter (INFRA-005); SG-08 is not met (INFRA-004); single-AZ
acceptance (owner). Next action: INFRA-002 stage 3 (Lambda functions).

## INFRA-002 stage 1 of 4: network module — 2026-10-13

**Status:** Implemented on branch `feat/infra-002-network`, not yet merged.
Terraform code and documentation only: no `terraform plan` or `apply`, no AWS
credentials, no AWS resource and no spend.

Delivered: `infra/modules/network`, called from `infra/environments/production`
with the Region set to us-east-1 in the example variables and all CIDRs and the
Availability Zone supplied as variables. It creates one VPC, an egress-compute
subnet and a parser subnet in one AZ, separate route tables (the parser table
has no route beyond local and the S3 gateway endpoint, enforced by
`route = []` and a postcondition), an S3 gateway endpoint on both tables, a
parser security group with no rules, an egress-compute security group allowing
only outbound TCP 443, and a default security group with every rule removed.
Network ACLs stay default and VPC flow logs are off (HARD-001). Every resource
is free per the Amazon VPC User Guide (read 2026-10-13); no public IPv4, NAT,
internet gateway, interface endpoint or Elastic IP is created. Checkov: 77
passed, 0 failed, 7 skipped (three new network suppressions with reasons).

Deferred by owner decision (2026-10-13): the two database subnets and the
database security group move to INFRA-003, because the ADR-005 database gate
also covers database connectivity resources. Open: SG-08 executor egress (not
met; INFRA-004), plan-role read access for EC2 (INFRA-005), AZ confirmation
before apply. Next action: INFRA-002 stage 2 (NAT instance and default route).

## ADR-017 network egress and database connectivity accepted — 2026-10-13

**Status:** Recorded on branch `docs/adr-network-egress`; documentation only.
No Terraform, workflow, test or code change, no AWS resource and no spend.

[ADR-017](adr/ADR-017-network-egress-and-database-connectivity.md) is Accepted
by the owner: Lambda container images on Arm in us-east-1, one compute
availability zone (database subnet group across two), a t4g.nano NAT instance
in `standard` credit mode with simplified automatic recovery (about 7.36 USD per
month: instance 3.07, gp3 0.64, public IPv4 3.65), a parser subnet with no egress
route, an S3 gateway endpoint, a direct database connection without RDS Proxy,
the guest demo as a static snapshot, and the CloudFront certificate in
us-east-1. Rejected: IPv6 egress-only (revisit when Cognito documents IPv6 and
SDK dual-stack is proven) and the RDS Data API; the managed NAT gateway (about
36.50 USD per month before data) is the fallback.

Not decided: the database provider (ADR-005 gate; INFRA-003). Open: auto-pause
with idle pooled connections (`idle_session_timeout` exists as an Aurora
PostgreSQL parameter; its effect on pausing is undocumented), resume latency
against the 30-second HTTP API limit, SG-08 executor egress control (not met;
INFRA-004), the NAT patching and replacement procedure, and single-AZ
acceptance. The validation table holds planned conditions only. Next action:
INFRA-002.

## INFRA-001 accepted; INFRA-005 added — 2026-10-12

**Status:** Recorded on branch `docs/infra-001-acceptance`; documentation only.
No code, workflow, Terraform, fixture or pricing change, no `terraform plan` or
`apply`, no AWS resource and no spend.

INFRA-001 is Accepted against its criteria: `fmt`, `validate` and the Checkov
policy scan pass on the required check `terraform-validate` (PR #172, run
38324750350), and no secret can reach state inputs. Not met and now owned by
the new P0 item INFRA-005 (plan and apply path, 4 h): TM-IAM-005 protected
environments, and TM-DATA-007 plan review, protected production environment and
least-privilege deploy role. Until INFRA-005 is accepted, only owner applies
with local credentials are allowed.

[INFRASTRUCTURE.md](INFRASTRUCTURE.md) now matches advisory GHSA-69fq-xp46-6x23
(`setup-trivy` tags replaced with malicious commits; malicious Docker Hub
images v0.69.5 and v0.69.6 on 2026-03-22) and records list prices for
us-east-1, us-east-2 and sa-east-1 from the AWS Price List read 2026-10-12. The
previously quoted NAT gateway and public IPv4 rates still match. Next action:
INFRA-002 (Region and compute service) and INFRA-003 (database provider);
INFRA-005 before the first CI-driven apply.

## INFRA-001 stage 3 of 3: IaC policy scan — 2026-10-12

**Status:** Implemented on branch `feat/infra-001-policy-scan`, not yet merged.
Workflow, Terraform comments and documentation only: no AWS credentials, no
`terraform plan` or `apply`, no AWS resource and no spend. All three INFRA-001
stages are implemented; INFRA-001 is not yet Accepted.

Delivered: Checkov 3.3.20 (PyPI, Apache-2.0) runs in the existing
`terraform-validate` job through the repository's pinned uv on Python 3.12, so
the required check name is unchanged. Without a platform API key Checkov
reports no severities, so the job fails on any failed check. A local run gave
56 passed, 0 failed and 4 skipped; the four inline suppressions on the state
bucket (KMS default encryption, access logging, cross-Region replication, event
notifications) carry written reasons and are listed in
[INFRASTRUCTURE.md](INFRASTRUCTURE.md#iac-policy-scan). Trivy was not chosen:
its release and action tags were compromised in March 2026
(GHSA-69fq-xp46-6x23) and it would add a new action or binary. tfsec is
superseded by Trivy.

Verified 2026-10-12: `terraform-validate` is a required status check of
ruleset `19300108`, from the owner's API capture corroborated through the
public API ([evidence](evidence/github-ruleset-2026-10-12/README.md)). The scan
step has not yet run on GitHub.

Open: Region, compute service (INFRA-002), database provider (INFRA-003), the
GitHub plan environment and plan-only job, budgets and alarms (HARD-003), the
first apply, and S3 access logging (revisit in HARD-001). Next action: INFRA-001
acceptance review, then INFRA-002.

## INFRA-001 stage 2 of 3: Terraform CI validation — 2026-10-12

**Status:** Implemented on branch `feat/infra-001-ci-workflow`, not yet merged.
Workflow and documentation only: no AWS credentials, no OIDC, no `terraform
plan` or `apply`, no AWS resource and no spend. The new workflow has not yet run
on GitHub.

Delivered: `.github/workflows/terraform-ci.yml` (workflow `terraform-ci`, job
`terraform-validate`) on every pull request without a path filter, with
`contents: read`, per-ref concurrency, commit-pinned `actions/checkout` v6.0.2
(unchanged from `application-ci.yml`) and `hashicorp/setup-terraform` v4.0.1
with Terraform 1.16.5 and the wrapper disabled. It checks the Terraform version,
`fmt`, lock-file presence, `init -backend=false`, that `init` changed no lock
file, and `validate` for both roots. Dependabot gains `github-actions` and one
`terraform` entry per root. See [INFRASTRUCTURE.md](INFRASTRUCTURE.md) and
[REPOSITORY_GOVERNANCE.md](REPOSITORY_GOVERNANCE.md).

Pending owner action: add `terraform-validate` to the required status checks of
the GitHub ruleset; it is not required yet. Unverified: Dependabot's documented
Terraform support stops at 1.15.x while the repository pins 1.16.5, and whether
it updates `.terraform.lock.hcl` for Terraform. Next action: INFRA-001 stage 3
(plan-only job after the account, OIDC provider and protected environment
exist), then INFRA-002.

## INFRA-001 stage 1 of 3: Terraform foundation code — 2026-10-12

**Status:** Implemented on branch `feat/infra-001-terraform-foundation`, not yet
merged. Code and documentation only: no AWS account or credentials, no
`terraform plan` or `apply`, no AWS resource and no spend. Details and dated
sources are in [INFRASTRUCTURE.md](INFRASTRUCTURE.md).

Delivered under `infra/`: a `bootstrap` root (local state) for the state bucket
with versioning, SSE-S3, public access block, TLS-only policy and
noncurrent-version expiry; `naming` and `github_oidc_plan_role` modules; and an
`environments/production` root with a partial S3 backend using native lock
files (DynamoDB locking is deprecated), an account guard, a `region` variable
without a default, and a GitHub OIDC provider with a plan-only role whose trust
requires an exact repository-and-environment `sub`. Terraform is constrained
to `>= 1.16.5, < 2.0.0` (1.16.5 is the newest stable release) and the AWS
provider to `>= 6.68.0, < 7.0.0`, locked to 6.68.0 for `windows_amd64` and
`linux_amd64`. No database or compute resource exists (ADR-005 gates).
`INFRASTRUCTURE.md` records the ADR-005 verification-gate checklist as charge
structures with dated official sources; it is not a cost projection.

Open: Region, compute service (INFRA-002), database provider (INFRA-003), the
GitHub plan environment and workflow, and IaC policy scanning in CI. Next
action: INFRA-001 stage 2.

## ADR-005 accepted narrowly — 2026-10-10

**Status:** Recorded on branch `docs/accept-adr-005`; documentation only. No
code, workflow, fixture, test or pricing change, no provider call, no AWS
resource and no spend, and no price, version or benchmark claim.

[ADR-005](adr/ADR-005-aws-serverless-and-database.md) is Accepted for: AWS,
Terraform, a managed container-based application tier, the PostgreSQL plus
pgvector interface, and local Docker Compose PostgreSQL. The production
PostgreSQL provider and the API/worker compute service are still open. Gates:
no production database resource until the provider is recorded in an ADR-005
amendment or a new ADR; INFRA-002 records the compute choice with dated AWS
documentation and pricing; the INFRA-001 and INFRA-003 checklists verify NAT or
egress cost, private connectivity to an external provider, and idle charges
against current official documentation. The validation table remains planned
acceptance conditions with no executed evidence. Next action: INFRA-001.

## Backlog housekeeping and OBS-003 deferral — 2026-10-10

**Status:** Recorded on branch `docs/backlog-housekeeping`; documentation only.
No code, workflow, fixture, pricing or test change, no provider call and no
spend.

OBS-003 (B1/v1 reference run and ablations) is deferred and resumable, not
done: no independent reviewer is available; internal review mode needs the
owner's own primary labels, holdout-access records and a candidate freeze; the
development split cannot measure accuracy (ADR-015 amendment); and the B1
candidate executor stays disabled. The existing B1 assembly, internal review
mode and executor contract are kept. Provider-comparison results are not B1, B2
or gate evidence. Next action: accept ADR-005, then INFRA-001; SKEL-007 is
unstarted; HARD-001 to HARD-004 follow.

## Informed-v4 provider comparison recorded — 2026-10-09

**Status:** Recorded on branch `docs/v4-comparison-report`; documentation and a
report script only. No new provider call; the runs below were made earlier
from commit `93889012`. Results are design-set, internally reviewed,
`results_not_independently_validated`, catalog-selection results and are never
B1, B2 or gate evidence. Details:
[provider comparison](EVALUATION_V4_PROVIDER_COMPARISON.md) and the
[ADR-016 amendment](adr/ADR-016-objective-fixture-v4-provider-comparison.md#amendment--live-results-2026-10-09).

Runs: two OpenAI probes, one smoke run per provider, two full runs per provider;
all calls succeeded; total spend 2.408122 USD. Full runs (four discriminating
checks, passed of applicable): Claude 25 of 27, 26 of 31, 23 of 27, 28 of 31;
OpenAI 27 of 27, 30 of 31, 24 of 27, 30 of 31; identical selections in both runs
per provider (n = 31). Cost per full run 0.649638 and 0.650938 USD (Claude),
0.406144 and 0.408954 USD (OpenAI), a tokenization difference at equal list
prices. Resolved: explicit cache mode accepted with zero cache tokens, model
string `gpt-6.1-sol`, reasoning tokens reported, outputs far under 4,096, OpenAI
calibration 0.4482 to 0.4700 (2.1 retained). New tooling:
`scripts/report_informed_v4_comparison.py` verifies run folders against their
provenance, a rebuild and a re-score before rendering. Run artifacts stay
outside the repository; no evidence convention exists for them.

## v4 and OpenAI provenance and workflow support — 2026-10-08

**Status:** Implemented on branch `feat/v4-openai-workflow`, not yet merged.
Tooling only: no provider call, no spend, no quality, cost or latency result.
Details are in the
[ADR-016 amendment](adr/ADR-016-objective-fixture-v4-provider-comparison.md#amendment--provenance-and-workflow-pr-4-2026-10-08)
and the [runbook](C1_EVALUATION_RUNBOOK.md#informed-v4-runs).

Delivered: informed provenance accepts Claude on v3 or v4 and OpenAI O1/v1 on
v4 only, with the v4 fixture and OpenAI pricing pinned, exact per-provider
ledger fields and cross-provider refusals (v3 Claude output byte-identical to
before); the provider-comparison workflow gains `informed-v4` for both providers
(per call 0.11 USD; smoke 0.88 and development 3.41 USD, each also a cap) and a
`probe` scope for OpenAI only (EVAL-111, one call per dispatch, 0.11 to 0.22
USD), with OpenAI refused for `b0` and `informed`, its own `openai-evaluation`
environment and run step, and a job summary showing only the four
discriminating checks. Seven existing workflow tests had source-text pins
updated; existing provenance tests pass unmodified.

Not verified: GitHub's resolution of the provider expression in the job
environment name until the first dispatch. Next action: create the
`openai-evaluation` environment and `OPENAI_API_KEY` secret, merge, then the
separately authorized OpenAI probe (two dispatches).

## OpenAI informed adapter and factory (O1/v1) — 2026-10-08

**Status:** Implemented on branch `feat/openai-informed-factory`, not yet merged.
Tooling only: no provider call, no spend, no quality, cost or latency result.
Details and the verified documentation facts (with URLs) are in the
[ADR-016 amendment](adr/ADR-016-objective-fixture-v4-provider-comparison.md#amendment--openai-adapter-pr-3-2026-10-08).

Delivered: the verified `gpt-6.1-sol` pricing input (input 2, cached 0.10,
cache writes 2.50, output 10 USD per million; 272,000-token short-context
threshold) and a strict loader; the pinned Responses adapter
(`openai_informed_evaluation_adapter.py`: same developer text, user text and
schema bytes as the Claude path, effort `medium`, 4,096 output tokens,
`store: false`, `service_tier: "default"`, explicit caching with no
breakpoints, fail-closed on cache usage, tier, model, status, refusal and
output shape); the spend-controlled factory (worst case and failed calls at the
2.50 USD cache-write rate, successful calls at 2 and 10 USD, ledger provider
`openai` with `reasoning_tokens`); and an additive, default-off change to
`evaluation_spend_control.py` (optional worst-case rate and extra ledger fields).
The Claude factory, `informed_baseline.py` and its four pins, `model_gateway.py`,
`c1_evaluation_model.py` and all fixtures are unchanged; the existing Claude
tests pass unmodified, and a test pins the pre-change ledger bytes.

Still unverified until the probe: explicit cache mode acceptance and zero cache
tokens, whether 4,096 output tokens suffice at `medium` (OpenAI recommends
reserving 25,000), OpenAI's characters-per-token ratio, reasoning-token
reporting and the reported model string. Provenance and the workflow still
accept only Anthropic and v3. Next action: provenance and workflow pull request,
then the separately authorized OpenAI probe.

## Fixture evaluation-corpus/v4 built — 2026-10-08

**Status:** Implemented on branch `feat/fixture-v4`, not yet merged. Fixture and
tooling work only: no provider call, no spend, no quality, cost or latency
result. Details are in the
[ADR-016 amendment](adr/ADR-016-objective-fixture-v4-provider-comparison.md#amendment--fixture-v4-built-2026-10-08).

Delivered, in four commits: the owner's objectives file
(`evaluation-objectives.v4.yaml`, objective text verbatim from the owner, no
model drafting) and internal review record (`evaluation-v4-review.v1.yaml`,
objective SHA-256 values, 18 keep and 9 repair decisions, C-3 confirmed, C-4 not
applicable, negative-control confirmations, smoke list); the generator
`evaluation_objective_benchmark.py` and `evaluation-cases.v4.yaml` (SHA-256
`e79a1a5f771456680a0093d10f8b6f300616dd4f254cc445b86c3769a5daad8d`; 31
development cases, EVAL-101 to 127 plus negative controls EVAL-128 to 131; 0.11
USD per case from the largest prompt, EVAL-111, 43,253 characters, at the 2.50
USD input rate); new tests for pins, composition, every leakage rule, the
no-ambiguity property, reference derivability, review-record hashes, budget and
sentinel prompts; and the fixtures README section. The case model, loader,
scorer, runner, informed prompt and its pins, catalog, B1 code, workflows, v1 to
v3 and the pricing files are unchanged.

Known limitations: results remain design-set, internally reviewed,
`results_not_independently_validated`, and never B1, B2 or gate evidence; policy
cases fail the side-effects check by construction; negative controls carry
evidence only through the unexpected-ID and boundary checks. The workflow and
`informed_run_provenance.py` accept only v3, and the informed per-call guard is
0.10 USD, so v4 cannot be run yet. Next action: the OpenAI path and workflow
changes under their own review, then the probe and smoke runs, each separately
authorized.

## Objective-bearing fixture v4 decided (ADR-016) — 2026-10-05

**Status:** Recorded on branch `docs/adr-016-fixture-v4`; documentation only.
No code, fixture, workflow, pricing or test change, no provider call and no
spend. Decisions are in
[ADR-016](adr/ADR-016-objective-fixture-v4-provider-comparison.md); the owner
procedure is in [EVALUATION_V4_LABEL_REVIEW.md](EVALUATION_V4_LABEL_REVIEW.md).

Decided: `evaluation-corpus/v4`, generated from v3 development cases only (no
validation or holdout content read; v4 has no release split), with a
hand-written owner objective appended to `user_request` after `Objective:` and
the scenario suffix dropped. The case model, loader, scorer, runner, informed
executor, catalog, B1 code and `informed-single-prompt/v1` with its four pins
are unchanged; a new case field was rejected because the case hash uses
`asdict(case)`. No model writes or suggests objective text. Composition: 27
(group, required-ID) pairs from six of the ten development groups, plus 4
negative controls, 31 cases (group table in ADR-016); non-derivable anchors
repaired in v4 references; the EVAL-055 pair dropped; two further reference
items (C-3, C-4) corrected only if the owner review confirms them; finalized in
the owner review record. Leakage rules (on objectives and any replaced request
text) and the no-ambiguity property (on the full request plus artifacts and
overlays) are enforced by tests in the fixture pull request. On negative
controls, required IDs and references are reported as not applicable. Per-case budget uses the 2.50 USD per million OpenAI cache-write
rate until a probe shows zero cache tokens (estimate about 0.11 USD, computed in
the fixture pull request). Run order: OpenAI 2-call probe, one 8-case smoke run
per provider, two full runs per provider, each separately authorized and under
the 6.00 USD hard maximum. Results remain design-set, internally reviewed,
`results_not_independently_validated`, and never B1, B2 or gate evidence.

Unverified: whether v4 keeps v3 case IDs (decided in the fixture pull
request). Next action: owner
label review and objectives, then the v4 fixture pull request; the OpenAI path
and workflow changes follow under their own review.

## Informed Claude smoke run and development-split finding — 2026-10-05

**Status:** Recorded on branch `docs/informed-smoke-findings`; documentation only.
No code, workflow, fixture, pricing or configuration change and no provider call
in this change. The run is a development-split, catalog-selection result and is
not B1, B2 or gate evidence. Decisions are in the
[ADR-015 amendment](adr/ADR-015-informed-baseline-development-comparison.md#amendment--informed-smoke-run-result-and-development-split-finding-2026-10-05).

Run (commit `7f5c0946807d782bfae6652f57611c672df10aaa`, fixture v3 SHA-256
`8511b573d57e24436a705cb119b4c2db47b5883bdcbb9f498d3adfc5e35b69ae`): 8 calls, all
succeeded; 175,352 micro-USD (0.175352 USD); calibration ratios 0.7015 to 0.8293;
output 82 to 725 tokens; provenance v2 with `b1_evidence` false and the four
pinned hashes matching. Discriminating checks: required IDs 5 of 8, no
unexpected IDs 2 of 8, source references 6 of 8, boundary 6 of 8 (19 of 32); only
EVAL-013 passed overall, and the three policy cases fail side effects by
construction.

Finding: 59 of the 60 development cases share their model-visible inputs with
another case that expects a different answer (10 groups on v1, v2 and v3; the
only visible difference is the scenario number). A scenario-blind executor can
match at most 16 of 60 on the required-and-unexpected ID checks, so accuracy from
this split is not a model comparison. Reference grammar, boundary selection,
over- and under-selection, validity, cost and token use still carry signal. The
26 IDs selected (5 expected) across the smoke cases fit unscoped requests; the
policy cases 043 and 058 are defensible readings; EVAL-055's label is a probable
fixture defect. Root-cause lead: the plan's per-case `objective` is absent from
the loader and fixtures; whether deliberate is not recorded. Not verified: B1
behavior and release-split behavior.

Decisions: no development-split model comparison on v1, v2 or v3; no
`informed-single-prompt/v2`. **OpenAI informed work is paused** because the
development split cannot support a model comparison, so a paid `gpt-6.1-sol` run
would produce scores that cannot be interpreted as accuracy. A fixture version
whose requests identify the issue (for example a human-written per-case
objective, with reviewed labels and a new budget derivation) is an open
decision, not planned work. The runbook and the benchmark README now carry the
warning.

## Claude informed-run support — 2026-10-05

**Status:** Implemented on branch `feature/informed-claude-run`, not yet merged.
This is tooling acceptance, not evaluation evidence. No provider call has been
made and no spend has been authorized; no quality, cost, or latency result is
claimed. Decisions are recorded in the
[ADR-015 amendment](adr/ADR-015-informed-baseline-development-comparison.md#amendment--claude-informed-run-support-2026-10-05).

Delivered, in four commits: a provider-neutral spend core
(`evaluation_spend_control.py`) and a Claude informed model factory on the
unchanged C1/v1 adapter (ledger `informed-call-ledger/v1` with a per-call
calibration ratio; Claude calibration 2.1 characters per token, 15 percent
tolerance); `evaluation-run-provenance/v2` and its recorder, which pin the
developer-text, prompt-config and schema hashes and refuse failed or
mismatched ledgers (B1 assembly rejects v2); a `baseline` input (`b0` or
`informed`, default `b0`) on the provider-comparison workflow with a per-call
guard map (b0/anthropic 0.09 USD, informed/anthropic 0.10 USD) and informed
scope budgets of 0.80 USD (smoke) and 6.00 USD (development), b0 passing the
same run arguments as before and OpenAI refused for both baselines; and a
[runbook section](C1_EVALUATION_RUNBOOK.md#informed-baseline-smoke-run) for the
first informed smoke run (worst case 0.5234 USD, expected about 0.18 to 0.19
USD). `c1_evaluation_model.py`, the v1 provenance recorder, `naive_baseline.py`,
B1, `model_gateway.py`, the fixtures, the pricing file, and the smoke and release
workflows are unchanged. Local `python scripts/tasks.py ci` and the CI Bandit
command passed at each stage.

Known limitations: at most 5 of the 8 smoke cases (3 are policy cases) and 28
of the 60 development cases can pass overall, so results are reported by
discriminating check. The workflow defaults are the b0 values, so an informed
run must enter `baseline`, 0.10 and 0.80 explicitly (the guard refuses an
informed smoke run with the b0 run limit). Two contract tests that pinned the
old workflow source text (the input set and the single per-call constant) were
updated; the behavioral b0 tests are unchanged. Known debt: the spend machinery
is duplicated between `c1_evaluation_model.py` and `evaluation_spend_control.py`;
any prompt, config or schema change needs a version and pin bump; the workflow
guard falls back to `b0` when `BASELINE` is absent, to be removed once the test
helper sets it; the workflow's OpenAI comments predate the `gpt-6.1-sol`
decision and are to be rewritten in the OpenAI pull request. OpenAI cache
handling, the 4,096-token cap and the effort mapping remain unverified. Next
action: merge, then the informed smoke run per the runbook, and record its
calibration ratios, total cost and output-token range.

## Informed-baseline prompt, executor, and fixture v3 — 2026-10-05

**Status:** Merged to `main` (PR #151). This is tooling and fixture work, not evaluation evidence. No provider
call has been made, no spend has been authorized, and no quality, cost, or
latency result is claimed. Decisions are recorded in
[ADR-015](adr/ADR-015-informed-baseline-development-comparison.md), building on
ADR-013 and ADR-014.

Delivered, in three commits: ADR-015; the `informed-single-prompt/v1` baseline
(`baselines/informed-single-prompt.v1.yaml` and `informed_baseline.py`), a
one-call, no-retrieval executor with a static developer text (four boundary
codes, the hash-form reference grammar with non-answer examples, and the 19
ground-truth catalog entries rendered from catalog fields only), one JSON Schema
shared by both providers, and strict local output validation, covered by
fake-model tests only; and `evaluation-corpus/v3`, which is v2 with hash-form
source references everywhere (the colon locator kind in EVAL-001, 061, and 081,
45 `##` references, and one doubled artifact prefix are repaired) and a 0.10 USD
per-case budget (largest informed prompt 43,197 characters, 20,570 estimated
input tokens, worst case 0.08210 USD, plus 10 percent, rounded up to the cent).
v1 and v2 bytes are unchanged and their SHA-256 values are pinned by tests. B0
and `naive_baseline.py`, B1, `model_gateway.py`, `c1_evaluation_model.py`, the
provenance code, the workflows, and the pricing file are unchanged. Local
`python scripts/tasks.py ci` passed at each stage.

Known limitations: the task is catalog selection, not issue discovery, and the
development split was used to design the prompt, so a development score is a
design-set result; release cases copy development templates, so validation and
holdout would not be independent (and are not run); results are never B1, B2, or
gate evidence. At most 28 of 60 development cases can pass overall (15 policy
cases fail the side-effects check, and 17 cases expect anchors that cannot be
derived from the documents; the two groups do not overlap), so reporting must use
discriminating checks, not "cases passed". There is no OpenAI adapter, factory,
pricing file, provenance support, or workflow path yet. Still unverified until a
live probe: that OpenAI explicit cache mode with no breakpoints is accepted and
yields zero cache tokens, that a 4,096-token output cap (which includes hidden
reasoning) is enough for `gpt-6.1-sol` at `medium` effort, that `medium` means
comparable effort on both providers, the OpenAI tokenizer ratio against the 2.1
characters-per-token estimate, and whether Anthropic reports thinking tokens
separately. Next action: provider factories, OpenAI pricing and provenance, and
workflow support under their own review, then 8-case smoke runs per provider.

## C1/v1 provider-comparison evaluation tooling — 2026-10-04

**Status:** Merged to `main` (PR #149). This is tooling acceptance, not
evaluation evidence. One live smoke run has been made (8 calls, all succeeded,
0.162 USD charged, score 0 of 8; see the ADR-014 amendment); it is not a model
comparison and no quality or latency result is claimed. Decisions are recorded in
[ADR-014](adr/ADR-014-c1-budgeted-provider-comparison-evaluation.md), building
on ADR-013 (Claude as a second provider).

Delivered, in five commits: the budgeted `evaluation-corpus/v2` fixture (0.09
USD per case; v1 unchanged and hash-pinned); a C1/v1 B0 model factory with an
explicit versioned pricing input (Sonnet 5.5, 2 USD input and 10 USD output per
million tokens, standard global routing, source
<https://platform.claude.com/docs/en/about-claude/pricing>, verified
2026-10-04), per-call and per-run spend limits, a 15 percent input-token
calibration check, and a content-free call ledger; a per-run provenance file
declaring `b1_evidence: false`; a `workflow_dispatch`-only comparison workflow
(smoke or development scope, 6.00 USD hard maximum, `c1-evaluation`
environment); and a first-run [runbook](C1_EVALUATION_RUNBOOK.md). B0, B1, the
OpenAI adapter, the shared runner, and the existing smoke and release workflows
are unchanged. Local `python scripts/tasks.py ci` passed at each stage.

Known limitations: the shared runner continues queued cases after a failure and
writes no report (all providers; C1 latches closed); spend limits are per
invocation, so total spend is the sum of ledgers; the OpenAI comparison path is
locked until an OpenAI spend-limited model and provenance support exist, and
the external B0 factory's model is unidentified; the 2.1 characters-per-token
estimate was measured on Markdown/text and is checked per call (the live run
measured 65 to 77 percent of it). The B0 score's overall `passed` is false for
every model: the B0 prompt supplies no boundary codes, ground-truth catalog, or
locator suffix, and B0 fixes one model call while the policy cases expect none,
so B0 scores are not a model comparison, development scope should not be run
with B0, and the workflow reports the score without gating. A fixture locator
inconsistency (colon vs hash form) is recorded in ADR-014 and is fixed in
`evaluation-corpus/v3` (ADR-015). The existing
`evaluation-smoke.yml` cannot pass its preflight with the zero-budget v1
fixture (ADR-014).

The workflow now refuses a per-call limit above 0.09 USD (the first run used
0.49 by operator mistake). A meaningful provider comparison needs a candidate prompt
beyond B0.

## EVAL-008 internal benchmark review implementation — 2026-10-02

**Status:** Accepted on main through PR #143 (merge commit
`a03aca2f705ae6cb390b72ba5bc1d22a84ecf88a`). This is an implementation
acceptance, not release evidence. The v2 release-review manifest declares
internal or independent review mode. Internal mode requires an explicit
disclosure, complete primary
labels and selection provenance, candidate freeze, and recorded access to
selected holdout cases. It rejects independent or custody claims and holdout
tuning. Independent mode retains the selected 10 validation and 10 holdout
reviews and adjudication checks. The release preflight validates manifest
content. The release workflow binds the manifest candidate SHA to the checked-out
commit and uploads a hashed verification record with the mode and disclosure.
B1 artifact v2 serializes the mode and disclosure while requiring the existing
quality, security, and cost gates.

Windows local CI passed with 778 tests passed and 75 skipped. At PR head
`79013123ea68778966f6b1838f548666e9b1a6fc`, GitHub docs-validation and
application CI passed, including quality, security scans, security harness,
migration check, and parser-worker isolation.

The access validator checks supplied records; it cannot prove that an access
was omitted from the log. No actual release-review evidence or benchmark run
was created by this implementation. Next: collect genuine primary-label
provenance and holdout-access records before attempting a B1 reference run;
candidate execution and a protected release evaluation remain separate gates.

## Path 1 internal benchmark governance decision — 2026-10-01

The project owner selected internally governed benchmark operation when
occasional external review or custody is unavailable. External review and
custody remain desirable, but are not prerequisites for internal evaluation or
an explicitly limited portfolio release. Any result without qualifying
independent review must be identified as not independently validated.

This decision preserves benchmark provenance, label completeness, candidate
freeze, holdout-access recording, and deterministic security gates. It does not
claim that internal owner review is independent or that the current code
supports the new mode.

**Next implementation:** EVAL-008, to add the explicit internal review mode to
the validators and B1 reference assembly. OBS-003 remains downstream until
EVAL-008 is implemented and validated; an immutable B1/v1 reference run is
still required before routing ablations.

No reviewer evidence, candidate execution, B1 reference artifact, or release
gate was created or passed by this decision.

## OBS-003 B1 candidate-executor contract -- 2026-09-22

**Status:** Implemented and locally validated on
`feat/obs-003-b1-candidate-executor`; not merged and not authorization for B1
execution.

Issue #136 now defines the fail-closed
`ai_qa_copilot_api.b1_candidate_executor:create_b1_candidate_executor`
contract. Its versioned, canonical configuration binds executor identity,
candidate-output schema, exact `case_id` to review-subject mapping, cost,
side-effect limits, and a deterministic SHA-256 configuration hash.

Candidate output is non-empty UTF-8 text written exclusively outside the
repository and bound by a content-free receipt. It is intentionally excluded
from `evaluation-run/v1` reports. The entry-point factory remains disabled and
raises unless a future, separately approved implementation supplies an adapter,
configuration, and external output location.

The current `evaluation-cases/v1` fixture declares zero cost and zero values
for every `side-effects/v1` field. The contract therefore rejects non-zero
cost or side effects; this is an incompatibility boundary for a future live B1
candidate, not a claim that such a candidate is free or has no effects.

Focused local validation passed Ruff formatting and checks, mypy, and 14
pytest tests covering mapping, budget rejection, external exclusive output,
content-free reports, and the disabled factory.

This does not make a provider or network call, execute a B1 candidate, produce
candidate evidence, create a review packet, label, attestation, adjudication,
release-review manifest, B1 reference artifact, B2 route, retrieval-path
change, or deployment.

Next: review and merge the contract capability. A separate approved
candidate-execution request must then identify the real adapter, provider or
model, versioned configuration, non-zero limits if applicable, authorized
operator, and external retention controls before any B1 execution.

## OBS-003 EG-09 review-evidence capture implementation -- 2026-09-20

**Status:** Implemented and locally validated on
`feat/obs-003-eg-09-review-capture`; not merged and not EG-09 evidence.

The repository now provides immutable reviewer-packet construction and a CLI that
writes content-bearing packets only outside the repository. Primary packets bind
the exact candidate-output SHA-256; independent packets exclude candidate output.
New review records persist the capture-schema version and packet SHA-256, enforced
by the review-packet binding migration and validation rules.

`docs/REVIEW_EVIDENCE_CAPTURE.md` defines the coordinator and reviewer procedure,
including source-hash verification, ground-truth separation, reviewer
independence, and the rule that packets, labels, and reviewer identities must not
be committed.

Focused local validation passed: Ruff format left 10 files unchanged, Ruff check
passed, mypy passed for four source files, and the OBS-003 test scope passed
**49 tests with 1 skipped**. The skipped integration test remains optional only
when no isolated PostgreSQL database is supplied.

This is operational preparation only. No real candidate output, reviewer packet,
attestation, primary or independent label, adjudication, release-review manifest,
EG-09 evidence, B1 execution, or B2 activation has been created.

Next: collect genuine review evidence using the completed capture workflow only
when authorized, real candidate material is available.

## OBS-003 EG-09 review-label contract implementation -- 2026-09-18

**Status:** Implemented and locally validated on the feature branch; not merged
and not EG-09 evidence.

The repository now has a versioned review rubric at
`fixtures/benchmark/evaluation-review-rubric.v1.yaml` and a strict
`evaluation-review-label/v1` validator for finding, test-case, and
failure-analysis labels.

`EvaluationReviewService` validates every primary, independent, and
adjudicated label before immutable storage. It also classifies only
rubric-defined decision fields as material disagreements, so rationale-only or
evidence-locator-only wording differences remain visible but do not force
adjudication.

Focused local validation passed Ruff formatting and checks, mypy, and the
EG-09 test gate: 29 passed and 1 skipped. The skipped test is optional only
when no isolated PostgreSQL database is supplied.

`py scripts/tasks.py db-check` then created an isolated PostgreSQL Compose
project, migrated it to Alembic head, ran the full integration lifecycle
including evaluation-review persistence, rolled back to base, migrated again,
and cleaned up successfully: 145 passed.

This capability does not create genuine reviewer attestations or labels,
provide a reviewer-facing capture workflow, create the release-review manifest,
satisfy EG-09, authorize B1 evaluation, or activate B2 routing.

Next: use the reviewer-facing evidence-capture workflow to collect genuine
primary and blind independent review evidence under the frozen selection.

## OBS-003 fail-closed B1 reference assembly acceptance -- 2026-09-17

**Status:** Accepted on merged `main`
`e752b9995178c81e4e6af5dc782e63934ff6e12f`.

PR #131 reviewed head
`48165760565dd2ed6ad64664ba64266d0b2daca6` passed all required checks and
merged unchanged.

The accepted fail-closed CLI and typed decoders assemble an immutable B1
artifact only from recorded evidence. They bind the pinned B1/v1 configuration,
current 100-case corpus, completed evaluation and score reports, one root
workflow trace, content-free provider measurements, derived metrics, and
categorized failures.

The assembly path rejects incomplete or mismatched provenance and invokes EG-09
independent-review, label-completeness, holdout-isolation, and adjudication
validation before an exclusive, non-overwriting artifact write. The missing
release-review manifest therefore correctly blocks artifact creation.

This is accepted component capability only. It does not execute an evaluation
or provider call, create reviewer labels or attestations, persist an actual B1
reference result, activate B2 routing, change retrieval, or deploy anything.

Next: collect genuine EG-09 evidence using
`docs/OBS-003_EG-09_REVIEW_READINESS.md`. Only then may an authorized B1/v1
evaluation be executed and preserved.

## OBS-003 B1 reference evidence component acceptance -- 2026-09-16

**Status:** Accepted on merged `main`
`2ffd8c01f110498a25c0249c6ad86729aa971044`.

PR #129 reviewed head
`3a7131e1d3b73ec83609cdb51c25d95fc4d41c6c` passed all required checks and
merged unchanged.

The accepted pure, content-free `B1ReferenceRun` contract binds pinned B1/v1
configuration hashes, the full 100-case evaluation run, scored provenance, one
root workflow trace, provider-usage measurements, derived cost/p50/p95 metrics,
and categorized quality, security, and cost failures. It rejects mismatched
evaluation provenance, non-B1 pricing/model evidence, multiple pricing
revisions, and measurements from another workflow trace.

This is accepted component evidence only. It does not execute an evaluation or
provider call, persist a B1 reference artifact, activate B2 routing, change
retrieval, or deploy anything. An actual immutable B1 reference run remains
required before routing ablations.

## OBS-003 B1 reference-run planning -- 2026-09-16

**Status:** Planning only.

OBS-003 requires an immutable B1/v1 reference run before B2 deterministic
routing or routing ablations may be evaluated. `docs/OBS-003_ABLATION_PLAN.md`
defines the required provenance, holdout isolation, measures, three planned
comparisons, and advancement criteria. No B1 reference result, B2 result,
runtime route, retrieval-path change, provider call, or deployment claim is
recorded by this planning update.

## OBS-002 final acceptance -- 2026-09-16

**Status:** Accepted on merged `main`
`f987e9a51e805f62c74e823f1d7578cecc985c32`.

PR #126 reviewed head
`e1cc0335f51a574a1ef5048e1dd899872126ad2f` passed all required checks and
merged as the current `main` commit.

OBS-002 adds deterministic, content-free model accounting. An injected,
versioned `ProviderPricing` schedule identifies the provider, model, pricing
revision, source reference, and input/output micro-USD rates. The model gateway
records typed provider usage, duration, outcome, and retry count against the
existing correlation UUID and active workflow trace when present.

The pricing-grouped report provides input, output, and total tokens; aggregate
cost; success and failure counts; retry count; success rate; and nearest-rank
p50/p95 latency. Successful calls require complete typed provider usage;
failures record no fabricated usage or cost. The current gateway performs no
automatic retry and therefore records zero retries unless a future explicit
retry policy changes that boundary.

Verified local evidence on 2026-09-16: `py scripts/tasks.py ci` passed with
723 tests passed and 75 intentional skips; strict mypy passed across 187 source
files; and the deterministic security harness passed 57 of 57 cases.
Documentation validation passed with a 60-file manifest. PR #126 checks passed
on the reviewed head.

This is accepted component-level accounting evidence only. It does not provide a
live provider pricing claim, runtime pricing lookup, telemetry exporter, durable
accounting ledger, dashboard, budget enforcement, deployment, or new API route.

Next: obtain genuine EG-09 independent-review evidence, then supply the
recorded full-suite evaluation, score report, and provider measurements to the
reviewed fail-closed assembly path. Preserve OBS-001 secret-safe trace
boundaries and OBS-002 pricing provenance. The committed retrieval baseline
remains development-only regression evidence, not a B1 reference run or
holdout result.

## OBS-001 final acceptance -- 2026-09-15

**Status:** Accepted on merged `main`
`270000839caee317b0c02b7f9db5b4de881c8532`.

PR #121 reviewed head
`dbf9ba4965b6e8e2e564c5d0c4bbdf76811c5eb5` passed all required checks and
merged as the current `main` commit.

OBS-001 adds server-generated, structured workflow tracing without an external
telemetry dependency. API middleware creates one root trace and reuses its UUID
for authorization evidence and the response correlation header. Instrumented
service boundaries cover retrieval, structured model generation, requirement
analysis, test generation, approval, job enqueue, restricted execution, report
generation, and evaluation.

Execution jobs persist only an optional workflow trace UUID. The restricted
worker resumes that same trace after a durable claim; it never receives stored
payloads, credentials, cookies, prompts, response bodies, or error text. Span
metadata is bounded scalar data and rejects sensitive-content keys, nested
values, unbounded strings, and non-finite numbers. The reversible migration
refuses to discard existing workflow-trace evidence on downgrade.

Verified local evidence on 2026-09-15: the full application suite passed
714 tests with 75 intentional skips; strict mypy passed across 185 source
files; the deterministic security harness passed 57 of 57 cases; and
the observability contract tests passed. The isolated PostgreSQL/pgvector
database lifecycle upgraded to `0019_execution_job_trace`, ran 145 integration
tests, downgraded to base, re-upgraded, and cleaned up successfully.

This is accepted component and database-integration evidence only. It does not
provide a telemetry exporter, metrics, cost accounting, live model provider,
scheduler, deployment, or new execution authorization.

Next: implement canonical OBS-002 metrics and cost accounting. Preserve the
secret-safe tracing contract and do not add production deployment scope.

## Backlog acceptance audit -- 2026-09-15

**Planning authority:** `docs/BACKLOG.md` is the sole authority for new
implementation work. A task absent from that backlog must be added and accepted
as a planning change before implementation begins.

This audit corrects the prior EXEC-004 pointer. The feature was already merged
through PR #91, with its reviewed head passing quality, security-harness,
migration-check, security-scan, parser-worker-isolation, and documentation
checks. The approved one-time-approval state is actor-bound, expiring, bound to
the immutable plan hash, and atomically consumed.

The audit also verified successful required checks on the reviewed heads for
canonical EXEC-005 through EXEC-008, REP-001 through REP-004, and EVAL-001
through EVAL-007. REP-005 through REP-007, RAG-006, and RAG-007 remain accepted
integration exceptions because their IDs are not canonical backlog items.

**Next authorized implementation:** OBS-001, end-to-end structured tracing.
It must correlate API, job, retrieval, model, approval, execution, and
evaluation spans without exposing secrets. No deployment scope is authorized by
this documentation correction.

## RAG-007 final acceptance -- 2026-09-15

**Status:** Accepted on merged `main`
`c0c2aa1fb229610dec6220c2cc5fb8aed1fc6e2a`.

PR #117 reviewed head
`45d2b6962c27ef19af82e0f82ce09e0eaf52f12b` passed all required checks and
merged as the current `main` commit.

RAG-007 composes the accepted indexing, hybrid-retrieval, and citation seams
into one authorized project-scoped `POST /projects/{project_id}/retrievals`
operation. It persists the existing immutable hybrid retrieval trace and
creates citations only for that trace's selected chunks. The API accepts bounded
query, filter, and limit inputs; it never accepts caller-supplied vectors or
returns a model-generated answer. Because trace and citation creation mutate
durable state, the route requires project `MUTATE` authorization.

The linkage service derives the embedding identity from its injected adapter,
binds the query to the existing chunking identity, rejects cross-project
candidates or changed citation provenance, and creates the citation batch in
one transaction. A missing or invalid selected candidate rolls back the entire
new batch. No deployment composition is supplied: the default API service
fails closed with `503` until a durable retriever and embedding adapter are
explicitly injected.

Verified local evidence on 2026-09-15: `py scripts/tasks.py ci` passed with
701 tests passed and 75 intentional skips; its deterministic security harness
passed 57 of 57 cases. `py scripts/tasks.py db-check` completed its isolated
PostgreSQL/pgvector upgrade, 145 integration tests, downgrade, re-upgrade, and
cleanup. Documentation validation passed, and PR #117 checks passed on the
reviewed head.

This is accepted component and database-integration evidence only. It does not
provide a live embedding provider, model-generated answer, production retrieval
configuration, deployed scheduler or worker, production object storage, safe
HTTP execution, evaluation, or deployment acceptance.

Next: select an explicitly scoped evaluation or production-composition task.
Preserve project and selected-candidate provenance, the fail-closed default,
and the boundary against caller-supplied vectors.
## RAG-006 final acceptance -- 2026-09-15

**Status:** Accepted on merged `main`
`45f9c22418c7e2ea40984f8a7df625999a157af1`.

PR #115 merged reviewed head
`f7ef8c3e5c284102b3b328a77bcc8ec56b3212eb`. The final acceptance comparison
verified that current `main` contains exactly one merge commit beyond the
reviewed head and no changed files; no unreviewed file changes were introduced
by the merge.

The accepted slice creates one durable `indexing_jobs` handoff per accepted
document-version and chunking/embedding configuration, atomically with parser
evidence publication. Jobs contain project and document-version identity plus
configuration provenance only; they never carry raw bytes, quarantine keys,
filenames, or embedding-provider capabilities.

A separate indexing worker claims one configuration-scoped job with an opaque,
time-bounded lease. It verifies runtime policy before claiming, invokes the
injected indexing service with only project and document-version IDs, and
accepts or terminally fails the exact claim. Altered, expired, stale, competing,
or terminal claims cannot publish or replay indexing work. The worker uses the
existing bounded, versioned chunking and project-scoped embedding-cache
contract; local integration uses `FakeEmbeddingAdapter` only.

Verified local evidence on 2026-09-15: `py scripts/tasks.py ci` passed with 691
tests passed and 75 intentional skips; its deterministic security harness
passed 57 of 57 cases. `py scripts/tasks.py db-check` completed isolated
PostgreSQL/pgvector upgrade to Alembic `0018_indexing_jobs`, 145 integration
tests, downgrade to base, re-upgrade, and Compose cleanup. The reviewed head
also passed GitHub `application-ci` run #203 and `docs-validation` run #270.

This is accepted component and database-integration evidence only. It does not
provide a deployed scheduler or long-running worker process, production private
object storage, a live embedding provider, a user-facing retrieval or citation
route, model calls, safe HTTP execution, evaluation, or deployment acceptance.

Next: select the next explicitly scoped retrieval and citation-linkage task;
preserve the quarantine boundary and do not add a deployed worker, production
system access, or broader execution capability without its own gate.
## EXEC-008 final acceptance — 2026-09-14

**Status:** Accepted on merged `main`
`a897255dd81ec570f2c71a7c2ff05f79b1cfb412`.

PR #113 merged reviewed head
`0156af4664805f5ac710f0b894cd8785ed12dd99`. The final acceptance comparison
verified that current `main` is identical to merge commit `a897255…`; no
unreviewed file changes were introduced by the merge.

The accepted slice provides one restricted Markdown/text parser-promotion worker
turn. It claims only supported document types; reads quarantined bytes through a
private worker-side capability; rechecks the opaque lease before and after
storage I/O; and verifies document type, MIME type, byte length, SHA-256 digest,
and source provenance before parsing.

Promotion recomputes bounded parser output from the exact bytes and rejects
forged sections, locations, ordinals, text, or digests. It creates source
locations and normalized document sections, replaces the pending parser identity
with the versioned Markdown/text parser identity, and accepts the parser job in
one transaction. Expiry, stale claims, competing promotion attempts, or database
write failures leave no partially published evidence.

Verified local evidence on 2026-09-14: `py scripts/tasks.py ci` passed with 662
tests passed and 56 intentional skips; its deterministic security harness passed
57 of 57 cases. `py scripts/tasks.py db-check` completed its isolated
PostgreSQL/pgvector upgrade, 107 integration tests, downgrade, re-upgrade, and
cleanup. `db-check` now includes parser-evidence promotion coverage rather than
only parser-job claims. The reviewed head also passed GitHub `application-ci`
run #199 and `docs-validation` run #266.

This is accepted component and database-integration evidence only. It does not
provide a deployed scheduler or long-running worker process, production
private-object storage, a user-facing parsing route, retrieval/indexing
completion, live model calls, safe HTTP execution, evaluation, or deployment
acceptance.

Next: select the next explicitly scoped retrieval/indexing and citation-linkage
task. Preserve the quarantine boundary and do not introduce a deployed worker,
production-system access, or broader execution capability without its own gate.

## EXEC-008 integration update â€” 2026-09-14

Working base: `67d0369d24e89892cb6fe7c49c3d592c3cf54fd4` (PR #111).
This update supersedes the next-task position in the historical closeout below;
it does not establish acceptance of subsequent release or deployment gates.

The local EXEC-008 test now exercises upload admission, quarantine, parser-job
enqueue, direct Markdown parsing, grounded test generation, one-time execution
through an in-process mock transport, and immutable report generation. It still
constructs citation provenance and supplies generated tests through test helpers.
It is component integration evidence, not completed end-to-end acceptance.

Inspection found no production parser-job consumer or parsed-evidence promotion
path. Migration `0017_parser_job_claims` and the claim repository add atomic
opaque claims, deadlines, terminal rejection/failure, and expiry without retries.
The accepted state is reserved for future atomic evidence promotion; this change
does not provide an acceptance method, invoke a parser, or enable a worker.
The existing network-denied worker profile and quarantine admission records are
unchanged. Downgrade refuses when previously claimed jobs exist, preventing a
rollback from silently reopening consumed work.

Next: verify the claim migration and concurrency cases through `db-check`, then
implement bounded isolated parsing, transactional evidence promotion, and real
retrieval/citation linkage. EXEC-008 and parser runtime integration remain open.
Full repository CI and Docker/PostgreSQL evidence passed locally on 2026-09-14:
`py scripts/tasks.py ci` completed with 621 passed and 27 skipped tests, and
`py scripts/tasks.py db-check` completed with 47 passed integration tests.
This is local component/integration evidence; it does not verify production
parser-worker deployment or establish EXEC-008 acceptance.

## Historical closeout â€” 2026-09-05

**Status date:** 2026-09-05<br>
**Overall state:** Phase 0 documentation/governance baseline complete; SKEL-001 through SKEL-006, IAM-001, IAM-002, SEC-001, ING-000 through ING-006, RAG-001 through RAG-005, ANA-001 through ANA-005, TST-001 through TST-005, and EXEC-000 through EXEC-003 verified on `main`<br>
**Current phase:** Phase 4 â€” EXEC-003 accepted; EXEC-004 is the next gated implementation item<br>
**Health:** Green for accepted `main` at `e2fbe02124d86b9ae622b7e255d8c1e033861636`. Durable audit persistence, SG-05, live Cognito, production private-object storage, parser-worker deployment, live model/provider calls, real outbound execution, and deployment remain unverified

## Current status

EXEC-003 has passed final acceptance on merged `main`
`e2fbe02124d86b9ae622b7e255d8c1e033861636`. PR #89 merged the reviewed
head `3124b8673404ef2f33eb68ca487608089617f230`; the final gate verified that
current `main` contains the reviewed implementation unchanged.

The accepted slice provides deterministic, immutable execution-plan review for
validated generated-test proposals. Each canonical plan binds a server-selected
registered target, the generated-test snapshot, scoped citations, bounded
limits, and a deterministic estimate to a SHA-256 hash and stable UUIDv5
identity. A material change to that bound data changes the identity or is
rejected.

The project-owner review endpoint revalidates project-scoped citations and
returns only read-only plan information. The UI can preview the resulting hash,
request, citations, limits, and estimate. No plan is saved or approved.

No approval state, DNS implementation, outbound HTTP client, worker, queue,
persistence, target execution, evaluation, or deployment was introduced.
Focused execution-plan and API tests passed 26 cases. Full local `ci` passed
with 408 tests and three intentional PostgreSQL skips; `mypy` passed across 92
source files. GitHub `application-ci` run #153 and `docs-validation` run #229
passed for the reviewed PR head.

No one-time approval, restricted execution worker, outbound transport,
execution evidence, evaluation, or deployment is accepted. EXEC-004 is next
and is no longer blocked by EXEC-003.

EXEC-002 has passed final acceptance on merged `main`
`066c0171d4b3eb7ff6101e631a0ca8b7f66ae916`. PR #87 merged the reviewed
head `c7c1972b8df95d46ffc5b2b3b30b0c022c9a25c6`; the final gate verified that
current `main` contains the reviewed implementation unchanged.

The accepted slice provides a closed, server-side registry of fixed target IDs
and a default-deny URL/network policy for future execution. It requires HTTPS
on port 443 with redirects disabled; rejects userinfo, paths, queries,
fragments, metadata hosts, literal IPv4/IPv6 addresses, and alternate IP
notation; and does not accept a caller-supplied target URL.

Validation uses an injected resolver contract only. It rejects empty, invalid,
private, loopback, metadata, reserved, or changed resolution answers, and
requires two equivalent public answer sets to prevent DNS rebinding. No DNS
implementation, outbound transport, API route, persistence, execution plan, or
approval state was introduced.

Focused EXEC-002 tests passed 29 cases. Full local `ci` passed with 382 tests
and three intentional PostgreSQL skips; `mypy` passed across 89 source files.
GitHub `application-ci` run #149 and `docs-validation` run #226 passed for the
reviewed PR head.

No immutable execution plan, approval state, restricted execution worker,
outbound HTTP client, evaluation, or deployment is accepted. EXEC-003 is next
and is no longer blocked by EXEC-002.

EXEC-001 has passed final acceptance on merged `main`
`b44e34f55d5c96fd46813e36969d0b28c53ec8f9`. PR #85 merged the reviewed
head `1bf4a0e32551c8493cca859d25c3d3ddb8500189`; the final gate verified that
current `main` contains the reviewed implementation unchanged.

The accepted slice provides a standalone, deterministic, local/deployable
synthetic Order ASGI service with a seeded catalog and process-local order
state. Its normal contract covers health, order creation, listing, retrieval,
updates, and idempotent cancellation, with generated OpenAPI and consistent
camel-case success and error responses. The only intentional deviations are
two explicit opt-in controlled runtime-defect fixtures: a synthetic `503`
failure and a response missing its `version` field.

Each application factory starts from known seeded state. No target registry,
outbound HTTP or DNS client, approval state, execution plan, persistence,
database migration, generated-test execution integration, or real execution
capability was introduced.

Focused EXEC-001 tests passed 17 cases. Full local `ci` passed with 353 tests
and three intentional PostgreSQL skips; `mypy` passed across 87 source files.
GitHub `application-ci` run #145 and `docs-validation` run #223 passed for the
reviewed PR head.

No target registry, URL/network policy, immutable execution plan, approval
state, restricted execution worker, evaluation, or deployment is accepted.
EXEC-002 is next and is no longer blocked by EXEC-001.

EXEC-000 has passed final acceptance on merged `main`
`9faeb7f19472314f48f8ced12b66566638a34a26`. PR #83 merged the reviewed
head `029605146f2a2e8428dad54c929a78b405fa2859`; the final gate verified that
current `main` contains the reviewed implementation unchanged.

The accepted slice provides a versioned, fake-only, default-deny adversarial
suite for future HTTP execution policy. Its fixtures cover malformed URLs,
SSRF literal and alternate IP forms, IPv6 loopback, metadata targets,
redirects, forbidden headers, approval absence, mutation and replay,
response-size limits, resolver-private answers, and DNS rebinding. Every
fixture records its exact blocking boundary and proves zero transport sends;
the fake transport raises immediately if a send is attempted.

Focused EXEC-000 tests passed 25 cases. Full local `ci` passed with 336 tests
and three intentional PostgreSQL skips; `mypy` passed across 85 source files.
GitHub `application-ci` run #141 and `docs-validation` run #220 passed for the
reviewed PR head.

No reachable executor, HTTP or DNS client, target registry, execution plan,
approval state, persistence, API/UI execution behavior, evaluation, or
deployment is accepted. EXEC-001 is next and is no longer blocked by EXEC-000.

TST-005 has passed final acceptance on merged `main`
`a350c3e0fdc84072f9aab7851faa2c4609fe9ec0`. PR #81 merged the reviewed
head `4ec13e5f3d2c200e1154587df229d321470e65bc`; the final gate verified that
current `main` contains the reviewed implementation unchanged.

The accepted slice provides deterministic, data-only immutable revision history
for generated test proposals. It retains canonical snapshots of the original
generated output and every subsequent user change, with contiguous revision
numbers, direct parent links, editor attribution, and timezone-aware timestamps.
Every snapshot is revalidated against the generated-test schema. Invalid,
unchanged, foreign-test, duplicate-ID, malformed-history, and invalid-actor
inputs fail closed; no prior revision is edited or removed.

Focused TST-005 tests passed 11 cases. Full local `ci` passed with 311 tests
and three intentional PostgreSQL skips; `mypy` passed across 83 source files.
GitHub `application-ci` run #137 and `docs-validation` run #217 passed for the
reviewed PR head.

Phase 3 is complete. No controlled execution, evaluation, or deployment is
accepted. EXEC-000 is next and must establish the default-deny adversarial
execution-policy suite before any network capability is introduced.

TST-004 has passed final acceptance on merged `main`
`1cdf80fcf2f8aa047ffd608dedc41e20c550d796`. PR #79 merged the reviewed
head `c7a8b597735590fb7746a5ac56f2bc378739ddbe`; the final gate verified that
current `main` contains the reviewed implementation unchanged.

The accepted slice provides deterministic, data-only requirement/test and
OpenAPI-operation/test traceability matrices. Operation links use the existing
ANA-002 `METHOD /path` identifiers, and every link retains its recorded source
revision. When a requirement or operation revision changes, or its source is
removed, only the affected link becomes stale; stale links and original
test-case IDs remain present without any edit, deletion, persistence, or
execution.

Focused TST-004 tests passed 11 cases. Full local `ci` passed with 300 tests
and three intentional PostgreSQL skips; `mypy` passed across 81 source files.
GitHub `application-ci` run #133 and `docs-validation` run #214 passed for the
reviewed PR head.

No test editing or revision history, execution, evaluation, or deployment is
accepted. TST-005 is next and is no longer blocked by TST-004.

TST-003 has passed final acceptance on merged `main`
`a5c9605a95463884e9d3243b56c0029db243ea65`. PR #77 merged the reviewed
head `92e6e59b4562c98e4bf6b8b1a51ad3d249fc4487`; the final gate verified that
current `main` contains the reviewed implementation unchanged.

The accepted slice provides deterministic, comparison-only normalization and
non-destructive duplicate candidate grouping for generated test proposals. It
derives stable semantic keys, SHA-256 fingerprints, and UUIDv5 group
identifiers; compares observable test behavior while excluding labels and
provenance; and preserves every original test-case ID in a candidate group.
Equivalent ordering of query parameters, headers, JSON objects, and assertions
is normalized, while material differences in kind, request, assertion, or body
remain separate. No proposal is deleted, edited, persisted, or executed.

Focused TST-003 tests passed 10 cases. Full local `ci` passed with 289 tests
and three intentional PostgreSQL skips; `mypy` passed across 79 source files.
GitHub `application-ci` run #128 and `docs-validation` run #210 passed for the
reviewed PR head.

No traceability matrices, test editing or revision history, execution,
evaluation, or deployment is accepted. TST-004 is next and is no longer
blocked by TST-003.

TST-002 has passed final acceptance on merged `main`
`1b2d10281ed4c7d5518766c39d17bf554d10d4d5`. PR #75 merged the reviewed
head `0667d16a4864959598e7e56d6d0cc1c40a670cfb`; the final gate verified that
current `main` contains the reviewed implementation unchanged.

The accepted slice creates deterministic, data-only generated-test proposals
from cited requirement findings. It supports positive, negative, boundary,
authorization, contract, and state test kinds; retains the source finding and
citation evidence links; validates that every citation resolves within the
project; and fails closed for unsupported, missing, foreign-project, or
unavailable evidence. Stable ordering, UUIDv5 identities, generated-test
schema revalidation, and duplicate output rejection keep proposals
deterministic and non-executing.

Focused TST-002 tests passed 15 cases. Full local `ci` passed with 279 tests
and three intentional PostgreSQL skips; `mypy` passed across 77 source files.
GitHub `application-ci` run #124 and `docs-validation` run #207 passed for the
reviewed PR head.

No semantic duplicate grouping, traceability matrices, execution, evaluation,
or deployment is accepted. TST-003 is next and is no longer blocked by TST-002.

TST-001 has passed final acceptance on merged `main`
`7b2d682eaea44a95ad653d02cd033e2be02f7b2e`. PR #73 merged the reviewed
head `bdd94f6c89fa9afebf293a9dba0f68323d74838b`; the final gate verified that
current `main` contains the intended TST-001 schema implementation.

The accepted slice provides strict, data-only `GeneratedTestCaseV1` contracts,
typed request templates, and closed deterministic assertion targets and
operators. Exact-field validation rejects arbitrary script, command,
expression, and callback-shaped fields; unsupported operators and invalid
target/operator combinations cannot be accepted. The slice includes no test
generation workflow, persistence, API/UI wiring, transport, or execution
capability.

Focused schema tests passed 22 cases. Full local `ci` passed with 264 tests
and three intentional PostgreSQL skips. GitHub `application-ci` run #120 and
`docs-validation` run #204 passed for the reviewed PR head.

No grounded test-generation, execution, evaluation, or deployment work is
accepted. TST-002 is next and is no longer blocked by TST-001.

ANA-005 has passed final acceptance on merged `main`
`b6c62ef0211471fbbb8999efd9715649bba57527`. PR #71 merged the reviewed
head `13e9ab4b71304009699b27043d3e4cbc80b8218a`; the final gate verified that
current `main` contains the intended ANA-005 implementation.

The accepted slice provides append-only, project-scoped finding review feedback.
Owners can accept, reject, or annotate an existing requirement-analysis finding
through the API and focused web UI. Every feedback event retains its reviewer
identity, authentication source, project, requirement-analysis run, finding,
citation provenance, and timestamp; reviewer provenance is server-derived.

The reversible `0011_finding_feedback` migration and PostgreSQL integration
verify durable feedback persistence. Focused domain and API tests passed, full
local `ci` passed with 242 tests and three intentional PostgreSQL skips, and
the isolated `db-check` completed upgrade, integration, downgrade, and
re-upgrade. GitHub `application-ci` run #116 and `docs-validation` run #200
passed for the reviewed PR head.

No grounded test-generation, execution, evaluation, or deployment work is
accepted. TST-002 is next and is no longer blocked by TST-001.

ANA-004 has passed final acceptance on merged `main`
`c291b1bc6ee5ab1c2f8b4a111b2878d1e2be58d6`. PR #69 merged the reviewed
head `7a8e9ab979ba7db3dcd1da37e1e5e112446f0b43`; the final gate verified that
current `main` contains the intended two-file implementation.

The accepted slice deterministically compares cited requirement expectations
with ANA-002 OpenAPI facts and emits strict, cited
`requirements_contract_mismatch` findings. It detects field, response, enum,
security, operation, and limit mismatches; uses stable ordering and UUIDv5
finding identifiers; and rejects non-canonical comparison values.

The seeded acceptance baseline contains six known defects and detects all six:
recall is `1.0` with zero false positives. Focused ANA-004 tests passed four
cases, full local `ci` passed with 229 tests and three intentional PostgreSQL
skips, and the isolated PostgreSQL `db-check` completed upgrade, integration,
downgrade, and re-upgrade. GitHub checks for the reviewed PR head passed:
quality, migration-check, docs-validation, security-harness, security-scans,
and parser-worker-isolation.

No structured test design, execution, evaluation, or deployment work is
accepted. TST-001 is next and is no longer blocked by ANA-005.

ANA-003 has passed final acceptance on merged `main`
`b11e81867246a3bc7f485441bf87c31a431ecb8d`. PR #66 introduced the
requirement-quality workflow, and PR #67 completed the acceptance-coverage
correction. The final gate verified that current `main` is identical to the
reviewed merged tree.

The accepted slice produces deterministic, typed `RequirementFindingV1`
results for ambiguity, contradiction, missing acceptance criteria,
authorization/error-handling gaps, and unbounded performance risks. Every
supported finding is citation-backed. Runs and findings are persisted with
project scoping and reversible migrations; owner-authorized routes create and
retrieve reviewable results while hiding foreign resources with safe not-found
responses. The workflow uses deterministic rules and identifiers only; it
does not invoke a model provider.

The final correction restores collection of the acceptance-marker negative
case and normalizes reloaded persisted timestamps to timezone-aware UTC.
Local validation passed: focused requirement-analysis tests collected 11
passing cases, full `ci` passed with 225 tests and three intentional
PostgreSQL skips, and the isolated PostgreSQL `db-check` completed upgrade,
integration, downgrade, and re-upgrade. GitHub `application-ci` runs #106
and #108 plus `docs-validation` runs #192 and #194 passed for the reviewed
PR heads. After a transient npm advisory-service `503`, the rerun
`security-scans` audit completed with zero vulnerabilities.

No requirement/OpenAPI consistency workflow, finding feedback, execution,
evaluation, or deployment is accepted. ANA-004 is next and is no longer
blocked by ANA-003.

ANA-002 has passed final acceptance on merged `main`
`09bcd1ee45475bdec55ae602a5231094193d1375`. PR #64 is merged. The final
acceptance gate compared the merged tree with the final reviewed PR head
`2d5826aeefc47905807258b01c56ba6016b3e457` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main tree.

The accepted slice adds deterministic, bounded OpenAPI facts for operations,
parameters, schemas, responses, security, enums, and limits, plus a stable
added/removed/changed fact diff. Known enum, limit, and operation mismatches
are representable without an LLM. Facts are inert observations only; they do
not infer a finding, risk, or recommendation.

The final gate passed ANA-002 focused tests, Ruff, strict mypy, and
documentation/manifest validation. A full local Python run exercised 208
passing tests and three intentional PostgreSQL skips; its dev-lifecycle check
could not start because this isolated environment lacks frontend dependencies.

No model call, requirement-quality workflow, finding persistence, API route,
user decision, execution, or deployment is accepted. ANA-003 is next and is
no longer blocked by ANA-002.

ANA-001 has passed final acceptance on merged `main`
`292ba3e6f9e3447eae47a13272ae56d9636b0a03`. PR #62 is merged. The final
acceptance gate compared the merged tree with the final reviewed PR head
`b1ea56830af04dd4e13ff91f77725d7f5dc3e96b` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice adds `RequirementFindingV1`, a strict, versioned contract
for requirement-analysis findings. It enforces the published category and
severity taxonomies; bounded analysis, recommendation, and confidence values;
and exact payload fields. Supported material findings require at least one
citation-backed observed fact. Evidence gaps instead use the explicit,
constrained `unsupported_claim` / `info` state with no evidence and a required
reason, preventing unsupported claims from being presented as grounded facts.

Local `ci` passed with 206 tests passed and three intentional PostgreSQL
integration-test skips; `docs-check` also passed. GitHub `application-ci` run
#98 and `docs-validation` run #186 passed for the exact reviewed head.

No model call, analysis workflow, persistence, API route, user decision,
execution, or deployment is accepted. ANA-002 is accepted and was no longer
blocked by ANA-001.

RAG-005 has passed final acceptance on merged `main`
`2abdc5d3b46623b0d497e19bd82dfa8cc980c2d1`. PR #60 is merged. The final
acceptance gate compared the merged tree with the final reviewed PR head
`219c552abc425815d1f43aeb1de438c2a9c0d7a1` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice adds the first visible, synthetic, development-only
retrieval benchmark: 15 exact-source queries, including one no-answer control.
It commits a deterministic report with Recall@1 of 0.500, Recall@3 of 0.786,
Recall@5/@10 of 0.929, MRR of 0.663, and a no-answer false-positive rate of
0.000. The runner verifies the report byte-for-byte against the versioned
fixture. These frozen rank observations are a regression baseline, not a
protected holdout, full 100-case release evaluation, live embedding-provider
measurement, or evidence that EG-04 has passed.

Local `ci` passed with 196 tests passed and three intentional PostgreSQL
integration-test skips. GitHub `application-ci` run #94 and `docs-validation`
run #182 passed for the exact reviewed head. The branch also aligns the
documentation-workflow type-check path with the workspace API source.

No live retrieval-provider or model call, retrieval tuning, reranking,
execution, or production deployment is accepted.

RAG-004 has passed final acceptance on merged `main`
`7df9ee049fb5411f841514ae15ba66afb66cafbe`. PR #58 is merged. The final
acceptance gate compared the merged tree with the final reviewed PR head
`9a36ef2851aa32800d3cedf184aa081ff19f0c40` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice persists immutable, project-scoped citation objects only
when a trace candidate has a final rank. It validates the trace, candidate,
chunk, document version, source location, and project linkage before creating
the citation, and it resolves a cited passage through the owner-authorized
project route. The project workspace source viewer renders that immutable
passage and its location. Missing and foreign citation IDs receive the same
safe `404` response.

Local `ci` passed with 194 tests passed and three intentional PostgreSQL
integration-test skips. GitHub `application-ci` run #87 and `docs-validation`
run #175 passed for the exact reviewed head, including the isolated
PostgreSQL/pgvector migration, citation creation, cross-project isolation,
downgrade-to-base, and re-upgrade lifecycle.

No live model/provider call, retrieval-generation workflow that emits
citations, execution, or production deployment is accepted. RAG-005 is now
accepted and was no longer blocked by RAG-004.

RAG-003 has passed final acceptance on merged `main`
`fcea02bd8c9535f0885594bf61cc2e2cdbc484c6`. PR #56 is merged. The final
acceptance gate compared the merged tree with the final reviewed PR head
`930fdeb28d6b534173b92e070bb574ba0f9c86f5` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice provides project-scoped pgvector semantic candidates over
accepted, versioned chunk embeddings with required embedding model/version,
document-version, document-type, and chunking-version boundaries. It combines
bounded lexical and semantic candidates using documented
`reciprocal-rank-fusion-v1`: `1 / (60 + rank)` per signal, with deterministic
ordinal and immutable chunk-ID tie handling. An immutable retrieval trace
records query inputs, vector, filters, configuration, each candidate's lexical
and semantic score/rank, fusion score, and final rank.

Local focused validation passed formatting, documentation validation, lint,
strict type checking, and 21 retrieval/migration tests; the PostgreSQL tests
were intentionally skipped because Docker was unavailable. GitHub
`application-ci` run #83 and `docs-validation` run #171 passed for the exact
reviewed head, including the real PostgreSQL/pgvector migration, cross-project
isolation, trace persistence, downgrade-to-base, and re-upgrade lifecycle.

No retrieval API route, live embedding provider or model call, reranker,
citation object/source viewer, execution, or production deployment is
accepted. RAG-004 is next and is no longer blocked by RAG-002 or RAG-003.

RAG-002 has passed final acceptance on merged `main`
`0c5cc827f6557d3dac106437349c91376d7c2bbf`. PR #52 is merged. The final
acceptance gate compared the merged tree with the final reviewed PR head
`0a6b3f870118c51176a520954de0e637e1ed6a66` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice provides bounded PostgreSQL lexical retrieval using the
`simple` full-text configuration, `plainto_tsquery`, and `ts_rank_cd`. It
applies project scoping before ranking, supports deterministic document-version,
document-type, and chunking-version filters, and returns immutable
chunk/source/version provenance with deterministic tie handling. Validation
proves exact requirement-ID retrieval and that matching chunks from another
project are never returned.

The exact reviewed head passed local and GitHub `ci` with 179 tests passed and
three intentional PostgreSQL integration-test skips. GitHub `application-ci`
run #76 and `docs-validation` run #165 both passed for that exact head,
including the real PostgreSQL migration, cross-project isolation, project CRUD,
downgrade-to-base, and re-upgrade lifecycle.

No semantic/vector retrieval, rank fusion, reranking, retrieval API route,
citation objects, model calls, execution, or production deployment is accepted.
RAG-003 is next and is no longer blocked by RAG-002.

RAG-001 has passed final acceptance on merged `main`
`0bcaa003e2f286ccc61b7a12e59d39c599c26eb7`. PR #50 is merged. The final
acceptance gate compared the merged tree with the final reviewed PR head
`d18dd5ef56abc5961d7f3cd9a0c0a0eb1341a14a` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice provides bounded, deterministic, versioned chunking from
accepted normalized sections; a project-scoped cache keyed by content hash,
embedding model, and embedding version; and auditable chunk-to-embedding
associations. Reprocessing the same document version neither creates another
chunk nor makes another embedding request. Identical content in a new version
creates its versioned chunk and reuses the project-scoped cache. The only
adapter is an injected deterministic no-network fake.

The exact reviewed head passed local `ci` with 168 tests passed and two
intentional PostgreSQL integration-test skips. GitHub `application-ci` run #68
and `docs-validation` run #157 both passed for that exact head, including the
real PostgreSQL upgrade, project CRUD, downgrade-to-base, and re-upgrade
lifecycle.

No live embedding provider, credentials, parser promotion path, retrieval
API/query, lexical or vector ranking, model calls, execution, OCR, rendering,
conversion, worker deployment, or production retrieval workflow is accepted.
RAG-002 is next and is no longer blocked by RAG-001.

ING-006 has passed final acceptance on merged `main`
`bae1d855057a3f21affdab494633fc6c6e1b2734`. PR #48 is merged. The final
acceptance gate compared the merged tree with the final reviewed PR head
`9ea4aa948f448f8e384b5dc4b79b0da245793e95` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice executes every versioned `SEC-PARSE-*` fixture against its
real Markdown/text admission or parser, OpenAPI JSON/YAML parser, or PDF
parser. It asserts the expected reject boundary and the complete zero
side-effect vector for chunks, embeddings, model calls, execution candidates,
automatic retries, DNS, HTTP, execution plans, target configuration mutations,
approval mutations, and secret exposures. YAML merge key `<<` is explicitly
rejected as `OPENAPI_YAML_KEY_OR_MERGE_INVALID`.

The exact reviewed head passed local `ci` with 161 tests passed and two
intentional PostgreSQL integration-test skips; the deterministic security
harness passed all 57 fixtures. GitHub `application-ci` run #58 and
`docs-validation` run #148 both passed for that exact head.

No parser queue consumer, storage adapter, database attachment, API parsing
route, document promotion, chunking, embeddings, model calls, retrieval,
execution, OCR, rendering, conversion, or worker deployment is accepted.
RAG-001 is next and is no longer blocked by ING-006.

ING-005 has passed final acceptance on merged `main`
`b366b2a2704923e04879901405f818f31ab757e2`. PR #46 is merged. The final
acceptance gate compared the merged tree with the final reviewed PR head
`f069bc8048329371e8ca59f8e4af0ad66412458c` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice adds a bounded, page-aware PDF parser in the restricted
parser-worker profile. It extracts inert text with 1-based page locations and
fails closed for invalid signatures or structure, encryption, active content,
attachments, raw-size, page-count, object-count, decoded-stream, total-stream,
and decompression-expansion limits. The worker image installs the pinned parser
dependency from the locked project environment, while retaining the existing
non-root, read-only, no-network, 512 MiB, PID, and 15-second wall-time limits.

The exact reviewed head passed local `ci` with 126 tests passed and two
intentional PostgreSQL integration-test skips; the deterministic security
harness passed all 57 fixtures. GitHub `application-ci` run #54 and
`docs-validation` run #144 both passed for that exact head. The application
workflow's `parser-worker-isolation` job passed after proving the worker image
can start with its locked PDF dependency while retaining denied TCP egress and
external time and memory termination.

No parser queue consumer, storage adapter, database attachment, API parsing
route, document promotion, chunking, embeddings, model calls, retrieval,
execution, OCR, rendering, conversion, or worker deployment is accepted.

ING-000 has passed final acceptance on merged `main`
`30108b455b5211e0bcf6a5205659f316450cfcc2`. PR #44 is merged. The final
acceptance gate compared the merged tree with the final reviewed PR head
`1b4bddbe2ec5008c545b90d479902ed6a3988c28` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice establishes the parser-worker foundation without enabling a
document parser. It adds an API enqueue boundary carrying only an opaque
document-intake UUID, an idempotent durable `parser_jobs` queue with reversible
Alembic migration `0006_create_parser_jobs`, and a separately runnable
least-privilege worker profile. That profile runs as non-root with a read-only
root filesystem, bounded `/tmp`, dropped capabilities, no network, a 512 MiB
memory limit, a PID limit, and a 15-second external wall-time limit.

The exact reviewed head passed local `ci` with 119 tests passed and two
intentional PostgreSQL integration-test skips; the deterministic security
harness passed all 57 fixtures. GitHub `application-ci` run #48 and
`docs-validation` run #138 both passed for that exact head. The application
workflow also passed `migration-check` and `parser-worker-isolation`, including
non-root execution, denied TCP egress, and external time and memory termination.

At the ING-000 foundation boundary, no parser or queue consumer was enabled,
and the worker received no private-storage or database network attachment. That
acceptance alone was not parser, worker-deployment, retrieval, embeddings,
execution, or production-storage evidence.

ING-004 has passed final acceptance on merged `main`
`e150e88a62d037af12353f287d1ffb3c7b33ba57`. PR #41 is merged. The final
acceptance gate compared the merged tree
`b948b0bd1f5f5ab0d604da8da9d761fff15a2b34` with the final reviewed PR head
`67e12134616bfe00ac1eb27f75b02d7faf4455b0` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice adds a deterministic, fail-closed, no-I/O OpenAPI 3.0/3.1
JSON/YAML parser. It enforces strict UTF-8, duplicate-key and JSON-constant
rejection, a JSON-compatible YAML subset, no aliases, tags, directives, or
multiple documents, bounded structure and collection limits, and root-local
reference-only policy. It extracts inert normalized operation, schema, path,
method, security, and JSON Pointer facts without resolving references or
performing filesystem, network, storage, model, retrieval, or execution work.
Quoted YAML scalars retain their string values; non-finite values are rejected;
ordinary YAML text containing `%`, `...`, or `---` remains valid.

The exact reviewed head passed Windows `ci` with 113 tests passed and one
intentional PostgreSQL integration-test skip; the deterministic security
harness passed all 57 fixtures. The isolated PostgreSQL `db-check` lifecycle
passed before parser/test-only final commits; no migration or persistence files
changed afterward. GitHub `application-ci` run #41 and `docs-validation`
run #132 both passed for the exact reviewed head. The reported Starlette
deprecations and Windows pytest-cache permission warning were non-blocking.
ING-004 does not establish a live parser worker, object-store integration,
retrieval, embeddings, execution, or deployment evidence.

ING-003 has passed final acceptance on merged `main`
`1e186446862c2a6edc0cdd9770895f894bf9975a`. PR #39 is merged. The final
acceptance gate compared the merged tree
`61c0ac4de5b43e183e3c54b2449f3eefcd010157` with the final reviewed PR head
`c7f6e56e24a8fc5939adbff4eb92b73b069024e2` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice adds a deterministic, pure Markdown/text parser. It produces
stable normalized requirement units, requirement IDs, heading context, and
1-based line locations; enforces strict UTF-8, line-count, and line-size
limits; and treats all embedded content as inert data. It has no filesystem,
network, storage, model, retrieval, or execution capability, so terminal parser
rejections cannot trigger downstream work. The required `docs-validation`
workflow now runs on every pull request, preventing required-check deadlocks
for code-only changes.

The exact reviewed head passed Windows `ci` with 104 tests passed and one
intentional PostgreSQL integration-test skip; the deterministic security
harness passed all 57 fixtures; and the isolated PostgreSQL `db-check`
lifecycle passed. GitHub `application-ci` run #31 and `docs-validation` run
#122 both passed. The reported Starlette deprecations and Windows pytest-cache
permission warning were non-blocking.

ING-002 has passed final acceptance on merged `main`
`70e9905f5251c56c4139eb0f54f8216c15aa66d8`. PR #37 is merged. The final
acceptance gate compared the merged tree
`ffb9edad0a9d4f762b249515a6bf3925833a8b59` with the final reviewed PR head
`f1e9170f694570764d62527c8e1532723b1ccf5c` and found the same tree, so the
reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice adds an owner-authorized, bounded raw-document admission
endpoint. It verifies the owner before reading the request stream, applies
filename, type, content-encoding, per-file and per-project limits, strict
UTF-8 and PDF-signature preflight checks, and deduplicates by project-scoped
content hash. Eligible bytes are stored only through an injected private
quarantine-storage boundary under generated opaque keys. Rejections persist
only sanitized outcome metadata, and unavailable storage or persistence fails
closed. Migration `0005_create_document_intakes` is reversible. This slice
does not configure a production object store or introduce parsing, retrieval,
chunks, embeddings, model calls, execution, public raw-object access, or
network egress.

The exact reviewed head passed Windows `ci` with 100 tests passed and one
intentional PostgreSQL integration-test skip; the deterministic security
harness passed all 57 fixtures. Its isolated PostgreSQL `db-check` upgraded
an empty database to head, exercised the migrated API path, downgraded to base,
recreated head, and cleaned the Compose resources. GitHub `application-ci`
run #26 and `docs-validation` run #118 both passed on the reviewed head. The
reported Starlette deprecations and Windows pytest-cache permission warning
were non-blocking.

ING-001 has passed final acceptance on merged `main`
`ac9ce6f5df724337c23805bca4d48c70a8d53888`. PR #35 is merged. The final
acceptance gate compared reviewed head
`68782129ad4225a0e5e38dd66e092d63163cc635` with the merge commit and found
zero file differences, so the reviewed implementation and validation evidence
applies to the merged main tree. The accepted scope is limited to project-owned
document, immutable document-version, parser-version, source-location, section,
and chunk schemas with same-version provenance constraints and reversible
Alembic migration `0004_create_document_provenance`.

The exact reviewed head passed local `ci` on Windows with 92 tests passed and
one intentionally skipped PostgreSQL integration test; the deterministic
security harness passed all 57 fixtures. Its isolated PostgreSQL `db-check`
also upgraded an empty database to head, exercised the existing API integration
path, downgraded to base, recreated head, and cleaned the Compose resources.
GitHub `docs-validation` and `application-ci` both passed. ING-001 does not
introduce uploads, raw-object storage, parsing, embeddings, model calls, or a
user-facing document API; those remain later ingestion work.

SKEL-006 and SEC-001 have passed final acceptance on merged `main`
`3a011acfc690e735bfde327c9aac99871520468e`. SKEL-006 merged in PR #31 at
`6353745c3d3ff7f51b6e959034d19f17d2ee4259`; SEC-001 merged in PR #33. The
SEC-001 acceptance gate compared reviewed head
`348e226a63789dc62de50a0325e0799618b7ce0d`, whose tree is
`d9b934fb444e8e8af981caed2a0dd0b8586d4220`, with the merge commit and found
the same tree. The reviewed evidence therefore applies to accepted `main`.

The merged commit's required GitHub checks all passed: `quality`,
`docs-validation`, `migration-check`, `security-harness`, and
`security-scans`. The deterministic harness executes all 57 current fixture
cases, comparing actual outcome, boundary, and full side-effect vector with
the fixture contract. It uses fake resolver, transport, model, and storage
adapters with zero AI spend. This is fixture-policy contract evidence, not
evidence for future live ingestion, execution, or deployment paths.

The repository has a verified Phase 0 documentation/governance baseline. SKEL-001
has passed final acceptance on merged `main`
`4599587b9ac30e2580ec6814eb039591da2e83a1`. PR #5 is merged, not a draft.
The final acceptance gate compared the merged tree with final reviewed source
`b5fdd478fdea07b9c8b51ffde9ad8184bf173b65` and found no changed files, so
the reviewed implementation evidence remains applicable to the merged main tree.

Verified CI evidence is documentation-only `docs-validation` run
[#28](https://github.com/AdderlyMH/ai-qa-copilot/actions/runs/30716077078),
which succeeded for exact reviewed source
`b5fdd478fdea07b9c8b51ffde9ad8184bf173b65`. It is valid evidence for the
unchanged merged tree; it is not application CI and is not SKEL-006 evidence.
The three synchronized specialist reviews on that source were PASS, and the
final main acceptance gate is PASS.

SKEL-002 has passed final acceptance on merged `main`
`e4bc22e991d9851bc1999775aa2a4cba455ee457`. PR #12 is merged. The final
acceptance gate compared the merged tree with final reviewed source
`fc52090b62806a7b959364e426a0e69e8938ca47` and found no changed files, so the
reviewed implementation and migration evidence remains applicable to the
merged main tree.

IAM-001 has passed final security/backend acceptance on merged `main`
`b577542cf6c2fb2681141eb3b69571aa7ec36503`. PR #15 is merged. The final gate
compared reviewed head `89d633849ff7379f0854096f68846587cf77a653`, whose
tree is `eb918e885f759e436fd5c7e33e08a710fdf8f4e0`, with the merge commit and
found zero changed files; current `main` was identical to that merge. The
reviewed implementation and validation evidence therefore applies unchanged,
and IAM-001 is verified on `main` at its component acceptance boundary.

The accepted implementation adds a typed FastAPI authentication boundary;
Cognito access-token validation using issuer-derived JWKS and fixed `RS256`;
exact server-side owner `(issuer, subject)` matching; explicit `401` versus
`403` behavior; an anonymous read-only guest principal; and an
`APP_ENV=local`-only authentication bypass. Email, display name, Cognito groups,
client-supplied roles, and identity headers do not participate in the owner
decision. Preview and production reject the local bypass during application
startup. Live Cognito/deployment evidence, SG-05, and SG-08 remain unverified.

IAM-002 has passed final security/backend acceptance on merged `main`
`c4866af6c7d8ab83cb84d2a85e72da0f1e48a06c`. PR #22 is merged. The final
gate compared reviewed head `c971c8adb511d5cb5719f63fbe15f46c2f34a763`,
whose tree is `e27130d7655c1913fff74d6df71b6fc711644f8f`, with the merge
commit and found zero changed files; current `main` is identical to that
merge. The reviewed implementation and validation evidence therefore applies
unchanged, and IAM-002 is verified on `main` at its component acceptance
boundary.

IAM-002 adds a central project policy that returns an immutable owner capability
only when the requested project ID matches the trusted resource reference.
Cross-project, private guest mutation, raw-object, model, queue, approval, and
execution actions fail closed with existence-hiding private denials before
downstream work.

The public `GET`/`HEAD /demo` boundary accepts no publication, project, or
raw-object identifier from the client. It can resolve only the exact configured
`DEMO_PUBLICATION_ID` plus `DEMO_PUBLICATION_REVISION_ID` pair and returns
only an immutable, published, sanitized, synthetic/public, content-hash-pinned
revision. Missing, unselected, private, draft, mutable, or unsanitized records
return a safe `404`.

Every policy outcome emits a structured authorization event with principal type,
actor ID when known, action, result, safe resource/version reference, project
scope, UTC timestamp, and server-generated correlation ID. Sink or
demo-repository failure prevents a downstream allow. The default adapter is
structured logging; database-backed append-only audit persistence, project/demo
repositories, an owner publication workflow, and real sanitized report content
remain later persistence/report work. IAM-002 component acceptance does not
verify durable audit persistence, a real demo repository, SG-05, live Cognito,
deployment, or SKEL-006.

SKEL-003 has passed final acceptance on merged `main`
`b889595905aba2a3db09a54c1cf5b35d1bf56784`. PR #24 is merged. The final
acceptance gate compared the merged tree
`e9d3c6399891981d7913e93a55b63e811f8a2797` with the final reviewed PR head
`8df05035c1e591db533c3bd0853d6b56ceeb1551` and found no changed files, so
the reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice introduces a durable `projects` table migration, a SQLAlchemy
repository selected only when `DATABASE_URL` is explicitly configured, owner-only
create/list/view/archive routes, and a minimal local Next.js UI. Create/list
operations use an audited owner-only project-collection boundary; view/archive
use the existing exact-project authorization boundary before repository work.
The default repository fails closed with `503` when durable storage is absent
or unavailable. The isolated `db-check` task invokes create/list/view/archive
through the FastAPI routes against the Alembic-migrated PostgreSQL database;
the exact reviewed head passed this check, including rollback/recreate and
Compose cleanup, and the Docker-free `ci` target passed with 68 tests passed
and one intentional PostgreSQL integration-test skip. The documentation-only
GitHub workflow also passed for the reviewed tree; it is not application CI or
SKEL-006 evidence. This slice does not add durable authorization-audit storage, a demo
publication repository, model/retrieval/worker behavior, deployment, SG-05,
or SKEL-006.

SKEL-004 has passed final acceptance on merged `main`
`9118e161622714d5f2bfe911c0e412ad51be0a56`. PR #27 is merged. The final
acceptance gate compared the merged tree
`4ae0855481ee4d7e54a69355c8fe8c4a91cad5f8` with the final reviewed PR head
`1147ce28955e34138c86c2e295e93c9e498ba39e` and found no changed files, so
the reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice is a server-side model-gateway proof only: it fixes the
OpenAI Responses API configuration to `gpt-5.6-terra` with `medium` reasoning,
uses one strict structured call with a fixed 10-second timeout, returns typed
response and usage data, and supplies a deterministic fake adapter. It rejects
missing configuration, provider and timeout failures, malformed provider
bodies or structured output, unexpected models, and invalid usage. It does not
add an API route, browser-side secret, persistence, UI flow, worker, deployment,
paid-model validation, SG-05, or SKEL-006 application-CI evidence.

*Correction (2026-11-30, backend audit, kept outside the repository), on "a
fixed 10-second timeout":*
- **What the 10 s value is:** it is passed to `urlopen` as a timeout for each
  socket operation (`model_gateway.py:218`), not as a wall-clock bound on the
  call. The effective wall-clock bound is the API Lambda timeout, which
  Terraform requires to stay under 30 s (`infra/modules/compute_api/main.tf:71`).
- **How timeouts are typed:** only a bare `TimeoutError` becomes
  `ModelGatewayTimeout` (`model_gateway.py:220-221`). A connect timeout
  surfaces as `URLError` and is typed `ModelGatewayUnavailable` (226-227).

SKEL-005 has passed final acceptance on merged `main`
`869e3c39d7304c057c7b5f73c9c1ac5a6f2e64eb`. PR #29 is merged. The final
acceptance gate compared the merged tree
`1c5957b6b6bd1926a62bec6732bdea87a86ecb16` with the final reviewed PR head
`1ec06d8a71b28b3e3d3ef04bab111df0fca68435` and found no changed files, so
the reviewed implementation and validation evidence applies to the merged main
tree.

The accepted slice permits one owner-scoped synthetic-text submission through
the accepted server-side gateway. It authorizes before model work, persists the
synthetic input, structured output, model/configuration/prompt/schema
provenance, usage, and timestamp in a reversible migration, and displays saved
runs in the local UI. Missing configuration or unavailable provider/storage
paths fail closed with a safe `503` and correlation ID. It does not establish
paid-model validation, cost evidence, deployment, durable audit storage, SG-05,
or SKEL-006 application-CI evidence.

The verified SKEL-002 scope is one local
PostgreSQL/pgvector Compose service, an Alembic migration baseline that creates
only the `vector` extension, environment-only migration connectivity, stable
database task targets, and focused migration tests. It does not add FastAPI
database connectivity, project/domain tables, CRUD, application routes, UI
behavior, cloud infrastructure, or SKEL-003+ functionality. The existing `ci`
target remains Docker-free and the GitHub `docs-validation` workflow remains
documentation-only; neither is SKEL-006 application-CI evidence.

The required real `db-check` lifecycle passed on a Docker-enabled Windows host
against exact implementation candidate
`604f2381f9df3dfb3fdafd4744d83bca7155816b`. The same candidate subsequently
passed the repository's Docker-free `ci` target. The final reviewed source
`fc52090b62806a7b959364e426a0e69e8938ca47` changes only `README.md`,
`docs/PROJECT_STATUS.md`, and `MANIFEST.json` relative to that Docker-validated
candidate, and `docs-validation` run #39 succeeded on that reviewed source.
The merged main tree has no file differences from the reviewed source, so this
evidence carries forward and SKEL-002 is verified on `main`. Neither local
`ci` nor the documentation workflow is SKEL-006 application-CI evidence.

The dependency correction replaces `httpx2` with pinned `httpx==0.28.1` and
regenerates the Python lock and repository manifest. The earlier corrections
cover lexical manifest exclusions, complete development-process cleanup,
frontend formatting, one uv-managed Python dependency source, and restoration
of the existing workflow to documentation-only validation.
FND-001 through FND-009 retain their recorded acceptance evidence. SKEL-001
adds only a FastAPI health endpoint, a Next.js walking-skeleton page, a
versioned health contract, locked dependencies, and the expanded local command
contract. It does not claim application CI, deployment, an evaluation run,
cost/latency measurement, a production benchmark, or a security release gate
has executed or passed.

### Recorded local validation

- SKEL-005 branch validation on 2026-08-27 used Python 3.13.11 on Windows.
  The isolated PostgreSQL `db-check` passed on candidate
  `20c0adccd7169a4c9e8ed2ec0dace26ce7b7b9f0`: Alembic upgraded an empty
  database to head, exercised project CRUD and deterministic-fake synthetic
  analysis through FastAPI, downgraded to base, recreated head, and cleaned its
  Compose project. The later reviewed commit only narrowed test-helper types.
  Exact reviewed head `1ec06d8a71b28b3e3d3ef04bab111df0fca68435` then passed
  `py scripts/tasks.py ci`: Ruff, frontend ESLint, strict MyPy, strict
  TypeScript, documentation validator self-tests, manifest and documentation
  validation, plus 83 passing tests with one intentionally skipped PostgreSQL
  integration test. The existing Starlette test-client deprecation and Windows
  pytest-cache permission warnings were non-blocking. GitHub `docs-validation`
  run #89 also passed on the reviewed head. This is deterministic fake-adapter
  evidence, not paid-model, deployment, SG-05, or SKEL-006 evidence.
- SKEL-004 branch validation on 2026-08-27 used Python 3.13.11 on Windows at
  reviewed head `1147ce28955e34138c86c2e295e93c9e498ba39e`. Exact
  `py scripts/tasks.py ci` passed Ruff, frontend ESLint, strict MyPy,
  strict TypeScript, documentation validator self-tests, a fresh 53-file
  manifest check, and documentation validation. Pytest collected 78 cases:
  77 passed and one PostgreSQL integration test was intentionally skipped by
  the Docker-free target. The nine focused gateway tests cover fixed request
  construction and headers, fake-adapter behavior, missing configuration,
  provider failure and timeout, malformed provider body and structured output,
  unexpected model, and invalid usage. The run reported the existing Starlette
  test-client deprecation and Windows pytest-cache permission warnings; neither
  failed the command. This is component validation for the unchanged merged
  tree, not paid-model, application-CI, deployment, SG-05, or SKEL-006 evidence.
- IAM-002 branch validation on 2026-08-10 used Python 3.13.11, uv 0.11.16,
  Node.js 24.18.0, and npm 11.16.0. Exact repository `bootstrap`, `format`,
  `lint`, `typecheck`, `test`, `docs-self-test`, `docs-check`, and aggregate
  `ci` targets passed. Ruff/ESLint and strict MyPy/TypeScript passed; the full
  backend suite passed 62 tests with one Windows-only lifecycle case skipped on
  Linux; and the documentation validators accepted the fresh 53-file manifest,
  10 ADRs, 8 security gates, 9 evaluation gates, and all 52 Critical/High
  threat mappings. The 40 new IAM-002 cases cover same-project owner
  capability, cross-project hiding, private guest
  mutation/raw-object/model/queue/approval/execution denials, exact raw-object
  versioning, request-level identity denials, structured audit logging and sink
  failure, server-only demo selection, read/write verb isolation,
  draft/private/mutable/unsanitized/hash-invalid publications, missing/invalid
  configuration, repository failure, invalid and non-owner bearer behavior,
  correlation/actor audit fields, and local-bypass identity.
  These use deterministic in-memory ports and do not prove durable audit
  persistence, a real demo repository, SG-05, live Cognito, deployment, or
  SKEL-006. The existing Starlette/httpx deprecation warning remains. The
  final security/backend review PASS and zero-diff merged-main acceptance apply
  only to this IAM-002 component boundary.
- IAM-001 worktree validation on 2026-08-08 used Python 3.13.11, uv 0.11.16,
  Node.js 24.18.0, and npm 11.16.0. The repository `bootstrap`, `lint`, and
  `typecheck` targets passed. After updating the existing development-lifecycle
  test to declare its local environment explicitly, the full `test` target
  passed with 22 tests passed and one Windows-specific lifecycle case skipped
  on Linux. The 17 focused IAM-001 tests cover configured owner success,
  missing credentials, client-identity-header spoofing, valid non-owner denial,
  malformed/wrong-issuer/wrong-client/wrong-token-use/expired/future-`nbf`
  tokens, invalid signature, forbidden algorithm, anonymous guest read-only
  behavior, local bypass, and preview/production bypass refusal. These tests use
  generated in-memory RSA keys and a static JWK provider; they do not call a
  live Cognito user pool. This is accepted component evidence for the unchanged
  merged IAM-001 tree; it does not verify live Cognito, SG-05, SG-08,
  deployment policy, or SKEL-006.
- Exact SKEL-002 integration validation on 2026-08-06 ran against
  `604f2381f9df3dfb3fdafd4744d83bca7155816b` on a Docker-enabled Windows host.
  Exact `python scripts/tasks.py db-check` created an isolated Compose project,
  waited for healthy PostgreSQL, applied `upgrade head`, applied `downgrade
  base`, applied a second `upgrade head`, passed the task's SQL assertions, and
  removed the check container, named volume, and network during cleanup. Exact
  `python scripts/tasks.py ci` then passed Ruff, frontend ESLint, strict MyPy,
  strict TypeScript, documentation self-tests, all six pytest cases, the
  53-file manifest check, and documentation validation. The run reported the
  existing Starlette test-client deprecation warning, a Windows pytest-cache
  permission warning, and the explicit Windows symlink-privilege self-test
  skip; none failed the command. This is accepted SKEL-002 integration and
  validation evidence for the unchanged merged tree, not SKEL-006
  application-CI evidence.
- Earlier SKEL-002 implementation-worktree validation on 2026-08-06 used Python
  3.13.11 through the repository-required uv 0.11.16. After redirecting this
  environment's tool caches to writable temporary storage, exact
  `python scripts/tasks.py bootstrap` completed successfully and exact
  `python scripts/tasks.py ci` passed Ruff, frontend ESLint, strict MyPy,
  strict TypeScript, documentation self-tests, five pytest cases with one
  platform-specific skip, the 53-file manifest check, and documentation
  validation. The existing Starlette `httpx` deprecation warning remains.
  Exact `docker compose config` could not run because this environment has no
  `docker` executable; exact `python scripts/tasks.py db-check` therefore also
  stopped immediately with `Required executable is not on PATH: docker` before
  creating resources. That earlier run is retained as environment history; it
  does not supersede the successful `604f238` integration evidence above.
- Recorded exact-commit correction verification on 2026-08-01 used Python
  3.13.11, uv 0.11.16, Node.js 24.18.0, and npm 11.16.0 at
  `ed04597402da3670960c7e0ef2076be7f0867541`. The stable
  `python scripts/tasks.py ci` target, invoked with the locked `.venv`
  interpreter on Windows, passed Ruff, frontend ESLint, strict MyPy, strict
  TypeScript, documentation self-tests, all three pytest cases, 53-file
  manifest freshness, and documentation validation. The commit and worktree
  were unchanged and clean before and after the run. This is recorded local
  validation evidence; it is not remote application-CI evidence.
- Exact-commit dependency verification on 2026-07-23 used Python 3.13.11,
  uv 0.11.16, Node.js 24.18.0, and npm 11.6.2 at
  `5de3e6780107eeb184bba86bbd7130494fc8f0ce`. From a Python environment whose
  path did not exist before the command, exact
  `python scripts/tasks.py bootstrap` installed the 31-package locked
  environment, including `httpx==0.28.1` and no `httpx2`. Exact
  `python scripts/tasks.py ci` then exited successfully with an empty
  `git status --porcelain=v1` before and after the run. The aggregate command
  passed Ruff, frontend ESLint, strict MyPy, strict TypeScript, nine executed
  documentation self-checks plus one explicit Windows symlink-privilege skip,
  three pytest cases, 53-file manifest freshness, and documentation
  validation. Pytest reported one Starlette test-client deprecation warning,
  recorded under the open dependency risks below. The external-target `.venv`
  symlink regression remains active on symlink-capable hosts; this Windows host
  did not falsely report the skipped case as executed.
- Earlier fixed-port runtime evidence at
  `9a63271737596b2bf569bb553b8efa69c06f42ae` invoked
  `.\.venv\Scripts\python.exe scripts/tasks.py dev --port 8123 --web-port 3124`
  twice on the same ports. On both cycles, `GET
  http://127.0.0.1:8123/health` returned HTTP 200 with exactly
  `{"status":"ok","service":"ai-qa-copilot-api"}`, and `GET
  http://localhost:3124/` returned HTTP 200 containing both `AI Quality
  Engineering Copilot` and `Walking skeleton`. After each interruption both
  ports rejected connections; the second start succeeded. Final checks found
  zero project development processes, zero listeners on ports 8123/3124, and
  no `apps/web/.next/dev/lock`.
- The 2026-08-01 exact-commit CI run at
  `ed04597402da3670960c7e0ef2076be7f0867541` executed the lifecycle regression,
  which starts each app in an isolated POSIX process group or a verified
  Windows kill-on-close Job Object. It proves a failed Windows Job assignment
  cannot release the gated target, both endpoint ports are released, and an
  immediate second `dev` start succeeds on identical ports. The test imports
  `scripts.tasks` without path mutation. Strict MyPy checks passed for both
  `win32` and `linux`; the earlier real two-cycle runtime test above was
  executed on Windows at `9a63271737596b2bf569bb553b8efa69c06f42ae`.
- `pyproject.toml`, the API member project, and `uv.lock` are now the only
  active Python dependency declarations; the duplicate legacy requirements
  files are retired. The root development group pins `httpx==0.28.1` for the
  FastAPI health test. The `format` target runs both Ruff and pinned Prettier
  3.9.6 before regenerating the manifest.
- The local command sequence from `docs-validation` passed using
  `uv sync --locked --only-dev`, scripts-only Ruff/MyPy, validator self-tests,
  manifest freshness, and documentation validation. It installed no
  application runtime and ran no Node or application checks. The workflow
  remains documentation-only; the SKEL-006 application CI baseline is not
  implemented.
- After the pre-existing ignored `apps/web/tsconfig.tsbuildinfo` was removed,
  `npm run typecheck:web` passed and left no `*.tsbuildinfo` beneath
  `apps/web`. Incremental TypeScript compilation is explicitly disabled in the
  checked-in configuration.
- B1/v1 is now one pinned configuration: OpenAI Responses API,
  `gpt-5.6-terra`, `reasoning.effort: medium`, and no task-to-model routing.
  B2 is reserved for a later evidence-based comparison.
- `AGENTS.md`, `CONTRIBUTING.md`, a Makefile, and the cross-platform Python
  task runner define stable format, lint, type-check, test, dev, and CI
  commands.
- Issue/PR templates, CODEOWNERS, an MIT license, and a weekly `pip`
  Dependabot configuration are committed.
- The FND-006 decision is recorded consistently: retain 12 hours/week, retain
  the 231-hour scope and current P1 work, and revise the release target to
  2026-12-20. The 22-week plan provides 264 hours and a 33-hour contingency.
- FND-007 through FND-009 are resolved as Phase 0 contracts: accepted parser
  isolation and limits, adversarial fixture and side-effect contracts, and the
  objective SG-01 through SG-08 traceability matrix are committed and covered
  by deterministic documentation validation.
- No application capability beyond this walking skeleton, model integration,
  deployment, runtime benchmark, product metric, cost baseline, or latency
  baseline is claimed.

### Open local dependency risks

- The recorded local full-CI run at
  `ed04597402da3670960c7e0ef2076be7f0867541` emitted one
  `StarletteDeprecationWarning`: locked Starlette 1.3.1 accepts
  `httpx==0.28.1` as a fallback but currently prefers `httpx2`. The required
  health test still passed with its exact response assertion. Treat the warning
  as open compatibility debt and resolve the upstream test-client dependency
  direction before a later framework upgrade.

- The valid Next.js 16.2.11 dependency graph passes clean installation and
  `npm ls`. On 2026-07-23, `npm audit --omit=dev --json` against the committed
  `package-lock.json` with Node.js 24.18.0 and npm 11.16.0 reported three
  production-tree package findings, all high, and zero critical, moderate, or
  low package findings. PostCSS aggregates one moderate and one high advisory;
  sharp carries one high advisory; and Next.js is high through PostCSS and
  sharp. No unsupported override was retained; the patched PostCSS and sharp
  releases fall outside Next.js's declared dependency ranges. The walking
  skeleton has no user-controlled CSS or image-processing capability, but that
  is not a security verification. Resolve this upstream dependency risk before
  any production-readiness claim.

### Verified remotely

- **IAM-001 final acceptance evidence:** `docs-validation` run
  [#45](https://github.com/AdderlyMH/ai-qa-copilot/actions/runs/31283758092)
  succeeded for exact reviewed PR head
  [`89d63384`](https://github.com/AdderlyMH/ai-qa-copilot/commit/89d633849ff7379f0854096f68846587cf77a653),
  whose tree is `eb918e885f759e436fd5c7e33e08a710fdf8f4e0`. The final
  security/backend review independently reproduced repository `bootstrap` and
  full `ci`, including 22 passed pytest cases and one platform-specific skip,
  and reported no findings. The final main acceptance gate compared that source
  with merged [`main` `b577542c`](https://github.com/AdderlyMH/ai-qa-copilot/commit/b577542cf6c2fb2681141eb3b69571aa7ec36503)
  and found zero changed files; current `main` was identical. Accordingly, the
  reviewed component evidence applies to the merged IAM-001 tree. The JWT tests
  use generated RSA/JWK fixtures rather than a live Cognito pool, and the
  GitHub workflow remains documentation-only; SG-05, SG-08, deployment, and
  SKEL-006 application CI are not verified by this evidence.

- **SKEL-002 final acceptance evidence:** `docs-validation` run
  [#39](https://github.com/AdderlyMH/ai-qa-copilot/actions/runs/31148627487)
  succeeded for the exact final reviewed PR source
  [`fc52090b`](https://github.com/AdderlyMH/ai-qa-copilot/commit/fc52090b62806a7b959364e426a0e69e8938ca47).
  The final main acceptance gate compared that source with merged
  [`main` `e4bc22e`](https://github.com/AdderlyMH/ai-qa-copilot/commit/e4bc22e991d9851bc1999775aa2a4cba455ee457)
  and found no changed files. The real Docker/PostgreSQL `db-check` and full
  local `ci` passed on implementation candidate
  [`604f238`](https://github.com/AdderlyMH/ai-qa-copilot/commit/604f2381f9df3dfb3fdafd4744d83bca7155816b),
  and the only later changes before the reviewed source were documentation and
  manifest corrections. Accordingly, that integration evidence and the final
  backend/migration PASS review apply to the merged SKEL-002 tree. The GitHub
  workflow remains documentation-only; it is not application CI and is not
  SKEL-006 evidence.

- **SKEL-001 final acceptance evidence:** `docs-validation` run
  [#28](https://github.com/AdderlyMH/ai-qa-copilot/actions/runs/30716077078)
  succeeded for the exact reviewed PR source
  [`b5fdd478`](https://github.com/AdderlyMH/ai-qa-copilot/commit/b5fdd478fdea07b9c8b51ffde9ad8184bf173b65).
  The final acceptance gate compared that source with merged
  [`main` `4599587`](https://github.com/AdderlyMH/ai-qa-copilot/commit/4599587b9ac30e2580ec6814eb039591da2e83a1)
  and found no changed files. Accordingly, run #28 and the synchronized
  backend/shared-contracts, frontend, and monorepo/tooling/docs PASS reviews
  are verified evidence for the merged SKEL-001 tree. This workflow is
  documentation-only; it is not application CI and is not SKEL-006 evidence.

- **Historical Phase 0 evidence snapshot (2026-07-21):** [`docs-validation` run
  #18](https://github.com/AdderlyMH/ai-qa-copilot/actions/runs/29811253002)
  succeeded for pull-request branch commit
  [`dac1f24`](https://github.com/AdderlyMH/ai-qa-copilot/commit/dac1f241dc85936ebd4c7d44163ea0370aee3b9c).
  [`docs-validation` run
  #19](https://github.com/AdderlyMH/ai-qa-copilot/actions/runs/29811327018)
  succeeded for merged `main` commit
  [`5645582`](https://github.com/AdderlyMH/ai-qa-copilot/commit/56455820b2aa22c5de075112babbe35a3c29d61c).
  Each historical result applies only to its recorded commit; run #27 above is
  the separately scoped documentation evidence for `ed04597402da3670960c7e0ef2076be7f0867541`.
- The public GitHub API verified `main` is protected and that active ruleset
  [`19300108`](https://github.com/AdderlyMH/ai-qa-copilot/rules/19300108)
  requires strict `docs-validation`, resolved review threads, and blocks
  deletion and non-fast-forward updates.
- Preserved, manifest-covered GitHub Advanced Security captures make the
  secret-protection and Dependabot settings evidence independently inspectable
  in [the evidence bundle](evidence/github-security-2026-07-21/README.md).
  Successful Dependabot `pip` update jobs independently show that the committed
  version-update configuration is processed.
- A project-owner-supplied Linear export verifies the project-specific
  [Portfolio Release project](https://linear.app/adderly/project/ai-quality-engineering-copilot-portfolio-release-b998035b4e5e/overview),
  all eight milestones, and all 68 P0 issues with owners, Linear estimates,
  milestones, and acceptance criteria.

## Phase 0 gate results

1. **FND-002 â€” Linear plan verification:** **Resolved 2026-07-21.** The
   project ID, milestone set, owned P0 issues, estimates, and acceptance
   criteria are recorded in `REPOSITORY_GOVERNANCE.md`.
2. **FND-004 â€” GitHub repository controls:** **Resolved 2026-07-21.** The
   active `main` ruleset, preserved security-settings captures, and Dependabot
   bot-run evidence are recorded in `REPOSITORY_GOVERNANCE.md`.
3. **FND-007 â€” Parser and untrusted-content contract:** **Resolved
   2026-07-21** as documented Phase 0 design and fixture-contract evidence.
4. **FND-008 â€” Adversarial fixture catalog:** **Resolved 2026-07-21** as
   versioned fixture and deterministic-validator evidence.
5. **FND-009 â€” Objective security release-gate matrix:** **Resolved
   2026-07-21** as the committed, validated SG-01 through SG-08 matrix.

The FND-005 repository-control dependency and the FND-006 Linear-verification
dependency are satisfied. Phase 0 is complete as a documentation/governance
baseline. The local SKEL-001 walking skeleton is not a runtime benchmark or
release milestone.

## Not started or unverified

- Every implementation item after SKEL-006 and SEC-001 remains unverified,
  including demo repositories, durable authorization-audit persistence,
  live ingestion/parser behavior, retrieval, worker, object-storage, safe
  execution, approval, deployment, evaluation, and metrics work.
- Paid-model validation or cost evidence.
- Runtime benchmark.
- AWS resources.
- Product metrics.
- Cost and latency baselines.

## Next action

**As of 2026-11-28 (superseded; see the top entries of this file):** the SG-07 decision by 2026-12-04 (the SG-07 item 2
risk acceptance runs until 2026-12-18, but a fix found after the freeze cannot
be deployed without a freeze exception); the deploy freeze on 2026-12-06; then
PORT-005 to PORT-008 before the 2026-12-20 release. INFRA-005 is accepted
under the reduced scope (2026-11-28, later; see the top entry). The paragraph
below is history.

INFRA-001 was accepted on 2026-10-12 and ADR-017 (network egress and database
connectivity) on 2026-10-13. Next, INFRA-002 builds the application tier on that
decision and INFRA-003 selects the database provider, under the narrow ADR-005
acceptance of 2026-10-10. INFRA-005 (plan and apply path) must precede the
first CI-driven apply. HARD-001 through HARD-004 follow. SKEL-007 (Playwright
smoke test) is unstarted. OBS-003 is deferred and resumable; see `BACKLOG.md`
section 15.
