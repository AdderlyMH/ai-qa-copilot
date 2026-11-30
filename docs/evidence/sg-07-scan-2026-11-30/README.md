# SG-07 container and secret-scanning evidence — 2026-11-30

Evidence for HARD-005 deliverable (d) (`docs/BACKLOG.md`), covering two SG-07
categories: **container** and **secret** scanning. Everything here is
**owner-run on 2026-11-30 and not re-checked here**. No AWS call, apply,
deploy or image build was made for this folder.

## What these files are

- **Stored scan results, not a fresh scan.** The four JSON files are the
  Amazon ECR scan-on-push results stored for the four deployed function
  images. The owner read them on 2026-11-30. Each scan completed on
  2026-11-07, when the images were pushed (see the timestamps below).
- **Redacted copies.** The owner replaced the AWS account ID with the literal
  `<ACCOUNT_ID>` (field `registryId`) before staging the files. The hashes
  below are of the redacted files. Before copying, each file was checked to
  parse as JSON, to read `imageScanStatus` `COMPLETE`, to contain the
  `<ACCOUNT_ID>` placeholder, and to contain no 12-digit number.
- **Line endings.** The staged files had CRLF line endings. Following
  `docs/evidence/hard-002-2026-11-20/`, they were converted to LF so that the
  bytes in Git match the hashes below. The JSON content is unchanged (each
  file parses to the same value before and after).

## Command (owner-run)

For each function (`api`, `parser`, `general`, `executor`), the owner took
the image digest from the function's `Code.ImageUri` and ran
`aws ecr describe-image-scan-findings` on the function's repository with that
`imageDigest`. The output was saved as `ecr-scan-<function>.json`, then
redacted.

## Container scan results

Each image is identified by its digest prefix only. The completion time is
read from each file's own `imageScanFindings.imageScanCompletedAt` field.

| Function | Digest prefix | `imageScanStatus` | Severity counts | Findings | Scan completed (from the file) |
|---|---|---|---|---|---|
| `api` | `f31929c1` | `COMPLETE` | MEDIUM 2 | CVE-2026-76781 (`libxml2`), CVE-2026-114406 (`ca-certificates`) | 2026-11-07T19:37:47-05:00 |
| `parser` | `fa0b330c` | `COMPLETE` | MEDIUM 2 | CVE-2026-76781 (`libxml2`), CVE-2026-114406 (`ca-certificates`) | 2026-11-07T19:39:41-05:00 |
| `general` | `5b90487c` | `COMPLETE` | MEDIUM 2 | CVE-2026-76781 (`libxml2`), CVE-2026-114406 (`ca-certificates`) | 2026-11-07T19:40:40-05:00 |
| `executor` | `63481316` | `COMPLETE` | MEDIUM 2 | CVE-2026-76781 (`libxml2`), CVE-2026-114406 (`ca-certificates`) | 2026-11-07T19:42:10-05:00 |

- **No HIGH or CRITICAL** finding is present in any of the four files.
- **Package versions in the files:** `libxml2` 2.10.4-1.amzn2023.0.21 and
  `ca-certificates` 2025.2.76-1.0.amzn2023.0.4.
- **Identical findings:** apart from the repository name, the digest and the
  two timestamps, the four files have the same content.
- **Agreement:** this matches SG-07 register item 2 in `docs/INFRASTRUCTURE.md`
  (two MEDIUM findings on the running 2026-11-07 images, risk-accepted until
  2027-01-15).

## Secret-scanning capture

[`secret-scanning-2026-11-30.png`](secret-scanning-2026-11-30.png) was taken
by the owner on 2026-11-30 (owner-run, not re-checked here). It is the
repository's **Settings → Advanced Security** page. It shows:

- **Secret Protection:** enabled; the page renders a `Disable` action.
- **Push protection:** On.
- **Other settings on the page:** Dependency graph On, Dependabot alerts On,
  Dependabot security updates On, and CodeQL analysis not set up ("Set up").

This capture shows the **configuration**, not the alert list. Whether any
secret-scanning alert is open is **NOT VERIFIED** by this capture.

## Files

| File | Bytes | SHA-256 |
|---|---|---|
| `ecr-scan-api.json` | 3413 | `334d52ab731a1f5ac36bcc4f13a87c690ea5d5e2c795f246dfa05ac9d21e2b79` |
| `ecr-scan-parser.json` | 3416 | `395ff18e1b746c9a101ea343c2f701e82114a9c14a0a2f04981d7c8fcb9efd18` |
| `ecr-scan-general.json` | 3417 | `f798585a59eda3df7e4f276a8b3c9c08fbfa0304dd87d5155cc1da69ee43a79b` |
| `ecr-scan-executor.json` | 3418 | `0c67fbfe179feb3e91e16aa920fbf67d3548a6a66099b800619b71dbf8bbb5bf` |
| `secret-scanning-2026-11-30.png` | 116774 | `0501f401588e17df7cdc04f25a8a00767d8a996b3ae1bb79a52d404c9e540913` |

`MANIFEST.json` covers this README and the PNG. Under the manifest's
inclusion policy, JSON files in `docs/evidence/` are not listed, so the JSON
hashes are recorded only in the table above, as in
`docs/evidence/hard-002-2026-11-20/`.
