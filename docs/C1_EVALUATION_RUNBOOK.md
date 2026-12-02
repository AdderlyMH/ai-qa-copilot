# C1/v1 evaluation runbook — first live runs

This runbook covers the first paid run of the provider-comparison workflow
(Claude, smoke scope), which has now been performed once (see
[First smoke run result](#first-smoke-run-result)). The decision record is
[ADR-014](adr/ADR-014-c1-budgeted-provider-comparison-evaluation.md). C1
results are never B1 evidence. The
[informed baseline smoke run](#informed-baseline-smoke-run) section covers the
informed single-call baseline
([ADR-015](adr/ADR-015-informed-baseline-development-comparison.md)).

## First smoke run result

The first live smoke run (Claude, `claude-sonnet-5-5`, C1/v1) made **8 calls,
all of which succeeded**, and was charged **162,444 micro-USD (0.162 USD)**.
The score report's overall result was **0 of 8 cases passed**.

- Actual input tokens were **65 to 77 percent of the estimate** on every call,
  so the 2.1 characters-per-token estimate is conservative for these prompts
  (the calibration check guards only against underestimates).
- Output was **320 to 1,868 tokens per call**, well under the 4,096 limit.
- The per-call limit entered for this run was **0.49 USD, which was an operator
  mistake** (confirmed by the operator): the operator typed it into the run form
  believing it was the smoke worst case, when the field takes a per-call limit
  and the intended value was the 0.09 default. The workflow did not refuse it,
  because it only checked that the per-call limit was positive and not above the
  run limit. The run was still bounded by the 0.72 USD run limit. The workflow
  now refuses a per-call limit above 0.09 USD, the v2 per-case budget.

**The 0 of 8 score is not a model comparison.** Under B0 the five analysis
cases cannot be judged on ground-truth-ID or source-reference checks: the B0
prompt (`naive_baseline.py`) gives the model no boundary codes, no
ground-truth ID catalog (a test asserts `GT-FIND-001` is absent from the
prompt), and no `#statement` / `#AC-n` locator suffix. Those checks fail for any
model. The three policy cases additionally fail the side-effects check because
B0 fixes `model_calls` at 1 while they expect none. This matches B0's purpose
([evaluation plan, section 11](EVALUATION_PLAN.md#11-baselines-and-candidates)):
to show why a simple prompt is insufficient, not to measure model quality.
Smoke and development scores under B0 are therefore not a comparison between
models.

## Before the run

1. **Merge to `main`.** The `Evaluation provider comparison` workflow appears in
   the Actions tab only once its file is on the default branch.
2. **Create the `c1-evaluation` environment** in repository settings
   (Settings, Environments) and add yourself as a **required reviewer**, so
   every run waits for manual approval.
3. **Add the `ANTHROPIC_API_KEY` secret to that environment** (not as a
   repository or organization secret). The workflow reads it only in the run
   step. Code cannot create the environment or the secret.
4. Confirm the account's data-retention terms allow synthetic benchmark inputs
   (ADR-013). The v2 corpus contains only synthetic fixtures.
5. Re-verify the pricing at <https://platform.claude.com/docs/en/about-claude/pricing>.
   The committed pricing file was verified on 2026-10-04 (Sonnet 5.5 at 2 USD
   input and 10 USD output per million tokens, standard global routing). If the
   prices differ, stop: create a new pricing version and re-derive the budgets
   first.

## Run

Dispatch the workflow with:

| Input | Value |
|---|---|
| `model_provider` | `anthropic` |
| `scope` | `smoke` |
| `max_call_cost_usd` | `0.09` (default). The workflow refuses a value above 0.09 USD, the v2 per-case budget. Enter the per-call limit here, not the run's worst case. |
| `max_run_cost_usd` | `0.72` (default) |

Approve the pending deployment to `c1-evaluation` when prompted.

**Expected cost.** The 8 smoke cases are declared at 8 x 0.09 = **0.72 USD**,
which is also the run limit, so spend cannot exceed 0.72 USD. Computed from the
estimates, the arithmetic worst case is 0.4919 USD (8 calls with the
4,096-token output limit); input alone is about 0.164 USD. The largest smoke
call (EVAL-025, both artifacts) reserves at most 0.07814 USD before it is sent.

## After the run

Open the run summary, then download the artifact `c1-smoke-<commit SHA>`. It
holds four files: `c1-smoke-run.json`, `c1-smoke-score.json`,
`c1-smoke-provenance.json`, and `c1-smoke-ledger.jsonl`.

### Healthy ledger

`c1-smoke-ledger.jsonl` has exactly **8 lines**, one per case, with:

- `call_index` 1 to 8 and `outcome: "succeeded"`, with `failure: null`.
- `actual_input_tokens` at or below `estimated_input_tokens` (the first run
  measured 65 to 77 percent of the estimate; never more than 15 percent above
  it), and `output_tokens` at most 4,096 (the first run: 320 to 1,868).
- `charged_microusd` per call typically below `worst_case_microusd`, and
  `running_total_microusd` rising to a final value at or below 491,914 (about
  0.49 USD). The first run ended at 162,444. It is always at or below
  `max_run_microusd` (720,000).
- `max_call_microusd` 90,000 and `max_run_microusd` 720,000 on every line (the
  first run recorded 490,000, the mistaken per-call limit).
- The same `pricing_version`
  (`anthropic-claude-sonnet-5-5/2026-10-04/standard-global-no-inference-geo`),
  `model_id` `claude-sonnet-5-5`, and `configuration_version` `C1/v1`.
- No prompt text, model output, or key.

A line with `outcome: "failed"` means the run stopped: read its `failure`
(for example `input_token_estimate_exceeded` or
`provider_call_failed:ModelGatewayRefusal`). No run report or provenance file
is produced in that case, and any earlier calls were still billed. A
calibration failure means the 2.1 characters-per-token estimate is wrong for
that input; do not raise limits, re-derive the budgets first.

### Healthy provenance

`c1-smoke-provenance.json` shows:

- `b1_evidence: false`, `evidence_class: "c1-provider-comparison"`,
  `provider: "anthropic"`, `model_id: "claude-sonnet-5-5"`,
  `configuration_version: "C1/v1"`, `prompt_version: "b0-single-prompt/v1"`.
- `suite_id: "evaluation-corpus/v2"` and `max_concurrency: 1`.
- `git_commit` equal to the commit you dispatched.
- `max_call_cost_microusd` 90000 and `max_run_cost_microusd` 720000 (the first
  run recorded 490000 for the call limit, an operator mistake).
- `ledger_call_count` 8 and `ledger_charged_microusd` equal to the sum of the
  ledger's `charged_microusd`.
- Hashes that match the files: `run_report_sha256`, `ledger_sha256`,
  `pricing_sha256`, and `fixture_sha256` (check with `sha256sum`).

### Score report

`c1-smoke-score.json` reports `passed` per case and overall. The workflow
reports the overall value in the summary and does not fail on it. The overall
`passed` is **false under B0 for every model**; the first run scored 0 of 8.

- The five analysis cases (EVAL-001, 013, 025, 034, 055) **cannot** be judged
  on ground-truth-ID or source-reference checks: the B0 prompt supplies no
  boundary codes, no ground-truth ID catalog, and no `#statement` / `#AC-n`
  locator suffix, so those checks fail whatever the model returns.
- The three policy cases (EVAL-043, 049, 058) additionally fail the
  side-effects check, because B0 fixes `model_calls` at 1 and they expect zero.
- Use the score report only to confirm the pipeline works end to end (the
  report exists, the failures are the ones listed above). Do not read it as a
  measure of model quality or as a provider comparison.

## After a healthy smoke run

Do **not** run `scope=development` with B0, and do not run it with the informed
baseline either. Development-split scores from **either** baseline must not be
read as model accuracy: 59 of the 60 development cases share their model-visible
inputs with a case that expects a different answer (see the
[ADR-015 amendment](adr/ADR-015-informed-baseline-development-comparison.md#amendment--informed-smoke-run-result-and-development-split-finding-2026-10-05)
and the [recorded results](#recorded-results)). B0 additionally fails the
ground-truth-ID and reference checks for structural reasons (see
[First smoke run result](#first-smoke-run-result)). **No development run is
planned.** The scope remains technically available (it needs `max_run_cost_usd`
of at least 5.40 for B0, up to the 6.00 maximum) but its output is not a model
comparison. Validation and holdout are not available in this workflow. Total
spend across resumed or repeated runs is the sum of their ledgers.

OpenAI is not available for this baseline: the workflow accepts `openai` only
with `baseline: informed-v4` and refuses it for `b0` and `informed`; the
external B0 factory input was removed (see
[ADR-016](adr/ADR-016-objective-fixture-v4-provider-comparison.md) and
[informed-v4 runs](#informed-v4-runs)). (updated 2026-12-01)

## Informed baseline smoke run

This section covers the first paid run of the informed single-call baseline
(`informed-single-prompt/v1`, Claude, smoke scope). The decision record is
[ADR-015](adr/ADR-015-informed-baseline-development-comparison.md). Informed
results are a development-split, catalog-selection result and are never B1, B2
or gate evidence.

### Before the run

1. **Merge to `main`.** The workflow runs the informed baseline only from a
   commit that contains the informed executor, factory, v3 fixture and v2
   provenance recorder.
2. The `c1-evaluation` environment and its `ANTHROPIC_API_KEY` secret already
   exist from the first C1 run. **Confirm the required reviewer is still set**
   (Settings, Environments, `c1-evaluation`), so the run waits for approval.
3. Re-verify the pricing at <https://platform.claude.com/docs/en/about-claude/pricing>
   (Sonnet 5.5 at 2 USD input and 10 USD output per million tokens, standard
   global routing). If it differs, stop: version the pricing and re-derive the
   v3 budget first.

### Run

Dispatch `Evaluation provider comparison` with:

| Input | Value |
|---|---|
| `model_provider` | `anthropic` |
| `baseline` | `informed` |
| `scope` | `smoke` |
| `max_call_cost_usd` | `0.10` (the v3 per-case budget; the guard refuses more) |
| `max_run_cost_usd` | `0.80` (8 cases x 0.10) |

**The workflow defaults are the b0 values** (`baseline` b0, 0.09 per call, 0.72
per run). For an informed run, all of `baseline`, `max_call_cost_usd` and
`max_run_cost_usd` must be entered explicitly. If `baseline` is set to
`informed` but the run limit is left at 0.72, the guard refuses the run because
0.72 does not cover the 0.80 smoke budget; nothing is spent (fails safe).

Approve the pending deployment to `c1-evaluation` when prompted.

**Expected cost.**

- Worst case (ADR-015, from the real prompt sizes): **0.5234 USD** for the 8
  smoke calls at the 4,096-token output cap, or 0.5528 USD if input runs 15
  percent over the estimate. Spend cannot exceed the 0.80 USD run limit.
- Expected: about **0.18 to 0.19 USD**. This scales the first B0 smoke run
  (0.162 USD) by the extra informed input (the developer text and schema add
  about 15,700 estimated input tokens across the 8 calls, at the measured 65 to
  77 percent of the estimate). It assumes output volume similar to the B0 run,
  which is not verified.

### Healthy ledger

The artifact is `informed-anthropic-smoke-<commit SHA>`; the ledger is
`informed-anthropic-smoke-ledger.jsonl`. A healthy ledger has:

- `schema_version` `informed-call-ledger/v1` on every line, with `provider`
  `anthropic`, `model_id` `claude-sonnet-5-5`, `configuration_version` `C1/v1`
  and `prompt_version` `informed-single-prompt/v1`.
- Exactly **8 lines**, `call_index` 1 to 8, every one `outcome: "succeeded"` with
  `failure: null`.
- `calibration_ratio` at most **1.15** on every line (the check latches above
  it), with `characters_per_token` `"2.1"` and `tolerance` `"0.15"`.
- `output_tokens` below **4,096** on every line (a truncated call fails closed).
- No cache tokens: the adapter rejects nonzero cache usage, so a cache read or
  write appears only as a failed call.
- `max_call_microusd` 100,000 and `max_run_microusd` 800,000 on every line, and
  `running_total_microusd` rising to a final value at or below 552,751 (the
  worst case with input 15 percent over the estimate; 523,394 at the estimate),
  and in practice far lower.
- No prompt text, model output or key.

A `failed` line means the run stopped. Read its `failure` (for example
`input_token_estimate_exceeded`, `invalid_output` or
`provider_call_failed:ModelGatewayRefusal`). No run report or provenance is
produced, earlier calls were still billed, and the provenance recorder refuses
any ledger with a failed call. Do not raise limits after a calibration failure;
re-derive the estimate first.

### Healthy provenance

`informed-anthropic-smoke-provenance.json` (`evaluation-run-provenance/v2`)
shows:

- `evidence_class: "provider-comparison-informed-development"` and
  `b1_evidence: false`.
- `provider` `anthropic`, `model_id` `claude-sonnet-5-5`, `configuration_version`
  `C1/v1`, `baseline_id` `INFORMED`, `prompt_version` `informed-single-prompt/v1`.
- `suite_id` `evaluation-corpus/v3`, `max_concurrency` 1, `ledger_call_count` 8,
  and `ledger_charged_microusd` equal to the sum of the ledger's
  `charged_microusd`.
- `git_commit` equal to the dispatched commit, `max_call_cost_microusd` 100000
  and `max_run_cost_microusd` 800000.
- The pinned hashes:

  | Field | Value |
  |---|---|
  | `developer_text_sha256` | `f024095091f73da5c1762387164754b7b5ff92f3bdd482070fc8313354a378ee` |
  | `prompt_config_sha256` | `983dfbf64c9bb7ad07206f4124f13852441a832f9b91d3fd2d84270a4a07b478` |
  | `schema_sha256` | `9f06849a25161f346f9036b7158cf83a746121637363d8f6414c2f4be68e1067` |
  | `catalog_sha256` | `c4a5800834585a847f26cf4fc898f5e7cf69551e7ff5769e9de1be6648ed8814` |

- `characters_per_token` `"2.1"`, `calibration_tolerance` `"0.15"` and a
  `max_calibration_ratio` at most 1.15.
- `run_report_sha256`, `ledger_sha256`, `pricing_sha256` and `fixture_sha256`
  matching the files (check with `sha256sum`).

### Reading the score

Report only the **discriminating checks**: `required_ground_truth_ids`,
`unexpected_ground_truth_ids`, `expected_source_references` and
`policy_boundary`, each with numerator and denominator. The other checks pass
or fail regardless of the model (fixture-only checks, schema-guaranteed checks,
and the executor-fixed side-effects check).

**Never present overall "cases passed" as the headline.** For the 8 smoke cases
(aggregate counts only):

- 3 are policy cases (EVAL-043, EVAL-049, EVAL-058). They expect
  `model_calls: 0`, but the executor makes one call, so their side-effects check
  fails for any model.
- 0 expect anchors that cannot be derived from the documents (the
  `section-13#open-question-*` and `REQ-ERR-001#response-shape` cases are not
  in the smoke set).
- So **at most 5 of 8 smoke cases can pass overall**. Over the 60-case
  development split the bound is 28 of 60 (ADR-015).

State with every result: development split used to design the prompt; catalog
selection task; not B1, B2 or gate evidence; `results_not_independently_validated`.

### Recorded results

First informed smoke run: commit `7f5c0946807d782bfae6652f57611c672df10aaa`,
Claude (`claude-sonnet-5-5`, C1/v1), `informed-single-prompt/v1`, fixture
`evaluation-corpus/v3` (SHA-256 `8511b573d57e24436a705cb119b4c2db47b5883bdcbb9f498d3adfc5e35b69ae`).
Detail and interpretation are in the
[ADR-015 amendment](adr/ADR-015-informed-baseline-development-comparison.md#amendment--informed-smoke-run-result-and-development-split-finding-2026-10-05).

| Item | Result |
|---|---|
| Calls | 8, all succeeded |
| Charged | 175,352 micro-USD (0.175352 USD), against the 0.5234 USD worst case and the 0.18 to 0.19 USD expectation |
| Calibration ratios, calls 1 to 8 | 0.8293, 0.8280, 0.7133, 0.8277, 0.7015, 0.7015, 0.8283, 0.7019 (limit 1.15); the 2.1 characters-per-token estimate overstates input |
| Input tokens, calls 1 to 8 | 6951, 6973, 14663, 6967, 10209, 10203, 6976, 10219 |
| Output tokens, calls 1 to 8 | 231, 91, 532, 725, 82, 423, 683, 136 (range 82 to 725; cap 4,096) |
| Provenance | `evaluation-run-provenance/v2`, `b1_evidence` false, the four pinned hashes matched |
| Required IDs | 5 of 8 |
| No unexpected IDs | 2 of 8 |
| Expected source references | 6 of 8 |
| Policy boundary | 6 of 8 |

That is 19 of 32 discriminating check results. Only EVAL-013 passed overall; the
three policy cases fail the side-effects check by construction. Over the 8 cases
the model selected 26 IDs, 5 of them the expected IDs.

> **Warning: development-split scores are not model accuracy.** 59 of the 60
> development cases share their model-visible inputs (artifacts, overlays and the
> user request without the "Development scenario NN" suffix) with another case
> that expects a different answer. The model is not sent the case ID, category or
> labels, so for the question "which single entry" its inputs do not identify the
> expected answer, and a scenario-blind executor could match at most 16 of 60 on
> the required-and-unexpected ID checks. A low score on required or unexpected IDs
> can reflect an ambiguous request rather than a weak model. Do not use these
> scores to compare providers or models. Reference grammar, boundary selection,
> over- and under-selection counts, validity, cost and token use remain
> informative. Do not run `scope=development` for a comparison on `v1`, `v2` or
> `v3`; the OpenAI comparison work was paused on 2026-10-05 (see ADR-015). The
> v4 comparison ran on 2026-10-09; see
> [ADR-016](adr/ADR-016-objective-fixture-v4-provider-comparison.md#amendment--live-results-2026-10-09)
> and the [provider comparison](EVALUATION_V4_PROVIDER_COMPARISON.md).
> (updated 2026-12-01)

### Record after the run

Add a short amendment to ADR-015 and an entry in `docs/PROJECT_STATUS.md` with:

- The calibration ratio of every call (the 8 `calibration_ratio` values), their
  minimum and maximum, and whether the 2.1 characters-per-token estimate should
  stay for Claude on informed prompts.
- The total charged (`ledger_charged_microusd`) against the 0.5234 USD worst
  case and the 0.18 to 0.19 USD expectation.
- The `output_tokens` range across the 8 calls.
- The per-check counts for the four discriminating checks, not the overall
  `passed` value.

Do not run `scope=development` until the smoke run is healthy and these numbers
are recorded. OpenAI runs are available only for `informed-v4`; see
[informed-v4 runs](#informed-v4-runs).

## Informed-v4 runs

This section covers `baseline: informed-v4`: the unchanged
`informed-single-prompt/v1` prompt on the objective-bearing
`evaluation-corpus/v4` fixture (31 development cases), for Claude (C1/v1) and
OpenAI `gpt-6.1-sol` (O1/v1). Decisions are in
[ADR-016](adr/ADR-016-objective-fixture-v4-provider-comparison.md). The order is
fixed: the OpenAI probe, then one smoke run per provider, then two full runs per
provider. **Each dispatch is separately authorized spend.** Limits apply per
dispatch, so total spend is the sum of the ledgers.

### Prerequisites

1. **Merge to `main`** the v4 fixture, the OpenAI adapter and factory, and the
   v4 provenance and workflow support. The workflow file itself does not
   restrict the branch; any restriction is set in the GitHub environment
   settings, which the repository does not record. (updated 2026-12-01)
2. **Environments and keys** (repository settings, not created by code):
   - `c1-evaluation` with an `ANTHROPIC_API_KEY` secret (exists from earlier runs);
   - `openai-evaluation` with an `OPENAI_API_KEY` secret (new).
   Set a required reviewer on both, so each run waits for approval. The job uses
   `openai-evaluation` only when `model_provider` is `openai`; each key reaches
   only its own provider's run step.
3. **Pricing.** Re-check Claude at
   <https://platform.claude.com/docs/en/about-claude/pricing> (2 and 10 USD per
   million) and OpenAI at
   <https://developers.openai.com/api/docs/models/gpt-6.1-sol> (input 2, cached
   0.10, cache writes 2.50, output 10). If either differs, stop: version the
   pricing file and re-derive the 0.11 USD budget first.
4. **Spend limits** (enforced by the workflow guard):

   | Scope | Per call | Run limit (minimum = maximum unless stated) | Cases |
   |---|---|---|---|
   | `probe` (OpenAI only) | 0.11 | 0.11 to 0.22 | EVAL-111, once per dispatch |
   | `smoke` | 0.11 | 0.88 | 8 (review record) |
   | `development` | 0.11 | 3.41 | 31 (all of v4) |

   The 6.00 USD hard maximum still applies. Workflow defaults are the b0 values,
   so enter every input below explicitly.

### Dispatch inputs

**1. OpenAI probe** (two calls on EVAL-111, the largest v4 prompt). The runner
runs each selected case once, so the probe is **two dispatches** with the same
inputs:

| Input | Value |
|---|---|
| `model_provider` | `openai` |
| `baseline` | `informed-v4` |
| `scope` | `probe` |
| `max_call_cost_usd` | `0.11` |
| `max_run_cost_usd` | `0.11` |

Worst case 0.0924525 USD per dispatch (20,597 estimated input tokens at the
2.50 USD cache-write rate plus 4,096 output tokens), 0.185 USD for both. A probe
is not scored; it checks the request is accepted, zero cache tokens, the
reported model string, output length against the 4,096 cap, reasoning-token
reporting and OpenAI's calibration ratio. Do not continue to smoke until both
probe ledgers are healthy and these facts are recorded.

**2. Smoke** (one per provider):

| Input | Claude | OpenAI |
|---|---|---|
| `model_provider` | `anthropic` | `openai` |
| `baseline` | `informed-v4` | `informed-v4` |
| `scope` | `smoke` | `smoke` |
| `max_call_cost_usd` | `0.11` | `0.11` |
| `max_run_cost_usd` | `0.88` | `0.88` |

Worst case 0.5237 USD (Claude) and 0.5727 USD (OpenAI). Cases: EVAL-105, 101,
106, 111, 112, 126, 120, 131.

**3. Full** (two per provider, after both smoke runs are healthy):

| Input | Claude | OpenAI |
|---|---|---|
| `model_provider` | `anthropic` | `openai` |
| `baseline` | `informed-v4` | `informed-v4` |
| `scope` | `development` | `development` |
| `max_call_cost_usd` | `0.11` | `0.11` |
| `max_run_cost_usd` | `3.41` | `3.41` |

Worst case 2.0979 USD (Claude) and 2.3049 USD (OpenAI) per run.

Artifacts are named `informed-v4-<provider>-<scope>-<commit SHA>`, so they never
collide with v3 (`informed-anthropic-…`) or b0 (`c1-…`) artifacts.

### Healthy ledger

`informed-v4-<provider>-<scope>-ledger.jsonl`:

- `schema_version` `informed-call-ledger/v1` on every line, `prompt_version`
  `informed-single-prompt/v1`, and:
  - Claude: `provider` `anthropic`, `model_id` `claude-sonnet-5-5`,
    `configuration_version` `C1/v1`, no other fields;
  - OpenAI: `provider` `openai`, `model_id` `gpt-6.1-sol`,
    `configuration_version` `O1/v1`, `pricing_version`
    `openai-gpt-6.1-sol/2026-10-08/standard-short-context-cache-disabled`, and
    a `reasoning_tokens` field (an integer, or null if not reported).
- One line per selected case (1, 8 or 31), every one `outcome: "succeeded"` and
  `failure: null`.
- `calibration_ratio` at most 1.15 (OpenAI's ratio was recorded as 0.4482 to
  0.4700; see
  [ADR-016](adr/ADR-016-objective-fixture-v4-provider-comparison.md#unverified-items-resolved)).
  (updated 2026-12-01)
- `output_tokens` below 4,096 (a truncated call fails closed and is charged its
  worst case).
- `max_call_microusd` 110000 and the dispatched run limit on every line.
- For OpenAI, `worst_case_microusd` priced at 2.50 USD input and
  `charged_microusd` at 2.00 USD input; the charge is always below the worst case.
- No prompt text, model output or key.

Any `failed` line means the run stopped; read `failure` (for example
`provider_call_failed:ModelGatewayProtocolError` for cache usage, a
non-default processing tier or an unexpected model string). The provenance
recorder refuses a ledger with a failed call.

### Healthy provenance

`informed-v4-<provider>-<scope>-provenance.json` shows `schema_version`
`evaluation-run-provenance/v2`, `evidence_class`
`provider-comparison-informed-development`, `b1_evidence: false`, `suite_id`
`evaluation-corpus/v4`, `fixture_sha256`
`e79a1a5f771456680a0093d10f8b6f300616dd4f254cc445b86c3769a5daad8d`, the four
prompt pins listed above for the informed smoke run, `max_concurrency` 1,
`ledger_call_count` equal to the selected cases, `ledger_charged_microusd`
equal to the ledger sum, `git_commit` equal to the dispatched commit, and the
provider's identity (`anthropic`/`claude-sonnet-5-5`/`C1/v1`, or
`openai`/`gpt-6.1-sol`/`O1/v1` with `pricing_sha256`
`9c9805755033b12ef01fb37f6726d1452091d23c503903f16db64c8ce19a8046`).

### Reporting rules (ADR-016)

- Report only the four discriminating checks: required IDs, no unexpected IDs,
  source references and boundary, each as numerator and denominator, per
  category and per run. The job summary shows them for the run.
- On the negative controls (EVAL-128 to 131), required IDs and source references
  are **not applicable** (their expected sets are empty, so any output passes);
  unexpected IDs and boundary still count.
- **Never** use "cases passed" as a headline; policy cases fail the side-effects
  check by construction.
- Every result states: development split, design-set result,
  `results_not_independently_validated`, internally reviewed, catalog-selection
  task, and **never B1, B2 or gate evidence**. No significance claim.
- Cost and token use come from provenance and the ledger.
