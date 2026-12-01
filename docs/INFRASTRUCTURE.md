# Infrastructure — INFRA-001 Terraform Foundation

**Status:** INFRA-001 accepted 2026-10-12 after three stages: code (stage 1), the validation workflow (stage 2) and the IaC policy scan (stage 3). The plan and apply path is INFRA-005. Code, workflow and documentation only.
No AWS account or credentials exist; nothing has been planned against or
applied to AWS. Nothing here is deployment, cost or security-gate evidence.

**Update (2026-10-13):** the owner has since run a first, partial apply with local
credentials; see [First apply, 2026-10-13](#first-apply-2026-10-13). The
sentence above describes INFRA-001 only.

Code lives in [`infra/`](../infra/README.md). Governing decision:
[ADR-005](adr/ADR-005-aws-serverless-and-database.md#acceptance).

## CI scope

The `terraform-ci` workflow (job `terraform-validate`) runs `terraform fmt
-check`, `init -backend=false` and `validate` for both root modules, and fails
if a lock file is missing or changed by `init`. The same job runs the Checkov
policy scan ([IaC policy scan](#iac-policy-scan)). It runs on every pull request
with no credentials and is a required check of the `main` ruleset (verified
2026-10-12; see [REPOSITORY_GOVERNANCE.md](REPOSITORY_GOVERNANCE.md)). **Plan and apply
are not in CI.** A plan-only job needs the AWS account, the OIDC provider and
the protected GitHub environment, which do not exist yet.

Pins and sources read 2026-10-12: `hashicorp/setup-terraform` v4.0.1 (commit
`dfe3c3f87815947d99a8997f908cb6525fc44e9e`, the latest stable release; its
`terraform_wrapper` input defaults to `true` and is set to `false`), and
`actions/checkout` v6.0.2 as already used by `application-ci.yml` (the latest
stable release is v7.0.1; the repository pin is intentionally unchanged).
Sources: <https://github.com/hashicorp/setup-terraform/releases>,
<https://github.com/actions/checkout/releases> and
<https://raw.githubusercontent.com/hashicorp/setup-terraform/main/action.yml>.
Dependabot: the GitHub reference lists `terraform` (versions `>= 0.13, <= 1.15.x`)
and `github-actions` as ecosystems and says `directory` takes one path
(<https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference>,
<https://docs.github.com/en/code-security/reference/supply-chain-security/supported-ecosystems-and-repositories>).
The official page states that Dependabot updates `.terraform.lock.hcl` only in
its OpenTofu section, not in the Terraform section; third-party reports say it
does for Terraform too. This is unverified for this repository.

## IaC policy scan

**Choice:** Checkov `3.3.20`, run in the `terraform-validate` job as
`uv tool run --python 3.12 --from checkov==3.3.20 checkov --directory infra
--framework terraform --compact --skip-download`. The job fails on any failed
check.

Comparison (official sources read 2026-10-12):

| Scanner | Status and licence | CI install and pinning | Exit behaviour |
|---|---|---|---|
| Checkov | Maintained, frequent releases (3.3.28 on 2026-10-12); Apache-2.0 (C1, C2) | PyPI package pinned to an exact version and run with the repository's pinned uv, the same pattern as `pip-audit` and `bandit` in `application-ci.yml`; no third-party action. The `checkov-action` repository's latest GitHub release is from 2022 (C3) | Non-zero on failed checks; `--soft-fail`, `--soft-fail-on` and `--hard-fail-on` accept check IDs or severities (C4) |
| Trivy (`trivy config`) | Maintained (v0.75.0 on 2026-10-01); Apache-2.0 (C5) | `trivy-action` (v0.36.0) or a pinned binary or container. On 2026-03-19 a malicious Trivy v0.69.4 release was published, 76 of 77 `trivy-action` tags were force-pushed to credential-stealing malware and all 7 `setup-trivy` tags were replaced with malicious commits; on 2026-03-22 malicious Docker Hub images v0.69.5 and v0.69.6 were published (GHSA-69fq-xp46-6x23, CVE-2026-33634; advisory read 2026-10-12); the advisory tells users to pin actions to full commit SHAs (C6) | Severity filter and exit-code flags |
| tfsec | Maintainers say tfsec is now part of Trivy and engineering attention goes to Trivy (C7); latest release v1.28.14 (2025-05-02); MIT | Binary or action | Not chosen: superseded by Trivy |

**Why Checkov:** it runs through the pinned toolchain the repository already
uses for scanners, with no new third-party action or container in the job, and
it has Terraform and GitHub-OIDC policies (for example `CKV_AWS_358` and
`CKV_AWS_393`, both passing). Trivy is a sound scanner, but its delivery
channels were compromised in 2026 and using it would add a new action or binary
to verify.

**Pin:** 3.3.20 was published to PyPI on 2026-09-27, the newest release at
least 14 days old on 2026-10-12 (3.3.28, the latest, was published that day).
PyPI classifiers list Python 3.9 to 3.12, so the scan runs on Python 3.12
rather than the repository's 3.13.

**Severity threshold:** without a Prisma Cloud API key Checkov reports
`severity: null` for every result (verified locally with `--output json`), so a
severity filter such as `--hard-fail-on HIGH` cannot be applied. The job
therefore fails on **any** failed check. `--skip-download` stops calls to the
Prisma Cloud platform, whose data is not needed without a key.

**Suppressions** (inline `checkov:skip` comments inside each resource; no
blanket skip and no `--skip-check`). On `aws_s3_bucket.state` in
`infra/bootstrap/main.tf`:

| Check | Reason |
|---|---|
| `CKV_AWS_145` (S3 encrypted with KMS by default) | SSE-S3 is deliberate: no extra fee and no customer managed KMS key with a monthly charge (S11, S12). |
| `CKV_AWS_18` (S3 access logging) | Server access logging needs a second bucket and log storage for a single-owner state bucket; revisit in HARD-001. |
| `CKV_AWS_144` (cross-Region replication) | The Region is undecided and replication doubles storage; versioning with noncurrent-version expiry provides recovery. |
| `CKV2_AWS_62` (S3 event notifications) | No consumer exists for state-bucket events in INFRA-001. |

In `infra/modules/network/main.tf` (INFRA-002 stage 1):

| Check | Resource | Reason |
|---|---|---|
| `CKV2_AWS_11` (VPC flow logging) | `aws_vpc.main` | Flow logs are off to avoid log ingestion and storage cost; open item for HARD-001. |
| `CKV2_AWS_5` (security group attached) | `aws_security_group.parser` | Attached to the parser Lambda in a later INFRA-002 stage; no compute exists yet. |
| `CKV2_AWS_5` (security group attached) | `aws_security_group.egress_compute` | Attached to the API, worker and executor Lambdas in a later INFRA-002 stage. |

In `infra/modules/nat_instance/main.tf` (INFRA-002 stage 2):

| Check | Resource | Reason |
|---|---|---|
| `CKV_AWS_126` (detailed monitoring) | `aws_instance.nat` | Detailed monitoring adds per-metric CloudWatch charges; basic metrics are enough for one low-traffic NAT instance. |
| `CKV2_AWS_19` (EIP attached to an instance) | `aws_eip.nat` | The EIP is attached to the NAT instance's persistent primary network interface through `aws_eip_association`, so it survives replacement. A scan with an instance-based association passes, which confirms the check only recognises that form. |

In `infra/modules/data_plane/main.tf` (INFRA-002 stage 3; each line covers every
instance of the resource):

| Check | Resource | Reason |
|---|---|---|
| `CKV_AWS_136` (ECR KMS encryption) | `aws_ecr_repository.function` (4) | AES256 with an AWS-owned key; no customer managed KMS key with a monthly charge. |
| `CKV_AWS_158` (log group KMS encryption) | `aws_cloudwatch_log_group.function` (4) | CloudWatch Logs default encryption; no customer managed KMS key. |
| `CKV_AWS_338` (log retention of at least one year) | `aws_cloudwatch_log_group.function` (4) | Retention is deliberately 14 days to control storage cost. |
| `CKV_AWS_145` (S3 KMS by default) | `aws_s3_bucket.this` (data, demo) | SSE-S3 is deliberate; no customer managed KMS key. |
| `CKV_AWS_18` (S3 access logging) | `aws_s3_bucket.this` (data, demo) | Needs another bucket and log storage at portfolio scale; revisit in HARD-001. |
| `CKV_AWS_144` (cross-Region replication) | `aws_s3_bucket.this` (data, demo) | One Region (ADR-017); versioning provides recovery. |
| `CKV2_AWS_62` (S3 event notifications) | `aws_s3_bucket.this` (data, demo) | Uploads are announced through SQS by the API, not by bucket events. |

All 20 data-plane suppressions were confirmed necessary on 2026-10-13 by
scanning a copy with the skip comments removed. Six other first-run findings
(`CKV2_AWS_6`, `CKV2_AWS_61`, `CKV_AWS_21` on both buckets) were not suppressed:
the public access block, lifecycle and versioning existed, and the module was
restructured so Checkov links them to each bucket.

In `infra/modules/compute_api/main.tf` (INFRA-002 stage 4):

| Check | Resource | Reason |
|---|---|---|
| `CKV_AWS_50` (X-Ray tracing) | `aws_lambda_function.this` | ADR-011 tracing is application-level; X-Ray adds per-trace charges. |
| `CKV_AWS_115` (reserved concurrency) | `aws_lambda_function.this` | SQS sources are capped at 2 concurrent invocations and the HTTP API is throttled; reserving concurrency is not possible on accounts with the reduced new-account concurrency quota. |
| `CKV_AWS_116` (function DLQ) | `aws_lambda_function.this` | Invocations are synchronous (HTTP API, SQS event source mappings); failed messages go to the queue DLQs. |
| `CKV_AWS_173` (environment variables KMS) | `aws_lambda_function.this` | Only non-secret settings; Lambda default encryption; no customer managed KMS key. |
| `CKV_AWS_272` (code signing) | `aws_lambda_function.this` | Code signing is supported for container images but needs a signing profile and pipeline (INFRA-005); images are immutable and scanned on push. |
| `CKV_AWS_309` (route authorization) | `aws_apigatewayv2_route.default` | Guest routes are anonymous by design (ADR-008); the API function validates Cognito access tokens itself (`auth.py`). |
| `CKV_AWS_158` (log group KMS) | `aws_cloudwatch_log_group.api_access` | CloudWatch Logs default encryption; no customer managed KMS key. |
| `CKV_AWS_338` (log retention one year) | `aws_cloudwatch_log_group.api_access` | 14-day retention to control storage cost. |
| `CKV_AWS_68` (CloudFront WAF) | `aws_cloudfront_distribution.demo` | No WAF in this stage (scope and cost); static read-only origin behind OAC. |
| `CKV2_AWS_47` (Log4j WAF rule) | `aws_cloudfront_distribution.demo` | No WAF; static S3 objects only. |
| `CKV_AWS_86` (CloudFront access logging) | `aws_cloudfront_distribution.demo` | Avoids log storage in this stage; revisit in HARD-001. |
| `CKV_AWS_174` (minimum TLS version) | `aws_cloudfront_distribution.demo` | The default CloudFront certificate does not allow setting it; custom domain and ACM are deferred. |
| `CKV2_AWS_42` (custom certificate) | `aws_cloudfront_distribution.demo` | Custom domain and ACM are deferred. |
| `CKV_AWS_310` (origin failover) | `aws_cloudfront_distribution.demo` | One private S3 origin in one Region (ADR-017). |
| `CKV_AWS_374` (geo restriction) | `aws_cloudfront_distribution.demo` | The public demo is meant to be reachable worldwide. |

All 15 compute suppressions were confirmed necessary on 2026-10-13 by scanning
a copy with the skip comments removed.

Each network suppression was confirmed necessary on 2026-10-13 by scanning a
copy with the skip comments removed. `CKV_AWS_382` (unrestricted egress) does
not fail on the standalone egress-rule resource, so it is not suppressed; the
SG-08 gap is recorded in the security-group table below instead.

Local run on 2026-10-12: 56 passed, 0 failed, 4 skipped. After INFRA-002
stage 1 (2026-10-13): 77 passed, 0 failed, 7 skipped. After stage 2
(2026-10-13): 121 passed, 0 failed, 9 skipped. After stage 3 (2026-10-13):
276 passed, 0 failed, 29 skipped. After stage 4 (2026-10-13): 300 passed,
0 failed, 44 skipped (the 44 above). To
run it locally (needs uv, not Docker; not part of `tasks.py ci`):

```bash
uv tool run --python 3.12 --from checkov==3.3.20 checkov --directory infra --framework terraform --compact --skip-download
```

Scanner sources (read 2026-10-12): C1 <https://github.com/bridgecrewio/checkov>;
C2 <https://pypi.org/project/checkov/>;
C3 <https://github.com/bridgecrewio/checkov-action>;
C4 <https://www.checkov.io/2.Basics/CLI%20Command%20Reference.html> and
<https://www.checkov.io/2.Basics/Suppressing%20and%20Skipping%20Policies.html>;
C5 <https://github.com/aquasecurity/trivy>;
C6 <https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23>;
C7 <https://github.com/aquasecurity/tfsec>.

## INFRA-002 stage 1: network layout

Code only (`infra/modules/network`, called from `infra/environments/production`);
not planned or applied. It implements the network part of
[ADR-017](adr/ADR-017-network-egress-and-database-connectivity.md).

```text
VPC  vpc_cidr (example 10.20.0.0/16), us-east-1, DNS support and hostnames on
|
+-- internet gateway       attached to the VPC; routed only from "public"
|
+-- public subnet          public_subnet_cidr (example 10.20.2.0/24)    [stage 2]
|     same AZ; no automatic public IPs
|     route table "public": local route, 0.0.0.0/0 -> internet gateway
|     contains only: NAT instance (t4g.nano) on a persistent network
|     interface that holds the Elastic IP
|
+-- egress-compute subnet  egress_subnet_cidr (example 10.20.0.0/24)
|     AZ: compute_availability_zone (example us-east-1a); no public IPs
|     route table "egress-compute": local route, S3 gateway endpoint route,
|     0.0.0.0/0 -> NAT instance network interface                   [stage 2]
|     used by: API, general worker, executor (stage 3)
|
+-- parser subnet          parser_subnet_cidr (example 10.20.1.0/24)
|     same AZ; no public IPs
|     route table "parser": local route and S3 gateway endpoint route only;
|     `route = []` plus a postcondition fail if any other route appears
|     used by: restricted parser (stage 3)
|
+-- S3 gateway endpoint    on the egress-compute and parser route tables
|
+-- database subnets       database_subnet_cidrs (example 10.20.10.0/24 and
      10.20.11.0/24) in database_availability_zones (two distinct zones);
      route table "database": local route only, `route = []` plus a
      postcondition; used by: the RDS instance (INFRA-003, code only)
```

Security groups:

| Security group | Ingress | Egress | Notes |
|---|---|---|---|
| VPC default | none | none | All rules removed by `aws_default_security_group`, so nothing can rely on it. |
| `parser` | none | TCP 443 to the S3 gateway endpoint prefix list (stage 3); TCP 5432 to the `database` group only (INFRA-003) | Terraform removes the AWS default allow-all egress rule; these two rules are the only egress. The parser subnet still has no internet or NAT route. |
| `nat-instance` (stage 2) | TCP 443 from `egress-compute` | TCP 443 to `0.0.0.0/0` | Forwarded HTTPS, package repositories and the SSM agent. See the NAT instance section. |
| `egress-compute` | none | TCP 443 to `0.0.0.0/0`; TCP 5432 to the `database` group only (INFRA-003) | The 5432 rule lets the API, general worker and executor reach the database. HTTPS is needed for the Cognito JWKS endpoint and the model provider through the NAT instance. **SG-08 is not met:** this allows any HTTPS destination; INFRA-004 owns the executor egress control (ADR-017 open item). |
| database (INFRA-003) | TCP 5432 from `egress-compute` and from `parser` (security-group references, no CIDRs) | none | Attached to the RDS instance. `egress-compute` and `parser` each gain one egress rule: TCP 5432 to this group only; the parser still has no internet route. Code only, not applied. |

**Network ACLs** stay at the VPC default, which allows all traffic. Isolation
is enforced by the route tables (the parser has no internet or NAT route) and
by stateful, per-resource security groups. Custom stateless ACLs would have to
mirror every rule and return path in both directions and add no protection in
this layout; they can be revisited in HARD-001.

**VPC flow logs are off** to avoid log ingestion and storage cost; enabling
them is an open item for HARD-001.

**No billable resource in this stage** (AWS sources read 2026-10-13): the
[Amazon VPC User Guide](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html#pricing)
states "There's no additional charge for using a VPC" and lists charges only
for components such as NAT gateways, IP Address Manager, traffic mirroring and
the analyzers; private IPv4 addresses are not charged; and gateway endpoints
have "no additional charge"
([gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)).
Stage 1 created no public IPv4 address, NAT device, internet gateway,
interface endpoint or Elastic IP. Stage 2 adds the billable NAT instance,
its root volume and Elastic IP (below) and a free internet gateway. VPC Encryption Controls, which the
[VPC pricing page](https://aws.amazon.com/vpc/pricing/) charges per non-empty
VPC, are not enabled.

Stage 1 open items:

- The plan-only role in `modules/github_oidc_plan_role` can read only the
  identity resources. Planning the network needs read access such as
  `ec2:Describe*`; INFRA-005 owns that change.
- Availability Zone names map to physical zones per account; confirm
  `compute_availability_zone` before the first apply.
- Parser security-group egress to the S3 gateway endpoint: added in stage 3.
  The database rule: INFRA-003.
- Database subnets and the database security group: INFRA-003.
- VPC flow logs and custom network ACLs: HARD-001.

## INFRA-002 stage 2: NAT instance

Code only (`infra/modules/nat_instance`, plus the public subnet, internet
gateway and public route table in `infra/modules/network`); not planned or
applied. It implements the ADR-017 egress decision.

**Configuration.** One `t4g.nano` in the public subnet, launched from the AMI in
the public SSM parameter
`/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-arm64` (A1).
Instead of a pre-built NAT AMI, first-boot `user_data` applies the steps of the
AWS NAT instance guide (A2): it installs `iptables-services`, enables
`net.ipv4.ip_forward`, masquerades traffic from the egress-compute subnet only,
and drops every other forwarded packet except replies and TCP 443 from that
subnet. Other settings:

- source/destination check disabled on the persistent network interface;
- IMDSv2 required (`http_tokens = "required"`, hop limit 1, no containers) (A3);
- encrypted gp3 root volume (size variable, default 8 GB), EBS optimised;
- `standard` CPU credit mode (T4g launches as `unlimited` by default) (A4);
- simplified automatic recovery left at its default, which is on for T4g; no
  CloudWatch recover alarm is added because it is optional and may add
  CloudWatch charges (A5);
- no key pair and no SSH ingress; access is through Session Manager with an
  instance profile that has only `AmazonSSMManagedInstanceCore`, which needs
  outbound HTTPS to the `ssm`, `ssmmessages` and `ec2messages` endpoints (A6);
- detailed monitoring off (basic five-minute metrics only).

**Security group** (`nat-instance`): ingress TCP 443 only from the
egress-compute security group; egress TCP 443 to `0.0.0.0/0` for forwarded
traffic, package repositories and the SSM agent. No DNS or NTP rule is needed:
security groups do not filter Amazon DNS, the Amazon Time Sync Service or
instance metadata (A7). **SG-08 is still not met:** forwarded HTTPS may reach any
destination; INFRA-004 owns the executor egress control.

**Cost** (AWS Price List, us-east-1, 730 hours; the EC2 offer published
2026-10-12 and the VPC offer published 2026-09-17 were still current on
2026-10-13):

| Item | Rate | Monthly USD |
|---|---|---|
| t4g.nano, Linux, on demand | 0.0042 per hour | 3.07 |
| gp3 root volume, 8 GB | 0.08 per GB-month | 0.64 |
| Elastic IP (public IPv4 address) | 0.005 per hour | 3.65 |
| **Total** | | **about 7.36** |

Internet data transfer is extra. In `standard` credit mode there is no
surplus-credit charge; the instance is throttled to its baseline instead.

**Failure behaviour.** The NAT instance is a single point of failure for the
API, general worker and executor. If it stops, their outbound HTTPS fails; the
parser is unaffected because it never had an outbound route. Simplified
automatic recovery covers failed **system** status checks only; an operating
system fault needs the replacement runbook. Compute runs in one Availability
Zone (ADR-017), so an AZ outage stops the application until it is moved.

**Monthly replacement runbook** (not yet executed; nothing has been applied):

1. Pick a low-traffic window; egress stops while the instance is replaced.
2. Set `nat_replacement_generation` to the current date in the ignored
   `production.tfvars` and run `terraform plan`; it must show the NAT
   instance replaced and nothing else changed.
3. Apply. The persistent network interface keeps the Elastic IP and the egress
   route, so no re-association is needed. `create_before_destroy` is not used
   because the interface can attach to only one instance.
4. Within ten minutes, check through Session Manager that `iptables -t nat -S`
   shows the MASQUERADE rule and that a function in the egress-compute subnet
   reaches an HTTPS endpoint.
5. If the new instance fails, set `nat_replacement_generation` back and apply,
   which launches a fresh instance from the then-current AMI; if that also
   fails, use the switch trigger below.

A newer AMI alone never replaces the instance: `ami` and `user_data` changes
are ignored, and replacement happens only when `nat_replacement_generation`
changes. AL2023 AMIs are deprecated 90 days after release, so the monthly
cadence keeps the instance on a supported image (A1).

**Switch trigger.** Move to a managed NAT gateway (ADR-017 alternative D) when
patching or recovery becomes unacceptable to the owner. Move to a larger T4g
size when the `CPUCreditBalance` metric reaches zero or throttling is observed
in `standard` mode. Both changes are recorded before they are made, with the
budget impact.

Sources (read 2026-10-13): A1 AL2023 on EC2
<https://docs.aws.amazon.com/linux/al2023/ug/ec2.html>; A2 NAT instances
<https://docs.aws.amazon.com/vpc/latest/userguide/work-with-nat-instances.html>;
A3 IMDS options
<https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-IMDS-new-instances.html>;
A4 unlimited mode
<https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-performance-instances-unlimited-mode.html>;
A5 automatic recovery
<https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-recover.html> and
<https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-configuration-recovery.html>;
A6 Session Manager prerequisites
<https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html>;
A7 security groups
<https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html>;
prices from the AWS Price List bulk API
<https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/index.json>.

Stage 2 open items:

- NAT patching and replacement now has a runbook; it is **unexecuted** until
  the first apply (ADR-017 open item).
- The plan-only role cannot read EC2, IAM instance profiles or the SSM AMI
  parameter yet; planning this root needs `ec2:Describe*`, `iam:Get*` on the
  NAT role and profile, and `ssm:GetParameter` on the AMI parameter
  (INFRA-005).
- First-boot `user_data` retries package installation for up to ten minutes
  while the Elastic IP is associated; this is verified only at the first apply.
- Single compute AZ: accepted by the owner on 2026-10-13 (see stage 3).

## INFRA-002 stage 3: data plane

Code only (`infra/modules/data_plane`, called from
`infra/environments/production`); not planned or applied. It prepares the four
Lambda function classes named in ARCHITECTURE 12.1 and 12.2 (API, restricted
parser, general analysis worker, restricted execution worker); the functions
themselves arrive in stage 4. No Lambda function, API Gateway, CloudFront, KMS
key, database resource, interface endpoint or flow log is created.

**Resources:**

| Resource | Configuration |
|---|---|
| ECR repositories `api`, `parser`, `general`, `executor` | Immutable tags, scan on push (basic scanning), AES256 encryption, lifecycle policy keeping the 5 most recent images. |
| SQS queues `parser`, `general`, `execution`, each with a DLQ | SSE-SQS; long polling 20 s; source retention 4 days, DLQ retention 14 days (standard-queue messages keep their original enqueue time in a DLQ); `maxReceiveCount` 5; each DLQ accepts redrive only from its own source queue. |
| Visibility timeouts | 6 x the function timeout (Lambda guidance): parser 90 s (15 s hard parser limit), execution 360 s (60 s function: one request of at most 30 s plus setup), general 1,800 s (**assumed** 300 s function; confirmed in stage 4). |
| Data bucket (`<prefix>-data-`) | Private: `quarantine/` (raw uploads), `accepted/` (accepted derived artifacts), `exports/` (sanitized exports). Public access block, bucket-owner-enforced ownership, versioning, SSE-S3, TLS-only policy, noncurrent versions expire after 30 days, incomplete multipart uploads after 7 days. |
| Guest-demo bucket (`<prefix>-demo-`) | Same controls, prefix `publications/`. No public policy; CloudFront access is added in stage 4. Each published revision is written under a new key and older versions are kept, matching the immutable `DemoPublication` rule (ADR-006, ADR-008). |
| Log groups `/aws/lambda/<prefix>-<class>` | 14-day retention, created before the functions so each role can be scoped to its own log group. |
| Execution roles `<prefix>-<class>-lambda` | Trust `lambda.amazonaws.com`; one inline least-privilege policy each (below); `AWSLambdaVPCAccessExecutionRole` attached because all four classes run in the VPC (ADR-017). |

**Execution-role permissions** (every resource is an exact ARN or a fixed
prefix; no wildcard actions):

| Role | CloudWatch Logs | SQS | S3 |
|---|---|---|---|
| `api` | Create stream and put events in its own log group | `SendMessage` to `parser`, `general`, `execution` | `PutObject` on `data/quarantine/*`; `GetObject` on `data/accepted/*` and `data/exports/*` (short-lived signed downloads after authorization); ~~`PutObject` on `demo/publications/*` (explicit owner publish)~~ removed and applied 2026-10-22 UTC, see [API demo-bucket grant removed](#api-demo-bucket-grant-removed-2026-10-22) |
| `parser` | Own log group | Receive, delete and get attributes on `parser`; `SendMessage` to `general` | `GetObject` on `data/quarantine/*` only |
| `general` | Own log group | Receive, delete and get attributes on `general` | `GetObject` and `PutObject` on `data/accepted/*` and `data/exports/*` |
| `executor` | Own log group | Receive, delete and get attributes on `execution` | none |

`AWSLambdaVPCAccessExecutionRole` is the only policy with `"Resource": "*"`;
the EC2 network-interface actions it grants do not support resource-level
permissions. ECR pull permission is not in any execution role. The executor's
target-specific secret (ARCHITECTURE 12.2) is not created in this stage.

**Parser network access** now includes one egress rule: TCP 443 to the S3
prefix list of the gateway endpoint (`aws_vpc_endpoint.s3.prefix_list_id`), the
outbound rule form the gateway endpoint documentation shows. The parser route
table still has no internet or NAT route.

**Cost expectations** (Price List and pricing pages read 2026-10-12 and
2026-10-13; nothing is billed until apply):

- ECR storage: 0.10 USD per GB-month (AmazonECR us-east-1 offer, published
  2026-09-11); five images per repository are kept.
- SQS: the first 1 million requests per month are free, then 0.40 USD per
  million standard requests (AWSQueueService offer, published 2026-09-11);
  every action, including an empty receive, counts as a request, so Lambda
  event source polling in stage 4 will consume requests even when idle.
  SSE-SQS has no additional fee.
- S3: storage and requests only; "There is no minimum charge" (S3 pricing page).
- CloudWatch Logs: 0.50 USD per GB ingested and 0.03 USD per GB-month stored
  after the 5 GB free tier (AmazonCloudWatch offer, published 2026-10-07).
- ECR basic scanning: the basic-scanning page does not state a price; not
  verified.

Sources (read 2026-10-13): Lambda with SQS
<https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html>;
SQS dead-letter queues
<https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html>;
SSE-SQS
<https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-sqs-sse-queue.html>;
ECR lifecycle policies
<https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html>;
ECR tag immutability
<https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html>;
ECR basic scanning
<https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning-basic.html>;
S3 Block Public Access
<https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html>;
SQS pricing <https://aws.amazon.com/sqs/pricing/>.

**Single compute AZ: accepted by the owner (2026-10-13).** Compute (API,
workers and the NAT instance) runs in one Availability Zone. Risk: an outage of
that zone stops the application until the compute subnets and NAT instance are
recreated in another zone; the database subnet group still spans two zones when
INFRA-003 creates it. Fallback: a managed NAT gateway (ADR-017 alternative D)
when NAT instance recovery or patching becomes unacceptable. This closes the
ADR-017 single-AZ open item.

Stage 3 open items:

- The general worker's 300 s function timeout is an assumption; stage 4 must
  confirm it or change `general_function_timeout_seconds`.
- ECR repository policies for Lambda image pulls, the CloudFront origin access
  for the demo bucket, and the functions themselves: stage 4.
- The executor's target-specific secret store: INFRA-004 with the sandbox
  target.
- The plan-only role cannot read ECR, SQS, S3, Logs or IAM for these resources
  yet (INFRA-005).
- Parser-to-database security-group rule: INFRA-003.

## INFRA-002 stage 4: compute, API, guest demo and Cognito

Code only (`infra/modules/compute_api`, called from
`infra/environments/production`); not planned or applied. Together with stages
1 to 3 this completes the INFRA-002 code. No database, KMS key, interface
endpoint, flow log, custom domain, ACM certificate or WAF is created.

```text
owner browser --HTTPS--> HTTP API ($default route, rate 5/s, burst 10)
                          |  Lambda proxy, payload 2.0, 29 s integration timeout
                          v
                       api Lambda (egress subnet; validates Cognito tokens)
                          |-- SendMessage --> parser queue --ESM--> parser Lambda (parser subnet)
                          |-- SendMessage --> general queue --ESM--> general Lambda (egress subnet)
                          |-- SendMessage --> execution queue --ESM (disabled)--> executor Lambda
                          |-- S3 quarantine/ write, accepted/ and exports/ read, demo publications/ write
                          v
                       NAT instance --> Cognito JWKS, model provider (general)

guest browser --HTTPS--> CloudFront (default domain, GET/HEAD, https-only)
                          |  Origin Access Control, origin path /publications
                          v
                       demo bucket publications/ (private; bucket policy allows only this
                       distribution's ARN; Block Public Access stays on)
```

**Lambda functions** (`<prefix>-api`, `-parser`, `-general`, `-executor`):
container images on `arm64` from variables with no default (images must be
pushed to the stage 3 ECR repositories first; the example file holds fake
digests), the stage 3 roles and log groups, and VPC attachment: the API,
general worker and executor in the egress-compute subnet with the
egress-compute security group, the parser in the parser subnet with the parser
security group. Timeouts: API 29 s (under the 30 s HTTP API limit), parser 15 s,
general 300 s (assumption), executor 60 s. Memory (`memory_mb`, one value per
function): API 1,769 MB (since 2026-10-20; see below), parser 512 MB, general
worker 1,024 MB, executor 512 MB.

#### API memory, 2026-10-20

Owner-observed measurement of the API function:

| Memory | Phase | Result |
|---|---|---|
| 512 MB | Cold start | `INIT_REPORT` `Init Duration` 9999.62 ms, status **timeout** (Lambda's 10 s init limit); the first request took about 10.3 s |
| 1769 MB | Cold request | 2.7 s end to end; `Init Duration` 1357.77 ms, `Duration` 598.21 ms |
| 1769 MB | Warm request | 4.65 ms |

Max memory used stayed about 176 to 180 MB in both settings, so the cause was
CPU, not memory: Lambda allocates CPU in proportion to configured memory.

After the owner-subject apply the cold start was 2.8 s (`Init Duration`
1422.54 ms) and a second warm request took 6.57 ms; see the
[compute apply record](#compute-apply-and-owner-api-check-2026-10-20).

The API memory was first set to 1769 MB manually with the AWS CLI on
2026-10-20. It is now in Terraform: `memory_mb` in `compute_api` defaults to
api 1769, parser 512, general 1024, executor 512, and its validation requires
exactly those four keys and a whole number from 128 to 10240 MB for each. The
production root passes no `memory_mb`, so the module default applies and the
next compute plan should show no memory change for the API.

**Unmeasured:** the parser, general and executor functions. The 10 s init
limit applies to every function; the parser has a 15 s timeout, so measure
its `Init Duration` at the first parser message and raise its memory the same
way if it is close to the limit.

**Cost:** no figure is recorded for this change. The Lambda Arm price above
was read on 2026-10-12 and was not re-read for it.

**Environment variables** (non-secret only): `APP_ENV=production` everywhere;
the API also gets `COGNITO_ISSUER`, `COGNITO_CLIENT_ID`,
`COGNITO_OWNER_SUBJECT`, `LOCAL_AUTH_BYPASS_ENABLED=false`, the three queue URLs
and both bucket names; the parser gets `PARSER_WORKER_ROLE`,
`PARSER_WORKER_NETWORK=none`, the general queue URL and the data bucket; the
general worker gets `MODEL_PROVIDER` and the data bucket; the executor gets
`AI_QA_COPILOT_EXECUTION_WORKER_ENABLED=false` unless `executor_enabled` is set.
`DATABASE_URL`, `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` are secrets the
application currently reads from the environment; they are **not** set, so the
functions cannot serve real work until the application reads them from a
secret store.

**SQS triggers:** one event source mapping per queue, batch size 1, partial
batch responses (`ReportBatchItemFailures`), maximum concurrency 2 (the minimum
allowed). The execution mapping is **disabled** by default (`executor_enabled =
false`) because SG-08 executor egress control is not met.

**HTTP API:** `$default` route with a Lambda proxy integration, no API Gateway
authorizer (guests are anonymous; the function validates owner tokens), stage
throttling 5 requests per second with burst 10, and access logs to a 14-day log
group that records no headers, query strings or bodies.

**Guest demo CDN:** CloudFront with Origin Access Control (SigV4, always sign)
to the demo bucket with origin path `/publications`, GET and HEAD only,
HTTPS only, the default CloudFront certificate and domain, the managed
CachingOptimized cache policy and SecurityHeadersPolicy, and `PriceClass_100`.
The demo bucket policy gains one statement: `s3:GetObject` on `publications/*`
for `cloudfront.amazonaws.com` with `AWS:SourceArn` equal to this distribution.
A fixed source ARN keeps the policy non-public, so Block Public Access stays on.
*Note (2026-10-23):* this distribution was never created. It is gated behind
`demo_cdn_enabled`, which is `false` by owner decision after AWS declined the
account's CloudFront verification (2026-10-21); the guest demo is on
Cloudflare Pages ([ADR-019](adr/ADR-019-guest-demo-snapshot.md) Decision 13)
and the owner app on its own Cloudflare Pages project
([ADR-022](adr/ADR-022-owner-app-frontend-host.md)).

**Cognito:** one owner user pool (email sign-in, administrator-created users
only, deletion protection, 14-character password policy) and a public app client
with no secret, SRP and refresh-token flows, token revocation and 60-minute
access tokens. No user pool domain and no OAuth flows: authorization code with
PKCE needs a domain and HTTPS callback URLs, which are deferred.

**New permissions** (execution-role permissions are unchanged from stage 3):

| Grant | Principal | Scope |
|---|---|---|
| ECR repository policy: `ecr:BatchGetImage`, `ecr:GetDownloadUrlForLayer` | `lambda.amazonaws.com` | Each of the four repositories, condition `aws:sourceArn` like `arn:aws:lambda:<region>:<account>:function:<prefix>-*` |
| Lambda permission: `lambda:InvokeFunction` | `apigateway.amazonaws.com` | The API function, source ARN `<http-api execution ARN>/*/*` |
| Demo bucket policy: `s3:GetObject` | `cloudfront.amazonaws.com` | `publications/*`, `AWS:SourceArn` equal to the distribution |

**Owner runbook (first apply, unexecuted):** push the four images and record
their digests; apply with a placeholder `cognito_owner_subject`; create the
owner user in the pool; copy its `sub` into `cognito_owner_subject` and apply
again. Until then the API rejects every owner request.

**Cost notes** (list prices; read 2026-10-12 and 2026-10-13):

- Lambda (AWSLambda us-east-1 offer, published 2026-10-12): Arm compute
  0.0000133334 USD per GB-second and requests 0.20 USD per million; the price
  list shows a free tier of 400,000 GB-seconds and 1 million requests per month.
- HTTP API (AmazonApiGateway us-east-1 offer, published 2026-10-12): 1.00 USD
  per million requests for the first 300 million.
- CloudFront (pricing page): a Free flat-rate plan with 1 million requests and
  100 GB data transfer per month per distribution; the pay-as-you-go rates were
  not read.
- SQS event source polling consumes requests even when queues are idle; the
  first 1 million SQS requests per month are free.
- Cognito user pool pricing: **not verified**.

**INFRA-002 is not Accepted:** its criterion ("owner workflow and guest
read-only demo operate over HTTPS") needs an apply, real images and the open
items below.

Stage 4 open items:

- Aurora resume (about 15 s, 30 s or more after a day paused) against the 30 s
  HTTP API limit, which cannot be raised (ADR-017 open item; INFRA-002/INFRA-003).
  **Not applicable since 2026-10-16:** ADR-020 selects always-on RDS for
  PostgreSQL; closed by the provider change, not by evidence.
- Images must exist in ECR before apply; none are built yet.
- Lambda adapters: the repository has no Lambda handlers. The API needs an
  ASGI-to-Lambda adapter; the workers are `run_once()` loops that claim jobs
  from the database and need SQS handlers that return `batchItemFailures`.
- Secrets: `DATABASE_URL` (secret reference in INFRA-003) and the model-provider
  keys need a secret store and application support; none is set here.
- The parser has no network path to SQS, but ARCHITECTURE 12.2 says it enqueues
  the accepted general job. Options: hand off through the database and a
  trigger outside the parser, or an SQS interface endpoint (cost).
- Frontend hosting, the Cognito domain, OAuth with PKCE, callback URLs and CORS:
  not built; required for the owner workflow over HTTPS. *(Note 2026-10-23:
  the host is decided in [ADR-022](adr/ADR-022-owner-app-frontend-host.md),
  a separate Cloudflare Pages project with a Cognito prefix domain; still not
  built, see the INFRA-010 stages in [BACKLOG.md](BACKLOG.md).)*
- Executor secret store and SG-08 control: INFRA-004; the executor trigger stays
  disabled until then.
- Plan-role read access for Lambda, API Gateway, CloudFront, Cognito, ECR, SQS,
  S3, Logs and IAM: INFRA-005.
- Custom domain, ACM certificate (us-east-1 for CloudFront) and WAF: deferred.

## Upload size and the Lambda payload limit (INFRA-006, 2026-10-14)

The API now reads an optional per-file cap, `DOCUMENT_UPLOAD_MAX_BYTES`, once at
startup. It can only lower the 10 MiB product maximum; a non-integer, zero,
negative or larger value stops startup with a fixed message. Per-type limits
still apply (Markdown and text 2 MiB, YAML and JSON 5 MiB, PDF 10 MiB), so the
effective limit is the smaller of the two. Terraform does not set it yet.

Limits read on 2026-10-14:

- Lambda: "6 MB each for request and response (synchronous)"; the same page
  says MB means 1,024 KB, which suggests 6,291,456 bytes. The stricter reading,
  6,000,000 bytes, is used below (S1).
- HTTP API: payload size 10 MB; request line plus headers 10,240 bytes (S2).
  The Lambda limit binds first.
- Payload format 2.0 sends the request to Lambda as a JSON envelope with the
  body as a string and an `isBase64Encoded` flag (S3). The pages read do not
  say which content types are base64-encoded, so the table assumes every body
  is (4/3 expansion) plus a 16 KiB envelope allowance for headers and request
  context.

| Raw file | Raw bytes | Base64 bytes | With 16 KiB envelope | Margin vs 6,000,000 | Margin vs 6,291,456 |
|---|---|---|---|---|---|
| 2 MiB | 2,097,152 | 2,796,204 | 2,812,588 | 3,187,412 (53.1%) | 3,478,868 (55.3%) |
| 3 MiB | 3,145,728 | 4,194,304 | 4,210,688 | 1,789,312 (29.8%) | 2,080,768 (33.1%) |
| 4 MiB | 4,194,304 | 5,592,408 | 5,608,792 | 391,208 (6.5%) | 682,664 (10.9%) |
| 5 MiB | 5,242,880 | 6,990,508 | 7,006,892 | exceeds | exceeds |

**Recommended production value: `DOCUMENT_UPLOAD_MAX_BYTES=3145728` (3 MiB)**,
for INFRA-009 or INFRA-010 to set on the API function. 4 MiB leaves 6.5 percent
under the stricter reading, below the 10 percent margin required. With the
production scope limited to Markdown and text, the 2 MiB per-type limit is the
effective limit today; the 3 MiB cap bounds YAML, JSON and PDF if they are
enabled later.

Not covered by the table: if API Gateway passes a text body unencoded, JSON
string escaping can expand it (two bytes per quote, backslash or newline, six
per control character). A pathological 2 MiB text could then exceed the Lambda
limit; Lambda rejects that request before the application runs, so it fails
closed. Verify the real envelope with one logged test request after the
compute apply.

Sources: S1 <https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html>;
S2 <https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-quotas.html>;
S3 <https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations-lambda.html>
(all read 2026-10-14).

## API Lambda entry point (INFRA-007 stage 1, 2026-10-15)

- **Handler for INFRA-009:** the API image's `CMD` must be
  `ai_qa_copilot_api.lambda_api.handler`. The `compute_api` Lambda function sets
  no `image_config`, so the handler comes from the image.
- **Stage and base path:** the HTTP API uses `payload_format_version = "2.0"`,
  route key `$default` and stage `$default`, so no stage prefix reaches the
  application and the Mangum base path is `/`. A named stage would need the
  base path changed to match.
- **Lifespan:** the application lifespan (auth boundary and JWKS cache, the
  NullPool engine, repositories, upload policy, S3 intake wiring) starts once
  per execution environment on the first invocation and never shuts down.
  A startup error, such as a missing `APP_ENV` or an invalid
  `DOCUMENT_UPLOAD_MAX_BYTES`, fails that invocation and is retried on the
  next one. Missing optional configuration (`DATABASE_URL`,
  `DATA_BUCKET_NAME`) leaves the existing `Unavailable` defaults and 503s.
- **Body handling:** Mangum decodes base64 bodies (`isBase64Encoded`) and
  passes the whole body to the application as one message, so the upload
  size checks see one chunk.
- **Not verified:** the handler has not run under the Lambda runtime, the
  runtime interface emulator or a real HTTP API (INFRA-009 and the compute
  apply).

## Worker Lambda handlers (INFRA-007 stage 2, 2026-10-15)

Container `CMD` strings for INFRA-009:

| Function | `CMD` |
|---|---|
| api | `ai_qa_copilot_api.lambda_api.handler` |
| parser | `ai_qa_copilot_api.lambda_workers.parser_handler` |
| general | `ai_qa_copilot_api.lambda_workers.general_handler` |
| executor | `ai_qa_copilot_api.lambda_workers.executor_handler` |

- **Wake-up semantics:** the SQS body is never read. Each record runs one
  worker turn; a record is returned in `batchItemFailures` only when the
  database or queue is unavailable before a claim is stored. Lambda treats
  an exception as a complete batch failure (S4), so invalid configuration and
  the parser runtime check fail the invocation and the message is retried up
  to `maxReceiveCount` (5) before the dead-letter queue.
- **Claim durations** (must be at least the function timeout plus a margin;
  to be set by INFRA-009 or INFRA-010 on the function, not yet in Terraform):

  | Variable | Function timeout | Recommended production value |
  |---|---|---|
  | `PARSER_CLAIM_DURATION_SECONDS` | 15 s | 60 (the default) |
  | `INDEXING_CLAIM_DURATION_SECONDS` | 300 s | 360 |

  The default of 60 s is shorter than the general function's 300 s timeout,
  so it must be raised before indexing is enabled. Execution claims have no
  lease and no variable; a job interrupted after its claim stays `running`
  until the INFRA-004 reaper exists.
- **General wake-up:** `AI_QA_COPILOT_GENERAL_WAKEUP_ENABLED` (exactly `true`,
  default off) on the API, with the existing `GENERAL_QUEUE_URL`. When on, a
  status read that shows a parsed document sends one message with the fixed
  body `wake-up` and `DelaySeconds=60`, at most once per 60 s per process.
  SQS allows 0 to 900 s per message on standard queues (S5), so one delayed
  message cannot cover a slow parse; repeated status reads re-send and extra
  wake-ups are no-ops. Keep it off until INFRA-013.
- **Gaps:** the parser handler could not run in real Lambda until the
  parser credential check was relaxed; this is done in INFRA-007 stage 3
  (see below). The API sends parser-queue wake-ups since INFRA-007 stage 3
  (see below).
  The indexing worker also uses the parser runtime check and has no real
  embedding adapter, so the general handler claims nothing (INFRA-013).

Sources (read 2026-10-15): S4
<https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html>;
S5 <https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_SendMessage.html>;
<https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html>.

## Parser credential check in Lambda (INFRA-007 stage 3, 2026-10-15)

`verify_runtime` accepts `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` and
`AWS_SESSION_TOKEN` only when all four ADR-018 conditions hold:
`AWS_LAMBDA_FUNCTION_NAME` is set (a reserved variable only the Lambda runtime
sets), all three credentials are present with an `ASIA` (temporary STS)
access key and a non-empty session token, `PARSER_WORKER_ROLE` is
`restricted-parser` and `PARSER_WORKER_NETWORK` is `none` (both fixed by the
parser function's Terraform environment), and neither `OPENAI_API_KEY` nor
`ANTHROPIC_API_KEY` is present. Anywhere else, including Compose and CI, the
original rule rejects all five variables. The general function does not set
the parser role, so the shared check still rejects it there.

Before the parser runs in production, apply the ADR-018 Terraform change that
removes the parser role's `sqs:SendMessage` on the general queue; the
security review of the relaxation assumes it.

## Parser wake-up (INFRA-007 stage 3, 2026-10-15)

- **Flag:** `AI_QA_COPILOT_PARSER_WAKEUP_ENABLED` (exactly `true`; default
  off) with the existing `PARSER_QUEUE_URL` on the API function. **Production
  must set the flag**; without it uploads are stored and queued in the
  database but the parser function is never invoked.
  **In Terraform since 2026-10-20 and applied the same day** (targeted plan
  0 to add, 1 to change, 0 to destroy; see
  [First end-to-end uploads](#first-end-to-end-uploads-2026-10-20)): `compute_api` sets
  `AI_QA_COPILOT_PARSER_WAKEUP_ENABLED = "true"` on the API function only,
  next to the existing `PARSER_QUEUE_URL`. Once applied, every accepted
  upload wakes the parser automatically. The API role already has
  `sqs:SendMessage` on the parser queue (`EnqueueJobs`); the parser role
  still has none. No image rebuild is needed: the images from `109a4e0`
  already contain the sender. `AI_QA_COPILOT_GENERAL_WAKEUP_ENABLED` stays
  unset until INFRA-013 (the general worker has no embedding adapter yet).
- **Manual fallback:** if a wake-up is lost or the flag is off, send one by
  hand, as the owner did on 2026-10-20 (`$ParserQueueUrl` from the private
  notes or `aws sqs get-queue-url`):

  ```powershell
  aws sqs send-message --region us-east-1 --queue-url $ParserQueueUrl --message-body "wake-up"
  ```

  The body is never read; each message lets the parser claim one queued job.
- **Send:** after an accepted upload, once the parser job row is committed,
  the API sends one message with the fixed body `wake-up`, no identifiers and
  `DelaySeconds=0` (S5). It runs in the threadpool with a 2 s connect and 3 s
  read timeout and at most two attempts; a failure is logged as
  `parser_wakeup.send_failed` and the upload still returns 202. Rejected
  uploads send nothing.
- **Recovery:** each parser invocation claims one job, so every accepted upload
  sends its own wake-up. A lost wake-up is recovered by the document status
  reads, which re-send at most once per 60 s while any listed document is
  `parser_queued`; each re-send lets one more queued job be parsed.

## Parser outcome log line (2026-10-21)

Code only: **not in a deployed image yet** (the deployed images are from
`109a4e0`; it ships with the next rebuild).

**Why.** In production the parser logged nothing on success or on a normal
rejection, and a rejection's reason was lost: `reject()` stores only the
generic `PARSER_DOCUMENT_REJECTED` (the `ck_parser_jobs_failure_code`
constraint allows nothing else), and no route returns it. The stored code,
states, schema and API are unchanged; the reason now reaches the log only.

**Why INFO lines were missing.** The functions use the Text log format with no
application log level. The Lambda Python runtime then attaches its handler to
the root logger without setting a level, so the root stays at Python's default
WARNING and INFO records from loggers without their own level are dropped;
that is why `parser.batch` never appeared. The outcome line uses its own
logger, `ai_qa_copilot_api.parser_outcome`, whose level is set to INFO in
code, so its INFO records reach the runtime's handler. Failed outcomes are
logged at WARNING. `parser.batch` and the other INFO lines are unchanged and
still not visible.

**One line per claimed job**, when its outcome is final (an idle turn logs
nothing):

```text
event=parser.outcome outcome=<outcome> reason=<reason> sections=<n> requirements=<n|none> exc_type=<class|none>
```

| Field | Values |
|---|---|
| `outcome` | `accepted`, `rejected`, `failed`, `not_published` (the claim was lost; the reaper later records `PARSER_CLAIM_EXPIRED`) |
| `reason` | `none` (accepted), or one code from the closed set below |
| `sections` | sections stored; 0 unless accepted |
| `requirements` | requirement units the parser found; `none` when parsing did not run (rejected or failed before it). `0` with `PARSER_EVIDENCE_INVALID` means a file with no `REQ-…:` lines |
| `exc_type` | the exception class name for failed outcomes, else `none` |

**Closed reason set** (`ParserOutcomeReason`):

- Rejections, the codes the parser, reader and promotion raise:
  `PARSER_DOCUMENT_TYPE_UNSUPPORTED`, `PARSER_TEXT_ENCODING_INVALID`,
  `PARSER_TEXT_CODEPOINT_LIMIT`, `PARSER_LINE_COUNT_LIMIT`,
  `PARSER_LINE_SIZE_LIMIT`, `PARSER_SOURCE_PROVENANCE_INVALID`,
  `PARSER_SOURCE_INTEGRITY_INVALID`, `PARSER_EVIDENCE_INVALID`,
  `PARSER_VERSION_NOT_PENDING`, `PARSER_EVIDENCE_ALREADY_EXISTS`, and
  `PARSER_REJECTED_UNCLASSIFIED` for any other rejection text (which is
  compared, never logged).
- Failures: `PARSER_SOURCE_UNAVAILABLE` (quarantine read),
  `PARSER_DATABASE_UNAVAILABLE`, `PARSER_WORKER_EXCEPTION` (any other
  exception after the claim; replaces the bare `parser.post_claim_error`),
  `PARSER_OUTCOME_NOT_STORED` (the terminal state could not be written).
- Lost claim: `PARSER_CLAIM_NOT_ACTIVE`.

**Never logged:** document content or line text, filenames, project,
document, version, intake or job IDs, claim tokens, S3 keys, bucket names,
user identifiers, or exception messages. Tests feed distinctive values for
each and assert none reaches the log. A logging error is swallowed and never
fails or retries a job; SQS partial-batch behaviour is unchanged.

CloudWatch Logs Insights query for the parser log group (not run yet):

```text
filter @message like /event=parser\.outcome/
| parse @message "outcome=* reason=* " as outcome, reason
| stats count() by outcome, reason
```

## Production database, RDS for PostgreSQL (INFRA-003, 2026-10-16)

Code in `infra/modules/database`, plus the database subnets, route table,
security group and rules in `infra/modules/network`; **applied by the owner
on 2026-10-16** (see [First database apply, 2026-10-16](#first-database-apply-2026-10-16)).
It implements [ADR-020](adr/ADR-020-production-database-rds-postgresql.md).

**Resources:**

- `aws_subnet.database` (2), `aws_route_table.database` (no routes;
  postcondition) and its two associations, in two distinct zones.
- `aws_security_group.database`: ingress TCP 5432 from `egress-compute` and
  `parser` by security-group reference; no egress. Matching egress rules TCP
  5432 from `egress-compute` and `parser` to this group only.
- `aws_db_subnet_group.this` over the two database subnets.
- `aws_db_parameter_group.this`, family `postgres17`, keeping the family
  defaults; the only parameter is `rds.force_ssl = 1`, which is already the
  RDS default for PostgreSQL 15 and later and is pinned so TLS enforcement is
  explicit. Its `apply_method` is `pending-reboot`, matching what AWS reports
  for it, so plans show no permanent diff (see the 2026-10-16 apply). No
  tuning (INFRA-008).
- `aws_db_instance.this`: PostgreSQL `engine_version` (variable, 17.10 or
  later, default `17.10`), `db.t4g.micro`, gp3 20 GiB (fixed 3,000 IOPS and
  125 MiB/s baseline below 400 GiB, so no IOPS or throughput is set), Single-AZ,
  encrypted with the RDS AWS managed key (`aws/rds`), not publicly
  accessible, database `ai_qa_copilot`, master user `copilot_master` with the
  password generated and kept by RDS in Secrets Manager
  (`manage_master_user_password`; no password input, variable or state
  value), IAM database authentication enabled (planned parser method,
  unverified on 1 GiB per ADR-020), backup retention `backup_retention_period`
  (default 7 days), copy tags to snapshots, deletion protection on, final
  snapshot `<prefix>-postgres-final` on destroy, automatic minor version
  upgrades on, no Performance Insights, no Enhanced Monitoring, no storage
  autoscaling, no RDS Proxy, no read replica.
- `aws_cloudwatch_metric_alarm.cpu_surplus_credits_charged`:
  `CPUSurplusCreditsCharged` (`AWS/RDS`, Sum over 300 s) greater than 0. It
  has **no alarm action and no SNS topic** (no confirmed subscriber), so it is
  visible in the CloudWatch console only. The `FreeableMemory` alarm and its
  threshold are INFRA-008 (ADR-020: threshold OPEN).

**Not created here:** database users, grants, `CREATE EXTENSION` or any SQL
(INFRA-012); the endpoint in Lambda environment variables or secrets
(INFRA-008).

**Outputs** (production root): `database_instance_identifier`,
`database_endpoint_address`, `database_port`, `database_resource_id`
(DbiResourceId, for the `rds-db:connect` ARN), `database_master_user_secret_arn`
(the ARN only) and `database_security_group_id`. No password and no
connection string.

**New variables:** `database_availability_zones` and `database_subnet_cidrs`
(required; see `production.example.tfvars`), `database_engine_version`
(default `17.10`) and `database_backup_retention_period` (default 7, 1 to 35).

**Checkov suppressions** (inline, with reasons): `CKV_AWS_157` Multi-AZ
(Single-AZ by ADR-020), `CKV_AWS_118` Enhanced Monitoring and `CKV_AWS_353`
Performance Insights (cost), `CKV_AWS_129` log export to CloudWatch Logs
(cost: RDS would create a log group without retention; revisit in HARD-001)
and `CKV2_AWS_5` on the database security group (attached across modules).
Encryption at rest, public access, deletion protection, IAM authentication
and encryption in transit (`CKV2_AWS_69`, through `rds.force_ssl`) pass
without suppression.

**Expected recurring cost:** 13.98 USD per month for the database tier
(instance 11.68 plus gp3 2.30), from the ADR-020 cost section and its
sources; backup storage is free up to the provisioned database storage in
the Region (RDS FAQ, cited in ADR-020). No new price is claimed here.

**Engine version and family: confirmed 2026-10-16.** The owner's
`aws rds describe-db-engine-versions` output for us-east-1 lists PostgreSQL
17.5 to 17.11 with parameter group family `postgres17`; the default
`database_engine_version` stays `17.10`.

**Automatic minor upgrades.** In provider 6.68.0 `engine_version` on
`aws_db_instance` is optional and computed with no diff suppression, and
after a read the provider keeps the configured value only when the running
version starts with it plus a dot (`compareActualEngineVersion`); the docs
say "If `auto_minor_version_upgrade` is enabled, you can provide a prefix of
the version such as `8.0` (for `8.0.36`). The actual engine version used is
returned in the attribute `engine_version_actual`". A pinned `17.10` would
therefore show an in-place downgrade to `17.10` after RDS moves to 17.11,
which RDS rejects. The instance uses `lifecycle { ignore_changes =
[engine_version] }`: the variable sets the version at creation only, the
running version is `engine_version_actual`, and a deliberate version change
needs that entry removed for the change.

**Availability Zone.** The Single-AZ instance is placed in
`compute_availability_zone`, next to the Lambda subnets; a precondition
fails the plan if that zone is not one of `database_availability_zones`.

### First apply runbook (owner, local credentials)

Run from `infra/environments/production` in PowerShell, under the
[local-credential apply exception](#local-credential-apply-exception). Do not
record account or resource identifiers in the repository.

1. Add `database_availability_zones` (two distinct zones) and
   `database_subnet_cidrs` to `production.tfvars` (ignored by Git), using
   `production.example.tfvars` as the template.
2. Re-check (confirmed on 2026-10-16; repeat in case the offering changed)
   the engine versions and parameter group family offered in the Region
   (read-only call):

   ```powershell
   aws rds describe-db-engine-versions --region us-east-1 --engine postgres --query "DBEngineVersions[?starts_with(EngineVersion, '17.')].[EngineVersion,DBParameterGroupFamily]" --output table
   ```

   If 17.10 is not listed but a later 17.x is, set `database_engine_version`
   to it; if the family is not `postgres17`, stop and report. Also confirm
   that `compute_availability_zone` is one of `database_availability_zones`:
   the instance is placed in the compute zone, and the plan fails otherwise.
3. Initialize with the real backend (`terraform init -backend-config=backend.hcl`).
4. Plan the network and the database only:

   ```powershell
   terraform plan "-var-file=production.tfvars" "-target=module.network" "-target=module.database" "-out=tfplan"
   ```

   Do not add `-target=module.data_plane`: its input
   `demo_cloudfront_distribution_arn` comes from `module.compute_api`, so
   targeting it pulls in the CloudFront distribution and the bucket
   policies (seen in the first targeted plan on 2026-10-16).

5. Read the **whole** plan. Expect the new database resources (two subnets,
   a route table and two associations, the database security group and four
   security-group rules, the DB subnet group, the parameter group, the DB
   instance and the alarm): 14 to add on 2026-10-16. If the plan destroys or
   replaces any existing resource, or lists anything in `module.compute_api`
   or `module.data_plane`, stop and do not apply.
6. Apply the saved plan (`terraform apply tfplan`). Creating the instance can
   take several minutes.
7. Record `terraform output database_resource_id` and
   `terraform output database_endpoint_address` in the owner's private notes
   (they are needed for INFRA-008 and INFRA-012); do not commit them.
8. Not acceptance evidence by itself: INFRA-003 still needs connectivity from
   the functions, the INFRA-012 migration (including `CREATE EXTENSION
   vector`) and a backup restore test.

### Destroy procedure

Deletion protection is on, so a destroy fails until it is turned off:

1. Change `deletion_protection` to `false` in `infra/modules/database/main.tf`
   on a branch, plan and apply that change only (`"-target=module.database"`).
2. Run the destroy plan for the database (`terraform plan -destroy
   "-var-file=production.tfvars" "-target=module.database" "-out=destroyplan"`),
   read it, and apply it. RDS takes the final snapshot
   `<prefix>-postgres-final`; if a snapshot with that name already exists,
   delete or rename it first or the destroy fails.
3. The RDS-managed master secret is deleted with the instance. The final
   snapshot remains and is billed as backup storage once the instance's
   provisioned storage no longer covers it; delete it when it is no longer
   needed.
4. Restore deletion protection in code before any new database is created.

## Parser database credential and verify-full (INFRA-008 Stage B, 2026-10-19)

**Update (2026-10-19, owner run):** merged to `main` at `109a4e0`; all five
images rebuilt and pushed, the parser secret container and the runner
applied, `status`, `create_app_user` with `rotate` and `create_parser_user`
invoked, runner off again. See
[Stage B rollout, 2026-10-19](#stage-b-rollout-2026-10-19). Applied and run,
**not Accepted**. The paragraphs below describe the code as merged.

The decision is recorded in
[ADR-021](adr/ADR-021-parser-database-credential.md) (owner decision
2026-10-18): the ADR-018 fallback for the parser, no IAM database
authentication.

### RDS CA bundle and `sslmode=verify-full`

- File: `apps/api/certs/rds-global-bundle.pem`, the RDS global bundle for all
  commercial Regions, downloaded on 2026-10-19 from
  <https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem>.
  174,560 bytes, 114 certificates, all self-signed root CAs, none expired;
  earliest expiry 2061-05-18, latest 2126-09-02. It contains the us-east-1
  `Amazon RDS us-east-1 Root CA RSA2048 G1` (valid 2021-05-25 to 2061-05-25),
  which is the CA of `rds-ca-rsa2048-g1`, the default CA for new instances.
  **sha256 `90a6f1a7978a1b1b096dca6c57511ca48d3b8cf052f8e704baf358f34ea2f21b`**,
  asserted by `test_lambda_images.py`; **on 2026-10-19 the owner's fresh
  download matched this sha256** (runbook step 1). `.gitattributes` keeps it byte-exact
  (`-text`) and one `.gitignore` exception allows it (all other `*.pem` stay
  ignored).
- Why the global bundle: RDS documents it for any commercial Region and says
  the trust store needs only the root CAs, which is all it contains. The
  instance's CA identifier was not read from AWS (no AWS call); RDS documents
  `rds-ca-rsa2048-g1` as the default, and the bundle holds all three us-east-1
  roots (RSA2048, RSA4096, ECC384).
- `Dockerfile.lambda` copies it into **all five images** (api, parser,
  general, executor, migrate) at `/var/task/certs/rds-global-bundle.pem`;
  nothing is downloaded during a build. **Every image digest changes.**
- Every URL the runner builds or writes, and its own master connection, now
  use `sslmode=verify-full&sslrootcert=/var/task/certs/rds-global-bundle.pem`:
  the application URL (`create_app_user`), the parser URL
  (`create_parser_user`), the Alembic URL and the psycopg master connection.
  SQLAlchemy 2.0.51 passes both query parameters unchanged to psycopg (checked
  with `create_connect_args`); the URL shows the path percent-encoded, which
  `make_url` decodes. libpq `verify-full` checks the CA and the host name.
  Local Compose and test paths (no TLS) are unchanged. verify-full itself is
  **not testable locally**.
- **The `database-url` value written on 2026-10-17 said
  `sslmode=require`.** It was rewritten with `create_app_user` and
  `"rotate": true` on 2026-10-19 (runbook step 6; see the rollout record); no
  API or general function existed, so no warm environment held the old
  password.

### Parser role (`create_parser_user`)

The parser handler reads `DATABASE_URL` in
`lambda_workers.build_parser_composition`. A `DATABASE_URL` in its environment
passes the ADR-009 runtime check unchanged: the check forbids only
`OPENAI_API_KEY`, `ANTHROPIC_API_KEY` and the AWS key variables (the latter
relaxed under the ADR-018 conditions), so `parser_worker.py` is unchanged.

New runner action `{"action": "create_parser_user"}` (role from
`PARSER_DB_USER`, default `ai_qa_copilot_parser`; `"rotate": true` resets the
password and re-applies the grants): a non-superuser login role, password sent
only as a SCRAM verifier, every table first `REVOKE ALL`, then only:

| Table | Privileges | Parser code path |
|---|---|---|
| `parser_jobs` | SELECT, UPDATE | claim, lease, accept/reject/fail, reaping (`parser_job_claims.py`, `parser_evidence_promotion.py`) |
| `document_versions` | SELECT, UPDATE | `parser_version_id` set on promotion |
| `parser_versions` | SELECT, INSERT | first-use insert of the parser version |
| `source_locations`, `document_sections` | SELECT, INSERT | evidence rows, after an existence check |
| `indexing_jobs` | SELECT, INSERT | the queued indexing job created with the promotion |
| `document_intakes`, `documents` | SELECT | source checks |

No DELETE, no default privileges, no schema CREATE, nothing on any other table
(including `alembic_version`). The URL goes to the new `parser-database-url`
secret (`PARSER_DATABASE_URL_SECRET_ARN`), role and grants first, secret last;
the response has booleans and counts only (`tables_granted` 8,
`read_only_tables` 2). `apply_grants` never touches the parser role; its
grants are re-applied only by `create_parser_user` with `rotate` (a deliberate
choice: no separate parser grants action). The PostgreSQL integration test
runs as the parser role and checks the allowed and refused statements;
**`db-check` passed locally on 2026-10-19 (owner run: 151 passed, including
this test)**.

**Adding a parser table later.** If a future migration adds a table the
parser writes, add it to `PARSER_TABLE_GRANTS` and run `create_parser_user`
with `"rotate": true` to grant it: `apply_grants` does not touch the parser
role. A rotate also changes the parser password and rewrites the
`parser-database-url` secret, so the compute module must be re-applied for
the parser to receive the new `DATABASE_URL`.

### Terraform

- `data_plane`: a new secret container `ai-qa-copilot-production/parser-database-url`
  (no version, no value; `CKV_AWS_149` and `CKV2_AWS_57` suppressed with the
  same reasons as the other two). It is **not** in `application_secrets`, so
  the api and general roles cannot read it; no function role can.
- `migration`: `secretsmanager:PutSecretValue` on that exact ARN for the
  migrate role (write only, no read), and `PARSER_DATABASE_URL_SECRET_ARN`
  and `PARSER_DB_USER` in its environment.
- `compute_api`: `parser_database_url_enabled` (bool, default **false**, not
  nullable). **False:** the parser has no `DATABASE_URL` and fails closed
  (its composition reports the pre-claim unavailable error, so SQS retries).
  **True:** `data aws_secretsmanager_secret_version.parser_database_url`
  reads the secret at plan time and the parser environment gets
  `DATABASE_URL` (wrapped in `sensitive()`); the secret must already hold a
  value, **otherwise the plan fails**. The parser is the only function whose
  environment holds a database URL.
- **Accepted exposure (ADR-018, ADR-021):** the parser URL, including its
  password, is stored in **Terraform state** and in the **Lambda function
  configuration**. The provider schema marks `secret_string` sensitive, so
  plans redact it; `aws_lambda_function.environment.variables` is not itself
  marked sensitive and state is not encrypted beyond the bucket's SSE-S3.
  Rotation: `create_parser_user` with `rotate`, then a re-apply of the compute
  module.
- `CKV_AWS_173` reason updated: the parser environment holds that one
  credential, by ADR-018, only while the flag is true.
- Checkov 3.3.20: 381 passed, 0 failed, 63 skipped; the only change against
  `main` is the two suppressions on the new secret (passed count unchanged).

**Not in this stage:** the memory alarm threshold (ADR-020 stays OPEN), any
`rds_iam` grant, the instance's `iam_database_authentication_enabled`
setting (left as is; whether it costs memory is unmeasured, OPEN), rotation
automation, the compute apply, any API/general bootstrap change.

**Readings** (owner, no application connections):

- 2026-10-18: `FreeableMemory` hourly minimum about 74 to 97 MiB; `SwapUsage`
  about 175 to 207 MiB.
- 2026-10-19 (24 hourly points, converted as bytes / 1,048,576):
  `FreeableMemory` hourly minimum about 77 to 122 MiB; `SwapUsage` hourly
  average about 191 to 217 MiB; swap daily peak about 163 MiB (Oct 17), 207
  MiB (Oct 18) and 217 MiB (Oct 19), growth slowing.

Recorded readings, not a verdict; the threshold stays OPEN. The memory cost
of IAM authentication remains unmeasured (AWS: 300 to 1000 MiB extra).

**Cost.** One more secret: **+0.40 USD per month** (AWS Price List
`AWSSecretsManager` us-east-1, publication 2026-09-11, re-read 2026-10-19:
0.40 USD per secret, 0.05 USD per 10,000 API requests). Running total
against the 22.14 USD recorded for INFRA-008 Stage A: **22.54 USD per month
plus API calls**; the parser makes no Secrets Manager call. Not a total for
everything. No other new cost.

### Stage B runbook (owner, local credentials, PowerShell)

Under the [local-credential apply exception](#local-credential-apply-exception).
**Stop rule** for every plan: stop on any destroy or replace (except step 7),
anything in `module.compute_api` before step 8 (other than the three moved
objects below, which must show as moved, not added, changed or destroyed),
any IAM permission beyond the ones above, or `DATABASE_URL` in any function
environment other than the parser's.

#### Targeted plans while `demo_cdn_enabled` is true

Owner-observed on 2026-10-19: the first targeted plan after the merge failed
with "Moved resource instances excluded by targeting". The `demo_cdn_enabled`
change moved three objects in state to `[0]` addresses: the CloudFront
origin access control (applied on 2026-10-13) and the two managed-policy data
sources. A targeted plan must include them. While `demo_cdn_enabled` is true,
add these three options to every targeted plan of `module.migration` or
`module.data_plane` (in this runbook, the migration runbook and the secret
values runbook). These are the unindexed forms the owner ran successfully on
2026-10-19:

```powershell
'-target=module.compute_api.data.aws_cloudfront_cache_policy.optimized' '-target=module.compute_api.data.aws_cloudfront_response_headers_policy.security' '-target=module.compute_api.aws_cloudfront_origin_access_control.demo'
```

For example, step 5 below becomes:

```powershell
terraform plan "-var-file=production.tfvars" '-target=module.data_plane.aws_secretsmanager_secret.parser_database_url' '-target=module.migration' '-target=module.compute_api.data.aws_cloudfront_cache_policy.optimized' '-target=module.compute_api.data.aws_cloudfront_response_headers_policy.security' '-target=module.compute_api.aws_cloudfront_origin_access_control.demo' "-out=tfplan"
```

The plan must show the origin access control as moved, with no change,
replace or destroy on it. Whether the extra options are still needed once
the moves are in state is not verified; keep them while the flag is true.
With `demo_cdn_enabled = false` the applied origin access control is
destroyed; see the expected plan in the `demo_cdn_enabled` owner steps.

1. **Verify the bundle** against a fresh download (repository root):

   ```powershell
   $Url = "https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem"
   $File = Join-Path $env:TEMP ("rds-global-bundle-" + [guid]::NewGuid().ToString() + ".pem")
   try {
       Invoke-WebRequest -Uri $Url -OutFile $File -UseBasicParsing
       (Get-FileHash -Algorithm SHA256 -LiteralPath $File).Hash.ToLower()
       (Get-FileHash -Algorithm SHA256 -LiteralPath "apps\api\certs\rds-global-bundle.pem").Hash.ToLower()
   } finally {
       Remove-Item -LiteralPath $File -Force -ErrorAction SilentlyContinue
   }
   ```

   Both lines must print the recorded sha256. If AWS has published a new
   bundle, stop: replacing the file is a code change (file, test, docs).
2. **Rebuild all five images** from the merged commit:
   `py scripts/build_lambda_images.py`, then
   `py scripts/build_lambda_images.py --function migrate`.
3. **Push all five** with the [image push runbook](#image-push-runbook-owner-local-credentials)
   (the `foreach` list becomes `"api", "parser", "general", "executor",
   "migrate"`), and read the five digests back.
4. **Private tfvars:** the four `image_uris` and `migration_image_uri` take the
   new digests.
5. **Parser secret container and runner:**

   ```powershell
   terraform plan "-var-file=production.tfvars" '-target=module.data_plane.aws_secretsmanager_secret.parser_database_url' "-out=tfplan"
   ```

   Expect 1 to add; apply. Then set `migration_enabled = true` and plan
   `'-target=module.migration'`: expect 6 to add (the runner was turned off
   on 2026-10-17), with the inline policy holding `WriteParserDatabaseUrlSecret`
   and the environment holding `PARSER_DATABASE_URL_SECRET_ARN` and
   `PARSER_DB_USER`; apply. Both plans need the three extra options above.
   On 2026-10-19 the owner ran the two as one plan with
   `migration_enabled = true` (the combined example above): 7 to add.
6. **Invoke** with the [migration runbook](#migration-runbook-owner-local-credentials)
   step d block, in order: `'{"action":"status"}'`,
   `'{"action":"create_app_user","rotate":true}'` (rewrites `database-url`
   with `verify-full`; also proves the runner's own `verify-full` master
   connection), then `'{"action":"create_parser_user"}'` (expect
   `role_created` true, `secret_written` true, `tables_granted` 8,
   `read_only_tables` 2).
7. **Runner off:** `migration_enabled = false`, plan `'-target=module.migration'`
   with the three extra options: 6 to destroy, nothing else; apply.
8. **At the compute apply:** set `parser_database_url_enabled = true`. The plan
   reads the parser secret; the parser function's environment shows a
   sensitive value and no other function shows `DATABASE_URL`. If the plan
   fails reading the secret, step 6 did not write it.

### Stage B rollout, 2026-10-19

Owner-observed facts; the account ID, registry host, database endpoint and
secret ARNs stay in the owner's private notes.

**Images.** All five rebuilt from `main` at `109a4e0` and pushed to the
immutable ECR repositories, tag = the commit SHA. Each is a single OCI image
manifest. In each image the file sha256 of `certs/rds-global-bundle.pem` is
`90a6f1a7978a1b1b096dca6c57511ca48d3b8cf052f8e704baf358f34ea2f21b` (the
recorded value).

| Image | ECR digest | ECR size (bytes) |
|---|---|---|
| `api` | `sha256:372901723953f101f7adab966a58dcb23d9199a5e4f64c5b850782cf55d2545c` | 243,699,315 |
| `parser` | `sha256:f68d4db394cb75989f8c7a2b03f7f459d71fbda5e48272628d277400fc0c22be` | 243,699,337 |
| `general` | `sha256:6a5b4ff64111bd4704c3e9eb2cb311d696698d48e1b775e7e78db41610e96737` | 243,699,339 |
| `executor` | `sha256:6a73d4ffe3079de5c85c23b0135ff3b988d2b36c7b4e72f37d3bed2086d6a245` | 243,699,341 |
| `migrate` | `sha256:128a69b6cea549cf691f3c459b2491fc18c099c133baeb9bb34a92e0ebb7ecf1` | 244,594,205 |

ECR scan on push complete on all five: HIGH 12, MEDIUM 20, LOW 5, UNDEFINED 1
each (shared base layers). Not triaged; the SG-07 context in the
[INFRA-009 push record](#push-record-2026-10-16) is unchanged.

**Plans and applies.**

1. The first targeted plan after the merge failed with "Moved resource
   instances excluded by targeting" (see
   [Targeted plans while `demo_cdn_enabled` is true](#targeted-plans-while-demo_cdn_enabled-is-true)).
2. With the three extra options: the parser secret container and the runner
   (`migration_enabled = true`, new digest) in one targeted plan, 7 to add
   (six runner resources plus the `parser-database-url` container); apply 7
   added.
3. After the invocations, `migration_enabled = false`: 0 to add, 0 to
   change, 6 to destroy; applied. The ECR repositories, the secrets and the
   images are kept.

**Invocations:**

| Action | Result |
|---|---|
| `status` | `at_head` true, `pgvector_version` `0.8.2` |
| `create_app_user` with `rotate` | `role_created` false, `password_rotated` true, `secret_written` true, `tables_granted` 27, `append_only_tables` 20 |
| `create_parser_user` | `role_created` true, `password_rotated` false, `secret_written` true, `tables_granted` 8, `read_only_tables` 2 |

The `status` call was the first real `verify-full` connection to RDS, made
from the migrate image (the runner's master connection). `create_app_user`
rewrote `database-url` with `verify-full` and applied the tighter grants on
RDS. The `parser-database-url` secret's `LastChangedDate` is set. No secret
value was read.

**Readings** (24 hourly points, no application connections, MiB = bytes /
1,048,576): `FreeableMemory` hourly minimum about 77 to 122 MiB; `SwapUsage`
hourly average about 191 to 217 MiB. Recorded, not a verdict; the ADR-020
threshold stays OPEN.

**Not verified:**

- That the application and parser roles log in to RDS (their SCRAM logins
  are verified only on local PostgreSQL).
- `verify-full` from the api, general and parser images (only the migrate
  image has connected).
- What a Lambda timeout does to an open transaction.
- `openai-api-key` is still **empty**.

INFRA-008 Stage B and INFRA-012 are applied and run, **not Accepted** until
the roles are shown to connect from functions.

**Next actions:**

- The compute apply needs the four function digests above in `image_uris`,
  the `openai-api-key` value, `parser_database_url_enabled = true`, and the
  CloudFront decision (October 20: `demo_cdn_enabled = false` if the case is
  unresolved).
- SG-07 disposition of the scan findings before the December 6 freeze.
- The weekly base-digest check ([Refresh the base image digest](#refresh-the-base-image-digest)).

**Update (2026-10-20):** the compute apply ran and the application role
connected from the API function over `verify-full`; see
[Compute apply and owner API check, 2026-10-20](#compute-apply-and-owner-api-check-2026-10-20).

## Compute apply and owner API check, 2026-10-20

Owner-observed facts. The account ID, API endpoint, user pool and client IDs,
the owner's email address and `sub`, and any AWS support case or request ID
stay in the owner's private notes.

### Targeted apply with `demo_cdn_enabled = false`

The AWS CloudFront verification case was still open, so the owner set
`demo_cdn_enabled = false` in the private tfvars. Targeted apply: **2 added,
3 changed, 1 destroyed**:

- destroyed: the CloudFront origin access control applied on 2026-10-13;
- added: the two `tls_only` bucket policies;
- changed in place: the parser, api and general role policies.

`aws iam get-role-policy` on the parser role shows exactly the statements
`WriteOwnLogs`, `ConsumeParserQueue` and `ReadQuarantine`. The parser role no
longer has `sqs:SendMessage`, which closes that ADR-018 precondition in AWS.

### Secret value, tfvars and the compute apply

- `openai-api-key` set with the [secret values runbook](#secret-values-runbook-owner-local-credentials)
  secure prompt; version `AWSCURRENT`; the value was never read back.
- The private tfvars received the four function digests from the
  [Stage B rollout](#stage-b-rollout-2026-10-19) and
  `parser_database_url_enabled = true`.
- Full compute apply: **plan 20 to add, apply 20 added**: the four
  functions, the HTTP API (API Gateway), the Cognito user pool and client,
  the ECR pull policies, three event source mappings (the execution mapping
  disabled), the API invoke permission and the `FreeableMemory` alarm. No
  CloudFront resource.

### First requests and API memory

- `/health` returned 200.
- The first cold start at 512 MB hit the 10 s Lambda init limit
  (`INIT_REPORT` `Init Duration` 9999.62 ms, status timeout); the request
  took about 10.3 s.
- After the owner raised the API to 1769 MB with the CLI, a cold request
  took 2.7 s (`Init Duration` 1357.77 ms, `Duration` 598.21 ms). Max Memory
  Used stayed about 176 to 180 MB, so the cause was CPU. This was then
  codified in Terraform (PR #201; see
  [API memory, 2026-10-20](#api-memory-2026-10-20)).
- After the owner-subject apply below: cold start 2.8 s, `Init Duration`
  1422.54 ms. Warm requests 4.65 ms and 6.57 ms.

### Owner user

- Created in the Cognito pool with `admin-create-user` and
  `--message-action SUPPRESS` (no invitation email).
- A permanent password set with `admin-set-user-password`, read from a
  secure prompt. **Known weakness:** the password was then passed to the AWS
  CLI as a command-line argument, so it may be visible to other processes on
  the workstation while the command runs and may be kept in shell history.
  Use a password that is unique to this account and used nowhere else, and
  change it if the workstation is shared or the history is kept.
- `UserStatus` `CONFIRMED`.
- Its `sub` was set as `cognito_owner_subject` in the private tfvars and
  applied: 1 changed (the API function's environment).

### Owner API check results

- Without a token: `/projects` returned **401** "Invalid or missing
  credentials".
- With an SRP login (procedure below): `/projects` returned **200 `[]`** on a
  cold request (`Init Duration` 1429.33 ms, `Duration` 1332.41 ms).

**What this shows:** the owner check passes (a validated Cognito access
token whose subject matches `cognito_owner_subject`); the secrets bootstrap
loaded both secrets at cold start; the application role logged in to RDS
over `sslmode=verify-full` from the API function and ran a SELECT.

**Not shown by this check:** INSERT or UPDATE by the application role; any
connection by the parser or general roles; the OpenAI call; `verify-full`
from the parser and general images; what a Lambda timeout does to an open
transaction.

**Update (later on 2026-10-20):** the
[first end-to-end uploads](#first-end-to-end-uploads-2026-10-20) show two of
these. The application role's INSERT is shown by the accepted uploads: the
intake inserted the document and version rows. The parser role's writes are
shown by the `parsed` / `accepted` results, which the parser role wrote after
logging in over `verify-full` from the parser image. Still not shown:
UPDATE by the application role; any connection by the general role or
`verify-full` from the general image; the OpenAI call; what a Lambda timeout
does to an open transaction.

**CloudFront:** the AWS case had no reply as of 2026-10-20. *(Updated
2026-10-22: the request was declined on 2026-10-21, and the guest page has
been served over HTTPS from Cloudflare Pages since 2026-10-22; see
[First deployment, 2026-10-22 UTC](#first-deployment-2026-10-22-utc).)*

**Status:** INFRA-012 acceptance evidence is recorded (the application role
connected from a function); acceptance is the owner's call, so INFRA-012
stays **not Accepted** until the owner records it. INFRA-008 Stage B stays
**not Accepted**: the parser's own login is not yet shown.

**Next actions:**

- Create a project and upload a synthetic Markdown file, to exercise INSERT,
  the quarantine, the SQS wake-up and the parser's database login.
- Measure parser and general cold starts (parser timeout 15 s; the init
  limit is 10 s for every function).
- SG-07 disposition of the scan findings before the December 6 freeze.
- The weekly base-image digest check
  ([Refresh the base image digest](#refresh-the-base-image-digest)).

**Update:** the upload, the parser's login and the wake-up were exercised
later on 2026-10-20; see
[First end-to-end uploads, 2026-10-20](#first-end-to-end-uploads-2026-10-20).

### Owner API check (owner, local credentials, PowerShell)

Written from the owner's 2026-10-20 run; this exact text has not been re-run.
It signs in with SRP, calls one owner route and keeps the token in memory
only.

- `pycognito` 2024.5.1 runs through `uv run --no-project --with`, so it is
  installed in a throwaway environment, not in the repository's lock.
- **Dummy AWS credentials** are set for that process only. SRP
  `InitiateAuth` needs no AWS signature, but boto3 still resolves
  credentials; without the dummies it tried the `aws login` credential
  provider, and the first attempt failed with `MissingDependencyException`
  for `botocore[crt]`.
- The password is read with `getpass`; the access token is used in-process
  and nothing is written to disk except the temporary script, which is
  deleted afterwards.

From `infra/environments/production`:

```powershell
$Region = "us-east-1"
$PoolId = terraform output -raw cognito_user_pool_id
$ApiUrl = terraform output -raw http_api_endpoint
$ClientId = aws cognito-idp list-user-pool-clients --region $Region --user-pool-id $PoolId --query "UserPoolClients[0].ClientId" --output text
$Owner = Read-Host "Owner sign-in email"
$Script = Join-Path $env:TEMP ("owner-api-check-" + [guid]::NewGuid().ToString() + ".py")
@'
import getpass
import sys
import urllib.error
import urllib.request

from pycognito import Cognito

pool_id, client_id, api_url, owner = sys.argv[1:5]
user = Cognito(pool_id, client_id, username=owner)
user.authenticate(password=getpass.getpass("Owner password: "))
request = urllib.request.Request(
    api_url.rstrip("/") + "/projects",
    headers={"Authorization": "Bearer " + user.access_token},
)
try:
    with urllib.request.urlopen(request, timeout=35) as response:
        print(response.status, response.read().decode())
except urllib.error.HTTPError as error:
    print(error.code, error.read().decode())
'@ | Set-Content -Encoding utf8 -LiteralPath $Script
$Saved = @{ Id = $env:AWS_ACCESS_KEY_ID; Key = $env:AWS_SECRET_ACCESS_KEY; Profile = $env:AWS_PROFILE; Region = $env:AWS_DEFAULT_REGION }
try {
    Remove-Item Env:AWS_PROFILE -ErrorAction SilentlyContinue
    $env:AWS_ACCESS_KEY_ID = "dummy"
    $env:AWS_SECRET_ACCESS_KEY = "dummy"
    $env:AWS_DEFAULT_REGION = $Region
    uv run --no-project --with "pycognito==2024.5.1" python $Script $PoolId $ClientId $ApiUrl $Owner
} finally {
    $env:AWS_ACCESS_KEY_ID = $Saved.Id
    $env:AWS_SECRET_ACCESS_KEY = $Saved.Key
    $env:AWS_PROFILE = $Saved.Profile
    $env:AWS_DEFAULT_REGION = $Saved.Region
    Remove-Item -LiteralPath $Script -Force -ErrorAction SilentlyContinue
}
```

Expected: `200 []` before any project exists. A `401` means the token was
refused (wrong client, expired token, or a `sub` that does not match
`cognito_owner_subject`). The check without a token is the same request with
no `Authorization` header (`Invoke-WebRequest "$ApiUrl/projects"`), which
must return 401. Do not print or save the token.

*Note (2026-11-30, backend audit, kept outside the repository):* a 401 can
also come from a failed JWKS fetch, not only from a refused token.
`PyJWKClientConnectionError` subclasses `PyJWKClientError`, which subclasses
`PyJWTError`. `auth.py:296-297` catches `PyJWTError` and raises
`InvalidCredentialsError`, which becomes 401 `invalid_or_missing_credentials`
(`auth.py:353-358`). The API reaches the Cognito JWKS endpoint through the NAT
instance. So during a NAT or Cognito outage a signed-in owner can see 401, and
the audit event records a credential failure, not an outage. These docs give
no procedure to tell the two cases apart.

## First end-to-end uploads, 2026-10-20

Owner-observed facts. Project, document and version IDs, the API endpoint,
queue URLs and the owner's sign-in stay in the owner's private notes.

**Deployed state.** The compute stack is applied: the four function images
from `109a4e0` ([Stage B rollout](#stage-b-rollout-2026-10-19) digests), the
API at 1769 MB (in Terraform since PR #201), the parser at 512 MB and the
general worker at 1024 MB. Owner sign-in with Cognito SRP works, and
`GET /projects` returned 200 with an empty list for the new owner (see
[Owner API check results](#owner-api-check-results)).

### Database logins

- The application role and the parser role both log in to RDS over
  `sslmode=verify-full`.
- The parser claims `parser_jobs` rows and writes its results (accepted
  evidence, or the rejected terminal state).

### Upload results

| Upload | Outcome | Reading |
|---|---|---|
| Markdown with no `REQ-…:` lines | `status` `parse_failed`, `parser_stage` `rejected` | Correct behaviour: for Markdown the parser keeps only requirement lines, and promotion rejects an empty result. |
| Valid Markdown and text files | `status` `parsed`, `parser_stage` `accepted`, `indexing` `indexing_not_enabled` | Expected until INFRA-013. |
| A valid file after the wake-up flag was applied | `parser_queued` to `parsed` in about 6 s, no manual wake-up | The API's wake-up reached the parser. |

**Known diagnosability gap.** The specific rejection reason is not stored,
logged or returned. `claims.reject()` writes only the generic
`PARSER_DOCUMENT_REJECTED`, and the `ck_parser_jobs_failure_code` constraint
allows only that value for `rejected`; no API route returns
`parser_jobs.failure_code`; and the parser handler logs only a batch count.
The status's `rejection_code` is the intake's own code, so it is null for any
parser-stage outcome. Surfacing the reason needs a log line or a migration.

**Deduplication.** Intake deduplicates by a project-scoped content hash: the
same bytes uploaded again to the same project return the existing intake
instead of a new one. A re-test needs changed bytes.

### Parser wake-up applied

The `AI_QA_COPILOT_PARSER_WAKEUP_ENABLED` change (PR #204) was applied with
a targeted plan: **0 to add, 1 to change, 0 to destroy** (the API function's
environment). Uploads now wake the parser automatically. The manual
`aws sqs send-message ... --message-body "wake-up"` remains the fallback
([Parser wake-up](#parser-wake-up-infra-007-stage-3-2026-10-15)).

### Memory readings

Single readings, **not a baseline**:

| Function | Configured | Max Memory Used | Init Duration |
|---|---|---|---|
| API | 1769 MB | 176 MB | see [First requests and API memory](#first-requests-and-api-memory) |
| Parser | 512 MB | 197 MB | about 1.4 to 3.1 s |
| General | 1024 MB | not measured | not measured |

The parser's init stays well under the 10 s Lambda init limit at 512 MB in
these readings; its timeout is 15 s. Measure the parser and general worker
under load before changing either.

### SG-07 disposition register

Dispositions of scan and dependency findings against
[SG-07](THREAT_MODEL.md#14-security-release-gates). An accepted risk is
still an **unresolved** finding for SG-07 and blocks release until it is
closed. *(This rule is superseded on 2026-11-29 by the register rule below and
kept as history.)*

**Register rule (OWNER DECISION, 2026-11-29).** This **changes** the
register's rule:

- **What now blocks release:** Critical and High findings. Medium and Low
  findings need a documented disposition.
- **Why:** the change aligns the register with the SG-07 gate text in
  [THREAT_MODEL section 14](THREAT_MODEL.md#14-security-release-gates), which
  reads "Zero unresolved Critical or High secret, SAST, dependency, container,
  or IaC findings. Medium findings require documented disposition."
- **The gate text itself is unchanged.**
- **History:** the stricter rule above (an accepted risk blocks release until
  closed) dates from 2026-10-20, when item 2 still carried HIGH findings.

**SG-07 status (OWNER DECISION, 2026-11-29):** SG-07 is NOT met by the gate's
literal text: one dev-only High (item 11, zod) is accepted, not resolved.
Every other finding is dispositioned. The owner accepts this exception and
does not treat it as blocking the 2026-12-20 release (OWNER DECISION
2026-11-29). Container and secret scan evidence: archived on 2026-11-30 in
[`docs/evidence/sg-07-scan-2026-11-30/`](evidence/sg-07-scan-2026-11-30/README.md)
(HARD-005 deliverable (d); owner-run).

The status rests on these rows:

- **Item 11:** the one dev-only High, accepted and not resolved.
- **Item 2:** two Medium container findings, dispositioned as an accepted risk
  until 2027-01-15.
- **Item 9:** a dev-only Moderate finding, dismissed with a revisit trigger.
- **Item 6:** closed on 2026-11-29 for the four deployed functions, on item 7's
  recorded text.
- **Item 10:** dispositioned on 2026-11-29 as a Medium under the register rule.
  Not closed.
- **Container and secret categories (updated 2026-11-30):** the container
  category now rests on the archived ECR scan results for the four deployed
  digests, and the secret category on the archived settings capture. Both are
  owner-run, in
  [`docs/evidence/sg-07-scan-2026-11-30/`](evidence/sg-07-scan-2026-11-30/README.md).
  Before that, they rested on the owner's console reads and the 2026-07-21
  capture. The register's other rows are unchanged.

**Release (OWNER DECISION, 2026-11-29):** the owner does not treat the item 11
exception as blocking the 2026-12-20 release. Under the register rule, a High
finding blocks release, so this is an owner exception and not the rule's
result. SG-02, the SG-03 allowed path, SG-08 and the EVAL-007 clause remain
**UNMET**. HARD-002 was accepted under the 2026-11-13 amendment; "accepted"
means that the amended acceptance was applied, not that all gates passed.

| # | Finding | Scope | Disposition (2026-10-20) | Close condition |
|---|---|---|---|---|
| 1 | PYSEC-2026-4320 (GHSA-6q48-6c7w-9gw2): `certifi` trusts the emSign ECC Root CA - G3, under which compromised intermediates were revoked; fixed in 2026.10.19 | `uv.lock` fixed on `main` (certifi 2026.10.19, PR #204). The five deployed images (`109a4e0`) still contain certifi 2026.7.22 | **Risk accepted by the owner** until the next image rebuild, which is combined with SG-07 item 2. **Update (2026-10-22):** the five-image rebuild is prepared on branch `build/base-refresh-rebuild-prep` with the new base pin; the images are not yet built, scanned or verified, so this item stays **open**. **Closed 2026-10-22 for the four deployed functions** (`api`, `parser`, `general`, `executor`): certifi 2026.10.19 and pypdf 6.21.1 were verified inside the built images before the push, and the deployed digests were verified after the apply ([Combined five-image rebuild, 2026-10-22](#combined-five-image-rebuild-2026-10-22)). The `migrate` image was rebuilt and pushed with the same versions; the migration runner is not deployed. | All five images rebuilt and redeployed at the AWS base-image refresh or before the December 6 freeze, whichever comes first. The rebuild must verify the certifi version inside each built image |
| 2 | ECR scan on all five images: HIGH 12, MEDIUM 20, LOW 5, UNDEFINED 1 each (Amazon Linux 2023 OS packages in the shared base layers) | Deployed images | Open, not triaged; waiting on an AWS base-image refresh ([Refresh the base image digest](#refresh-the-base-image-digest)). **Update (2026-10-22):** the refresh is available (new base digest) and pinned on branch `build/base-refresh-rebuild-prep`; not yet built, scanned or verified, so this item stays **open**. **Update (2026-10-22, after the rebuild):** refresh applied, counts unchanged: the ECR scan on push (status `COMPLETE` for all five rebuilt images) reports HIGH 12, MEDIUM 20, LOW 5, UNDEFINED 1 each, identical to the counts on the `109a4e0` images. The finding names were not compared. **Correction (2026-10-22):** the HIGH finding names were compared on 2026-10-22 and are identical on the 109a4e0 and rebuilt images; see [SG-07 item 2 triage, 2026-10-22](#sg-07-item-2-triage-2026-10-22). HIGH findings still need triage and a documented disposition; this item stays **OPEN**. **Disposition (2026-10-22): Risk accepted by the owner until 2026-11-20 (does not close SG-07).** Triage, plan and open checks: [SG-07 item 2 triage, 2026-10-22](#sg-07-item-2-triage-2026-10-22). **Update (2026-11-07):** a newer base exists (owner's read; see [Refresh the base image digest](#refresh-the-base-image-digest)) and is pinned on branch `build/base-refresh-2026-11-07`; it is not yet built, scanned or verified. This item stays **OPEN** until the images are rebuilt and the ECR scan findings are compared **by CVE name** against the six HIGH CVEs in the 2026-10-22 triage, not only by count. **Update (2026-11-07, after the rebuild):** the scan on push read `COMPLETE` for `api` and `parser` with MEDIUM 2 and no HIGH key; `general` and `executor` were not read (CLI error); the two MEDIUM findings were not named or triaged. No by-name comparison was made, so this item stays **OPEN** ([Rebuild and owner-app verification, 2026-11-07 to 2026-11-09](#rebuild-and-owner-app-verification-2026-11-07-to-2026-11-09-owner-run)). **Update (2026-11-09, owner-run; not re-checked here):** the owner read the ECR scan of the 2026-11-07 images in the console and the CLI for `api`, `parser`, `general` and `executor`: MEDIUM 2 each, no HIGH or CRITICAL. None of the six HIGH CVEs of the [2026-10-22 triage](#sg-07-item-2-triage-2026-10-22) is among the findings. The two remaining findings are CVE-2026-76781 (`libxml2` 2.10.4-1.amzn2023.0.21, denial of service through an XML catalog; Amazon Linux fix ALAS2023-2026-3341, released 2026-10-30) and CVE-2026-114406 (`ca-certificates` 2025.2.76-1.0.amzn2023.0.4, removal of root CAs that signed weak eMudhra intermediates; Amazon Linux fix ALAS2023-2026-3337, released 2026-10-29). A newer base is pinned on branch `build/base-refresh-2026-11-09` ([Refresh the base image digest](#refresh-the-base-image-digest)); it may carry both fixes, but that is not verified: the new base is not built, scanned or verified. This item stays **OPEN** until the images are rebuilt on it and the new scan findings are compared **by CVE name**. The owner's risk acceptance for this item still runs until 2026-11-20. **Update (2026-11-09, owner-run; not re-checked here), the 2026-11-07 images:** the ECR scan read `COMPLETE` for `api`, `parser`, `general` and `executor`, with MEDIUM 2 each and no HIGH or CRITICAL. None of the six HIGH CVEs of the 2026-10-22 triage (CVE-2026-84782, CVE-2026-75804, CVE-2026-80230, CVE-2026-84233, CVE-2026-78367, CVE-2026-89161) is present. The two findings are CVE-2026-76781 (`libxml2` 2.10.4-1.amzn2023.0.21, denial of service from a crafted XML catalog; Amazon Linux 2023 fix ALAS2023-2026-3341, released 2026-10-30) and CVE-2026-114406 (`ca-certificates` 2025.2.76-1.0.amzn2023.0.4, removal of root CAs that signed weak eMudhra intermediates; fix ALAS2023-2026-3337, released 2026-10-29; the advisory says its primary fix is CVE-2026-113470, and whether the installed version has that fix was not checked). **Rebuild on the 2026-11-09 base (owner-run; not re-checked here):** the owner read a newer public base digest (recorded in [Refresh the base image digest](#refresh-the-base-image-digest)), pinned it (PR #248) and rebuilt all five images from `main` at `c7fff6b469d1c06930d0a8f16fff805e0535fd0b`. certifi 2026.10.19 and pypdf 6.21.4 were verified inside them, the preflight and archived-upload code inside `api`, and Mako 1.4.3 inside `migrate`. All five were pushed, each a single OCI image manifest equal to the local manifest digest. The scan read `COMPLETE` for all five, and each lists exactly the same two MEDIUM findings by name, so the new base does not carry the Amazon Linux fixes. **Not deployed:** `production.tfvars` still holds the 2026-11-07 digests, and no apply was run. **Owner decision (2026-11-09), replacing the 2026-11-20 deadline:** the HIGH part is cleared, and the two MEDIUM findings are **risk-accepted until 2026-12-04**. Rule: every Monday (2026-11-16, 2026-11-23, 2026-11-30) the owner reads the base digest; if it changed, the owner builds and scans; if a scan lists neither CVE, the owner rebuilds and deploys within the same week. If no clean base exists by 2026-12-04, the owner decides again on the actual state. A fallback to consider then (**not decided, not verified**): updating the two packages in the Dockerfile, which would reverse the 2026-10-22 decision and depends on the base having a package manager and the repository offering the fixed versions. Exposure, as reasoning only (**not verified**): the `libxml2` CVE needs an XML catalog, which this app does not parse; the `ca-certificates` CVE needs a man-in-the-middle with a certificate from a weakly keyed intermediate. This does **not** close SG-07: an accepted risk is still an unresolved finding and blocks release until closed. This item stays **OPEN**. **Update (2026-11-13, owner's weekly check; not re-checked here):** the owner's base-digest read on 2026-11-13, earlier than the Monday schedule, found a newer public base (recorded in [Refresh the base image digest](#refresh-the-base-image-digest)); it is pinned on branch `build/base-refresh-2026-11-13` and is **NOT yet built, scanned or verified**. Nothing here shows that it fixes either finding. This item stays **OPEN** until the images are rebuilt on it and the new scan findings are compared **by CVE name** with CVE-2026-76781 (`libxml2`) and CVE-2026-114406 (`ca-certificates`); deployment follows only if both are gone. The risk acceptance still runs until 2026-12-04. **Update (2026-11-13, scan of the `add56ac7…` base; owner-run, not re-checked here):** after the pin was merged (PR #263), the owner built all five images from `main` at `150f00f5b8f14f65197b3999a241f38d7cd5e297` and verified inside them certifi 2026.10.19, pypdf 6.21.4, Mako 1.4.3 in `migrate`, and the preflight and archived-upload code in `api`. Each image was pushed once as a single OCI image manifest whose ECR digest equals the local digest. The scan read `COMPLETE` for all five, and each lists the same findings by name. **Gone:** CVE-2026-76781 (`libxml2`) and CVE-2026-114406 (`ca-certificates`). **New:** HIGH CVE-2026-95520 and CVE-2026-95521 (each on `rpm` and `rpm-libs`); MEDIUM CVE-2026-119371, CVE-2026-119372, CVE-2026-119373, CVE-2026-119375, CVE-2026-119376 and CVE-2026-119378 (`sqlite-libs`); LOW CVE-2026-119377 (`sqlite-libs`). So the two old MEDIUM findings are absent on the newer base, but new HIGH and MEDIUM findings replace them. The owner did not read the new CVEs; whether the Lambda runtime uses `rpm`, and whether fixed packages exist, is **NOT verified**. **Not deployed:** `production.tfvars` still holds the 2026-11-07 digests, and the pin is reverted to the 2026-11-09 base ([Refresh the base image digest](#refresh-the-base-image-digest)). The push rotated the oldest image out of each repository (ECR keeps five); the owner states that the deployed 2026-11-07 images remain, and a check of that is pending. This item stays **OPEN**; the risk acceptance until 2026-12-04 is unchanged, and a clean base is still needed. The package-update fallback remains **NOT decided and NOT verified**. **Update (2026-11-16, owner's weekly check; not re-checked here):** the Monday base-digest read found a third digest, different from both the pinned 2026-11-09 base and the rejected `add56ac7…` base (recorded in [Refresh the base image digest](#refresh-the-base-image-digest)). It is pinned on branch `build/base-refresh-2026-11-16` and is **NOT yet built, scanned or verified**; nothing here shows that it fixes any finding. This item stays **OPEN** until the images are rebuilt on it and the new scan findings are compared **by CVE name** with CVE-2026-76781 (`libxml2`), CVE-2026-114406 (`ca-certificates`) and anything new. Deployment follows only if both are gone and nothing HIGH or new appears. The risk acceptance still runs until 2026-12-04. **Update (2026-11-16 to 2026-11-18, scan of the `ed82e3ff…` base; owner-run, not re-checked here):** after the pin was merged (PR #268), the owner built all five images from `main` at `7b42671ba57c16ce3914c45192bcc86df926d36d` (which also includes `next` 16.4.5) and verified inside them certifi 2026.10.19 and pypdf 6.21.4 in all five, Mako 1.4.3 in `migrate`, and the preflight and archived-upload code in `api`. Each image was pushed once as a single OCI image manifest whose ECR digest equals the local digest. The scan read `COMPLETE` for all five, and each lists the same findings by name. **Gone:** CVE-2026-76781 (`libxml2`) and CVE-2026-114406 (`ca-certificates`). **Present:** HIGH CVE-2026-95520 and CVE-2026-95521 (each on `rpm` and `rpm-libs`); MEDIUM CVE-2026-119371, CVE-2026-119372, CVE-2026-119373, CVE-2026-119375, CVE-2026-119376 and CVE-2026-119378 (`sqlite-libs`); LOW CVE-2026-119377 (`sqlite-libs`). This is the same list as the rejected `add56ac7…` base (2026-11-13). So the two old MEDIUM findings are absent, but HIGH and MEDIUM findings replace them. The owner did not read the new CVEs; whether the Lambda runtime uses `rpm`, and whether fixed packages exist, is **NOT verified**. **Not deployed:** `production.tfvars` still holds the 2026-11-07 digests, and the pin is reverted to the 2026-11-09 base ([Refresh the base image digest](#refresh-the-base-image-digest), 2026-11-18 note, which also records the ECR push rule). This item stays **OPEN**; the risk acceptance until 2026-12-04 is unchanged, and a clean base is still needed. The package-update fallback remains **NOT decided and NOT verified**. **Update (2026-11-25, owner's check; not re-checked here):** the 2026-11-23 weekly check was missed. The 2026-11-25 base-digest read found a fourth digest, different from the pinned 2026-11-09 base and from the rejected `add56ac7…` and `ed82e3ff…` bases (recorded in [Refresh the base image digest](#refresh-the-base-image-digest)). It is pinned on branch `build/base-refresh-2026-11-25` and is **NOT yet built, scanned or verified**; nothing here shows that it fixes any finding. This item stays **OPEN** until the images are rebuilt on it and the new scan findings are compared **by CVE name** with CVE-2026-76781 (`libxml2`), CVE-2026-114406 (`ca-certificates`), the rejected bases' HIGH CVE-2026-95520 and CVE-2026-95521 (`rpm`, `rpm-libs`) and `sqlite-libs` findings (CVE-2026-119371, CVE-2026-119372, CVE-2026-119373, CVE-2026-119375, CVE-2026-119376, CVE-2026-119377, CVE-2026-119378), and anything new. Deployment follows only if both old MEDIUM findings are gone and nothing HIGH or new appears. ECR rule: **one push only**, because it would prune the 2026-10-22 image and a second would prune the deployed 2026-11-07 image. If the new images are deployed, the HARD-002 evidence must be rerun before the 2026-12-06 freeze. The risk acceptance still runs until 2026-12-04. **Update (2026-11-25 to 2026-11-27, scan of the `50ce5712…` base; owner-run, not re-checked here):** after the pin was merged (PR #285), the owner built all five images from `main` at `0f9e22580fe4874ef578dfc8e9ed44feecd5faab` and verified inside them certifi 2026.10.19 and pypdf 6.21.4 in all five, Mako 1.4.3 in `migrate`, and the preflight and archived-upload code in `api`. Each image was pushed once as a single OCI image manifest whose ECR digest equals the local digest. The scan read `COMPLETE` for all five, and each lists the same findings by name. **Gone:** CVE-2026-76781 (`libxml2`) and CVE-2026-114406 (`ca-certificates`). **Present:** HIGH CVE-2026-95520 and CVE-2026-95521 (each on `rpm` and `rpm-libs`); MEDIUM CVE-2026-119371, CVE-2026-119372, CVE-2026-119373, CVE-2026-119375, CVE-2026-119376 and CVE-2026-119378 (`sqlite-libs`); LOW CVE-2026-119377 (`sqlite-libs`). This is the same list as the rejected `add56ac7…` (2026-11-13) and `ed82e3ff…` (2026-11-16) bases: three bases in a row with these findings. Whether the Lambda runtime uses `rpm`, and whether fixed packages exist, is **NOT verified**. **Not deployed:** `production.tfvars` still holds the 2026-11-07 digests, and the pin is reverted to the 2026-11-09 base ([Refresh the base image digest](#refresh-the-base-image-digest), 2026-11-27 note). **ECR check (owner, 2026-11-27, `api` repository only):** six images, from 2026-10-22, 2026-11-07 (deployed), 2026-11-09, 2026-11-13, 2026-11-16 and 2026-11-27; the lifecycle rule had not yet pruned. The one-push allowance is used up: **no further push**, because the next one would remove the deployed 2026-11-07 image, the rollback target. **OWNER DECISION (2026-11-27), extending the 2026-11-09 acceptance:** the risk acceptance of the two MEDIUM findings CVE-2026-76781 and CVE-2026-114406 on the running 2026-11-07 images is **extended from 2026-12-04 to 2026-12-18**. Weekly base-digest checks continue on 2026-11-30, 2026-12-07 and 2026-12-14; only a fifth digest (not `00632c00…`, `add56ac7…`, `ed82e3ff…` or `50ce5712…`) is worth building. Any deploy of new images needs a HARD-002 evidence rerun. The package-update fallback remains **NOT decided and NOT verified**. The 2026-12-06 freeze is unchanged. This does **not** close SG-07: SG-07 stays **UNMET**, and an accepted risk still blocks release until closed. This item stays **OPEN**. **OWNER DECISION (2026-11-29), extending the 2026-11-27 acceptance:** the risk acceptance of the two MEDIUM findings CVE-2026-76781 (`libxml2`) and CVE-2026-114406 (`ca-certificates`) on the running 2026-11-07 images is moved **from 2026-12-18 to 2027-01-15**, which is past the 2026-12-20 release. Weekly base-digest checks continue. Any deploy of new images still needs a HARD-002 evidence rerun. The package-update fallback stays **NOT decided and NOT verified**. Under the register rule of 2026-11-29 (above the table), these two Medium findings are dispositioned and **no longer block release**. On that point, the "blocks release" and "SG-07 stays UNMET" statements earlier in this cell are superseded and kept as history. The findings are not fixed, so this item stays **OPEN**. | The same rebuild, then a re-scan and a documented disposition of any remaining Medium findings. *(2026-10-22: the full close condition is in [SG-07 item 2 triage, 2026-10-22](#sg-07-item-2-triage-2026-10-22).)* |
| 3 | pip-audit (2026-10-21) on the locked runtime dependencies: `pypdf` 6.19.0 has GHSA-qfv9-64jg-mh7p and GHSA-9mx8-4j7g-633p (fixed in 6.20.1) and GHSA-7mh2-4gg2-979f and GHSA-39mj-jf6j-2qj3 (fixed in 6.20.0); upstream changelog: per-stream work limits (6.20.0) and cyclic-tree handling (6.20.1) | `uv.lock` bumped to pypdf 6.20.1 on branch `chore/pypdf-advisory-bump` (not merged). **Correction (2026-10-22):** merged to `main` in PR #212 and superseded by pypdf 6.21.1 (item 4); `uv.lock` on `main` pins pypdf 6.21.1. The deployed images (`109a4e0`) still contain pypdf 6.19.0. ADR-018 excludes PDF from the production scope; whether a PDF can reach the deployed parser was not verified for this entry | **Open (2026-10-21):** owner disposition pending; no risk acceptance recorded. **Update (2026-10-22):** the five-image rebuild is prepared on branch `build/base-refresh-rebuild-prep` with the new base pin; the images are not yet built, scanned or verified, so this item stays **open**. **Closed 2026-10-22 for the four deployed functions** (`api`, `parser`, `general`, `executor`): certifi 2026.10.19 and pypdf 6.21.1 were verified inside the built images before the push, and the deployed digests were verified after the apply ([Combined five-image rebuild, 2026-10-22](#combined-five-image-rebuild-2026-10-22)). The `migrate` image was rebuilt and pushed with the same versions; the migration runner is not deployed. *(Pointer, 2026-11-07: the deployed images now contain pypdf 6.21.4; see item 7.)* *(Pointer, 2026-11-09: item 7 is closed for the four deployed functions.)* | The bump merged to `main`, then the same five-image rebuild verifying the pypdf version inside each built image |
| 4 | pip-audit (2026-10-21, later the same day) on the locked runtime dependencies: `pypdf` 6.20.1 has GHSA-5hx5-vpf9-5wcv, "Unvalidated JPEG image data loading", severity low, published 2026-10-21, fixed in 6.21.1; upstream changelog: /DCTDecode data is opened only with the Pillow JPEG plugin (6.21.1), plus stream-parsing and field work limits (6.21.0). Pillow is not a dependency of this project | Item 3's bump to 6.20.1 is on `main` (PR #212). `uv.lock` bumped to pypdf 6.21.1 on branch `chore/pypdf-6-21-1` (not merged). **Correction (2026-10-22):** merged to `main` in PR #214; `uv.lock` on `main` pins pypdf 6.21.1. The deployed images (`109a4e0`) still contain pypdf 6.19.0, so items 3 and 4 both apply to them | **Open (2026-10-21):** owner disposition pending; no risk acceptance recorded. **Update (2026-10-22):** the five-image rebuild is prepared on branch `build/base-refresh-rebuild-prep` with the new base pin; the images are not yet built, scanned or verified, so this item stays **open**. **Closed 2026-10-22 for the four deployed functions** (`api`, `parser`, `general`, `executor`): certifi 2026.10.19 and pypdf 6.21.1 were verified inside the built images before the push, and the deployed digests were verified after the apply ([Combined five-image rebuild, 2026-10-22](#combined-five-image-rebuild-2026-10-22)). The `migrate` image was rebuilt and pushed with the same versions; the migration runner is not deployed. *(Pointer, 2026-11-07: the deployed images now contain pypdf 6.21.4; see item 7.)* *(Pointer, 2026-11-09: item 7 is closed for the four deployed functions.)* | The bump merged to `main`, then the same five-image rebuild verifying pypdf 6.21.1 or later inside each built image |
| 5 | `npm audit --omit=dev` (2026-10-22) on the `main` lockfile printed: package `next`, range `16.0.0 - 16.4.0`, severity critical, with two advisories: GHSA-2464-fhr4-w9xw (critical, "Unauthenticated Remote Code Execution in Image Optimization API when SVG files are used") and GHSA-p3m5-59mp-jv5r (high, "Denial of Service in App Router using Server Actions"), each with range `>=16.0.0 <=16.4.0`. The audit printed only these two; the public release notes were not read here, so whether they list more (for example, one involving Cache Components) is to be checked against the Next.js advisory. No public reports of exploitation as of 2026-10-15, according to a news report | `package-lock.json` on `main` locked `next` 16.3.8 before the bump. The owner web app (`apps/web`) is not deployed (INFRA-010 has no host), and the guest demo is the standalone static viewer, not Next.js. The advisories require specific features: Cache Components with `use cache`, SVG processing through the image optimizer or `next/og`, or a Server Action. Evidence: a grep of `apps/web` (source files and `next.config.ts`, 2026-10-22) finds no `use cache`, no `use server`, no `cacheComponents`, no `dangerouslyAllowSVG`, no `next/og`, no `ImageResponse` and no `<Image`; the only `next/image` match is the generated type reference in `apps/web/next-env.d.ts:2` (`/// <reference types="next/image-types/global" />`), not an import. `next.config.ts` sets only an `/api/:path*` rewrite and no `images` option | **Closed 2026-10-22:** the bump merged to `main` on 2026-10-22, and `security-scans` on `main` passed (owner-reported from the Actions run, 2026-10-22), which meets the close condition. The first fixed release is 16.4.1; the lockfile moves to 16.4.2 (owner choice, the latest 16.x patch), which adds no security fixes according to a third-party report (reported by a third party; verify against the Next.js advisory). Only `next` and its `@next/*` packages change in the lockfile; the web build passes and `npm audit --omit=dev --audit-level=high` reports 0 vulnerabilities. No deployed artifact contains `next` | The bump merged to `main` and `security-scans` passing there |
| 6 | pip-audit (CI `security-scans`, 2026-10-24, and reproduced locally the same day) on the locked runtime dependencies: `pypdf` 6.21.1 has GHSA-6c7f-9265-g8fw (long runtimes from a crafted PDF that references the same non-existent indirect object many times), GHSA-jr96-gvgh-j3r4 (long runtimes from repeated malformed cross-reference streams; a follow-up to GHSA-55h5-xmcq-c37v) and GHSA-gmh7-3g9r-mjh5 (long runtimes from large or wrong upper limits in the xref table), all fixed in 6.21.2 (advisory descriptions as printed by `pip-audit --desc`; the upstream changelog was not read). All three are denial of service through processing time, not code execution | `apps/api/pyproject.toml` and `uv.lock` bumped to pypdf 6.21.2 on branch `chore/pypdf-6-21-2` (not merged); only `pypdf` changes in the lock. The four deployed functions run the 2026-10-22 images, which contain pypdf 6.21.1. ADR-018 excludes PDF from the production scope and the parser has a 15 s timeout; whether a PDF can reach the deployed parser was not verified for this entry | **Open (2026-10-24):** owner disposition pending; no risk acceptance recorded. **Update (2026-10-24):** the bump to pypdf 6.21.2 is merged to `main` (PR #228). The item stays **open**: the close condition (a passing scan and the next image rebuild) is not met yet. *(Pointer, 2026-11-07: the deployed images now contain pypdf 6.21.4; see item 7.)* *(Pointer, 2026-11-09: item 7 is closed for the four deployed functions.)* **Closed 2026-11-29 for the four deployed functions** (`api`, `parser`, `general`, `executor`), on item 7's recorded text. The bump to 6.21.2 is merged to `main` (PR #228, above). Item 7 records that pypdf 6.21.4 was verified inside all five images built on 2026-11-07 and again inside all five built on 2026-11-09. It also records that the four functions read back Active and Successful on the 2026-11-07 digests, and that `security-scans` passed on `main` (owner-reported 2026-11-09; the run was not read here). 6.21.4 is later than 6.21.2, so the close condition below is met. Nothing was re-checked for this note | The bump merged to `main` and `security-scans` passing there; then the next image rebuild verifying pypdf 6.21.2 or later inside each built image |
| 7 | pip-audit (CI `security-scans`, 2026-11-05, and reproduced locally the same day) on the locked runtime dependencies: `pypdf` 6.21.2 has seven advisories. Fixed in 6.21.3: GHSA-62m5-6wh8-28x7 (large runtimes or memory from an encrypted PDF that declares a wrong `/Count`, when reading the page count), GHSA-42gh-23hr-vphw (large runtimes when retrieving page labels), GHSA-x3rh-gjgm-fmqc (large memory when opening a file with cross-reference streams) and GHSA-4vqv-7265-gm2w (large memory when loading an invalid dictionary). Fixed in 6.21.4: GHSA-5849-834g-hvw5 (infinite loop when opening an incomplete file without a `trailer`), GHSA-mfr5-77xh-9j7h (infinite loop when cloning a `DictionaryObject`) and GHSA-cggf-277g-3q54 (large memory when parsing a page tree with many shared resources). Advisory descriptions as printed by `pip-audit --desc`; the upstream changelog was not read. All seven are denial of service through a crafted PDF, not code execution | `apps/api/pyproject.toml` and `uv.lock` bumped to pypdf 6.21.4 on branch `chore/pypdf-6-21-4` (not merged); only `pypdf` changes in the lock. Item 6 records the four deployed functions on images containing pypdf 6.21.1; that was not re-checked for this entry. ADR-018 excludes PDF from the production scope and the parser has a 15 s timeout; whether a PDF can reach the deployed parser was not verified for this entry | **Open (2026-11-05):** owner disposition pending; no risk acceptance recorded. **Update (2026-11-07):** pypdf 6.21.4 verified inside all five built images, and the four deployed functions read back on the pushed digests ([Rebuild and owner-app verification, 2026-11-07 to 2026-11-09](#rebuild-and-owner-app-verification-2026-11-07-to-2026-11-09-owner-run)). The bump is merged to `main` (PR #238). Still **open**: the close condition also needs `security-scans` passing on `main` after that merge, and that pass is not recorded here. **Closed 2026-11-09 for the four deployed functions** (`api`, `parser`, `general`, `executor`): pypdf 6.21.4 was verified inside all five images built on 2026-11-07 and again inside all five built on 2026-11-09; the four functions read back Active and Successful on the 2026-11-07 digests; and `security-scans` passed on `main` (owner-reported 2026-11-09; the run was not read here) | The bump merged to `main` and `security-scans` passing there; then the next image rebuild verifying pypdf 6.21.4 or later inside each built image |
| 8 | GitHub Dependabot alert #124 (source: the alert; summary read 2026-11-09): `mako` <= 1.4.1, path traversal through a Windows drive-letter URI in `TemplateLookup`, severity Moderate, patched in 1.4.2. Windows only. pip-audit 2.9.0, run as CI's `security-scans` job runs it, reported no known vulnerabilities before and after the bump (2026-11-09, local). That job audits the runtime set (`--no-dev`), which does not include Mako; a local audit of the export with `--group migrate` also reported none for Mako 1.4.1 | `mako` comes in only through `alembic` in the `migrate` dependency group (and the `dev` group), so of the images only `migrate` carries it. The migration runner is off (`migration_enabled = false`), and the Lambdas run Linux. `uv.lock` is bumped to Mako 1.4.3 (owner choice: the latest release, which `uv lock --upgrade-package mako` resolved) on branch `chore/mako-1-4-2`; only `mako` changes in the lock. The bump is **not** in a deployed image until the next rebuild | **Open (2026-11-09):** owner disposition pending; no risk acceptance recorded. **Update (2026-11-09, owner-run; not re-checked here):** the lock bump to 1.4.3 is merged (PR #247), and Mako 1.4.3 was verified inside the `migrate` image built and pushed on 2026-11-09. That image is **not** deployed (`migration_enabled = false`). Still **OPEN**. Remaining close conditions: `security-scans` passing on `main` after the merge, and the GitHub alert shown closed; the owner has confirmed **neither** yet. **CLOSED 2026-11-12** (owner-reported; not re-checked here): the lock bump is merged (PR #247); `security-scans` passed on `main` at the Mako merge commit `ca54170` and at `c7fff6b` (read by the owner from the public GitHub check-runs API, 2026-11-12); GitHub alert #124 is shown Closed; and Mako 1.4.3 was verified inside the `migrate` image built and pushed on 2026-11-09. That image is **not** deployed (`migration_enabled = false`), and no deployed function ever contained Mako | The bump merged to `main` and `security-scans` passing there; then the next `migrate` image rebuild verifying Mako 1.4.2 or later inside it *(2026-11-09: the rebuild part is met; the scan pass and the alert's closure are not confirmed)* |
| 9 | GitHub Dependabot alert #126 (source: the alert, as reported by the owner on 2026-11-09): `minimatch` (npm, `package-lock.json`), severity Moderate, a development dependency, transitive through `typescript-eslint`; affected `>= 7.0.0, < 11.0.1`, patched in 11.0.1 | The tree resolves `minimatch` 10.2.5 for `typescript-estree` and 3.1.5 elsewhere; Dependabot cannot update it because a dependency still resolves 10.2.6. A dev-only lint dependency, not in the production build or the owner-app export; `npm audit --omit=dev` reports 0 vulnerabilities | **Dismissed, revisit (owner decision 2026-11-09):** dismissed in GitHub as "risk is tolerable", with the comment: dev-only lint dependency, not in the production build or the owner-app export (`npm audit --omit=dev` reports 0); revisit when `typescript-eslint` allows 11.0.1. A dismissal is not a fix. **Confirmed 2026-11-12** (owner-reported): the dismissal was made in GitHub on 2026-11-12, with the reason above | Revisit when `typescript-eslint` allows `minimatch` 11.0.1: bump it and confirm the alert closes |
| 10 | `npm audit --omit=dev` (2026-11-16) on the `main` lockfile: package `next`, GHSA-mfr8-8qww-v76h (CVE-2026-119790), severity moderate, "Information disclosure across root params when a 'use cache' function is called through unstable_cache()"; affected `>= 16.3.0, <= 16.4.4`, patched in 16.4.5; published in the GitHub Advisory Database on 2026-11-16 (advisory page read 2026-11-16). First seen when `next build` stopped a local `ci` run with the Next.js upgrade reminder for coding agents (`experimental.agentUpgrade`, default `security`) | `package-lock.json` on `main` locked `next` 16.4.2, which is in the affected range. The advisory needs a `'use cache'` function that reads a root param and is called both directly and through `unstable_cache()`, on a running Next.js server during a cold start. A search of `apps/web` source on 2026-11-16 found no `'use cache'`, `unstable_cache`, root params or `cacheComponents`, and the owner app is a static export with no Next.js server. So the reading is that the export does not exercise it; the advisory itself does not mention static exports, and this is reasoning, **not verified** | **Fixed in the lockfile (2026-11-16), not yet deployed:** `next` set to `^16.4.5` and locked at 16.4.5 on branch `build/next-16.4.5`; only `next`, `@next/env` and the eight `@next/swc-*` packages changed. `npm audit --omit=dev` then reports 0 vulnerabilities. `eslint-config-next` stays at 16.2.11 (lint only, not named by the advisory). The deployed owner app was still built with 16.4.2. **Dispositioned 2026-11-29 (OWNER DECISION), not closed:** this is a Medium finding under the register rule of 2026-11-29. The disposition rests on two things: the lockfile fix (`next` 16.4.5), and the reasoning that the static export does not exercise the advisory, which is **not verified**. Whether the owner app was redeployed from `main` after the bump is **NOT VERIFIED**. **CLOSED 2026-11-30 (owner-read evidence; not re-checked here):** the owner opened the log of the manual "Deploy owner app" run #4 (2026-11-16, about 22:12 local, succeeded in about 1m 9s) and read "Next.js 16.4.5 (Turbopack)" in the "Build the static export" step. The bump merged at 2026-11-16 22:05:45 -0500 (`7b42671`), so the deployed export was built with the patched `next`. The run number and SHA are not shown in the log view the owner read, so the identification of the run rests on the date, the duration and the fact that no earlier run could contain 16.4.5. The reasoning that the static export does not exercise the advisory stays **NOT verified**. The finding was Medium and is now fixed in the deployed build. On the redeploy, the "deployed owner app was still built with 16.4.2" and "NOT VERIFIED" statements earlier in this cell are superseded and kept as history | Merge the bump, deploy the owner app from `main`, and confirm `npm audit --omit=dev` reports 0 in CI |
| 11 | `npm audit` without `--omit=dev` (2026-11-16): `zod` < 4.6.6, GHSA-mrhx-c7xc-m3w5, severity high, "Zod can exhaust memory while validating oversized constrained collections"; the advisory page was not read here | The tree resolves `zod` 4.4.3 only under `eslint-plugin-react-hooks` (through `eslint-config-next`), a development lint dependency; not in the production build or the owner-app export. `npm audit --omit=dev`, which CI runs at `--audit-level=high`, does not list it | **Proposed, NOT decided (2026-11-16):** bump `zod` in the lockfile in a separate change (`npm audit` says a fix is available), or accept it as dev-only like item 9. The owner has not decided; nothing was changed for it here. **OWNER DECISION (2026-11-29): risk accepted as dev-only; no bump.** The reasons: `zod` is not in the production build or the owner-app export; `npm audit --omit=dev` reports 0; and a lockfile bump changes `package-lock.json`, which the 2026-11-25 HARD-002 rerun rule names as a rerun trigger (a rerun takes about 2 to 3 h). Revisit when `eslint-plugin-react-hooks` allows a fixed `zod`. This is a **High** finding that is **accepted, not resolved**, under the SG-07 gate's "zero unresolved High" text; the owner accepts it on the dev-only scope. The "Proposed, NOT decided" line above is kept as history | The owner's decision; then either the lockfile bump with `npm audit` no longer listing `zod`, or a recorded acceptance *(2026-11-29: acceptance recorded, dev-only; revisit when `eslint-plugin-react-hooks` allows a fixed `zod`)* |

### Next actions

- Rebuild all five images from `main` (certifi and SG-07 together), verify
  the certifi and pypdf versions in each image, push, and update the digests.
  **Done 2026-10-22:** see
  [Combined five-image rebuild, 2026-10-22](#combined-five-image-rebuild-2026-10-22).
- A sanitized parser outcome log line: outcome, fixed reason code, section
  counts and exception type; no content, filenames or IDs. **Done:** merged
  in PR #206 and seen in CloudWatch after the 2026-10-22 rebuild.
- SG-07 item 2: triage the 12 HIGH findings and record a disposition.
  **Done 2026-10-22:** risk accepted by the owner until 2026-11-20 (does not
  close SG-07); see [SG-07 item 2 triage, 2026-10-22](#sg-07-item-2-triage-2026-10-22). Weekly base-digest
  checks on 2026-10-29, 2026-11-05, 2026-11-12 and 2026-11-19; proposed
  checkpoint 2026-11-13; decision 2026-11-20. **Update (2026-11-09, owner
  decision, replacing the 2026-11-20 decision):** the HIGH part is cleared,
  and the two remaining MEDIUM findings are risk-accepted until 2026-12-04,
  with base-digest checks every Monday (2026-11-16, 2026-11-23, 2026-11-30);
  see item 2 of the register. This does not close SG-07. **Update
  (2026-11-27, owner decision):** the acceptance is extended from 2026-12-04
  to 2026-12-18, with base-digest checks on 2026-11-30, 2026-12-07 and
  2026-12-14; see item 2 of the register (2026-11-25 to 2026-11-27 update).
  This does not close SG-07. **Update (2026-11-29, owner decision):** the
  acceptance now runs to 2027-01-15. Under the register rule of 2026-11-29,
  the two Medium findings are dispositioned and no longer block release; see
  item 2 of the register and the register rule above the table.
- The next weekly base-digest check
  ([Refresh the base image digest](#refresh-the-base-image-digest)).
- Measure parser and general memory under load.
- The general worker's first message.
- The CloudFront case: `demo_cdn_enabled = false` stays until it is
  resolved. **Resolved 2026-10-21:** declined; see
  [CloudFront verification declined; guest demo host, 2026-10-21](#cloudfront-verification-declined-guest-demo-host-2026-10-21).

## Owner-app CORS and Cognito OAuth (INFRA-010 stage 2, 2026-10-23)

Terraform code only, on a branch: **not planned, not applied.** No AWS or
Cloudflare call was made. Decisions in
[ADR-022](adr/ADR-022-owner-app-frontend-host.md).

**What changed** (`infra/modules/compute_api`, the production root and the
example tfvars):

- **HTTP API CORS** (`cors_configuration` on `aws_apigatewayv2_api.http`):
  `allow_origins = var.web_origins`; `allow_methods` `DELETE`, `GET`, `POST`
  (the methods the FastAPI routes serve; `/demo` also accepts `HEAD`, `PUT`
  and `PATCH`, but only to deny them, so they are not offered to the web
  origin); `allow_headers` `authorization`, `content-type`,
  `x-upload-filename`; `expose_headers` `x-correlation-id`;
  `allow_credentials = false` (bearer header, no cookies); `max_age` 600 s.
  There is no local-development origin in the production module.
- **Cognito prefix domain** (`aws_cognito_user_pool_domain.owner`) from
  `cognito_domain_prefix`, with `managed_login_version = 2` (managed login).
  No certificate, so no custom domain and no CloudFront distribution.
- **Managed login style** (`aws_cognito_managed_login_branding.web`) for the
  web client with `use_cognito_provided_values = true` (Cognito's default
  style, no custom assets).
- **App client** `web`: `allowed_oauth_flows_user_pool_client = true`,
  `allowed_oauth_flows = ["code"]`, `allowed_oauth_scopes = ["openid"]`,
  `callback_urls` and `logout_urls` from variables;
  `supported_identity_providers`, `ALLOW_USER_SRP_AUTH`,
  `ALLOW_REFRESH_TOKEN_AUTH`, token validities, revocation and
  user-existence settings unchanged. The client is public (no secret), so the
  web app must send PKCE (stage 4); Cognito does not let Terraform require it
  on the client.
- **Pool tier** pinned: `user_pool_tier = "ESSENTIALS"`, matching the owner's
  read-only check of the deployed pool (2026-10-23, tier ESSENTIALS, deletion
  protection ACTIVE), so a plan should show no tier change.
- **Outputs** (not secrets, not repeated in the documentation):
  `cognito_client_id` and `cognito_domain_base_url` in the root. No output
  prints a token or a secret.
- `apps/api/tests/test_infra_contracts.py` pins all of the above.

**New required variables** (no defaults; values only in the private
`production.tfvars`, never in the repository; the module validates them):

| Variable | Rule |
|---|---|
| `web_origins` | List, at least one; each `https://<host>[:port]` in lowercase, no path, no trailing slash, no wildcard. |
| `cognito_domain_prefix` | 1 to 63 lowercase letters, digits or hyphens; no leading or trailing hyphen (the `CreateUserPoolDomain` pattern). |
| `cognito_callback_urls` | List, at least one; each an exact `https://` URL, no wildcard, no fragment. |
| `cognito_logout_urls` | Same rule as the callback URLs. |

Every plan of the production root now needs all four. The example tfvars
carries fake `example.com` values.

**Managed-login finding.** Cognito serves either managed login (branding
version 2) or the classic hosted UI (version 1) on a domain, not both; the
Lite plan has only the classic hosted UI. `ManagedLoginVersion` 2 "does not
activate managed login pages for your app client": a client created through
the API or an SDK, as Terraform does, has no branding style, and managed login
is not available to it until a style exists (`CreateManagedLoginBranding`);
only the console creates one automatically. The module therefore sets version
2 and creates a default style. **Uncertain:** what the sign-in page shows
before the style exists (not stated in what was read), and that
`use_cognito_provided_values = true` alone is accepted by the API at apply
time (the provider schema allows it; not exercised).

**CORS finding.** With CORS configured on an HTTP API, API Gateway answers
preflight `OPTIONS` requests itself, adds the configured headers to
integration responses, and ignores CORS headers returned by the integration.
The FastAPI app sets no `Access-Control-*` header and has no `CORSMiddleware`
(source read 2026-10-23), so there is no overlap. This API has no authorizer
on `$default`, so the documented `OPTIONS /{proxy+}` workaround for an
authorized `$default` route is not needed. Not verified live. *(Note
2026-11-07: the claim that API Gateway answers preflight itself is contradicted
by live evidence; see
[HTTP API preflight](#http-api-preflight-route-experiment-failed-app-level-204-hypothesized-2026-11-07).)*

**Checks run:** `terraform init -backend=false` and `terraform validate` for
the production root, `terraform fmt -check` on the changed files, and the CI
Checkov scan: 381 passed, 0 failed, 63 skipped (unchanged counts; no new
skip).

**Not applied; owner steps later (stage 6):** add the four variables to the
private tfvars, run a targeted plan of `module.compute_api` and confirm it
adds the domain and the branding style, changes the API (CORS) and the client
(OAuth) in place, and shows no change to the pool tier; then apply. No apply
is recorded here.

**Documentation read, 2026-10-23:**

- *User pool managed login* (Amazon Cognito Developer Guide),
  <https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-managed-login.html>
- *Using the Amazon Cognito prefix domain for managed login*,
  <https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-assign-domain-prefix.html>
- *CreateUserPoolDomain* (Amazon Cognito API Reference),
  <https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_CreateUserPoolDomain.html>
- *Apply branding to managed login pages*,
  <https://docs.aws.amazon.com/cognito/latest/developerguide/managed-login-branding.html>
- *Configure CORS for HTTP APIs in API Gateway*,
  <https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-cors.html>
- The pinned AWS provider's schema (6.68.0, `terraform providers schema -json`
  after `init -backend=false`): `user_pool_tier`, `managed_login_version`,
  `aws_cognito_managed_login_branding` and `cors_configuration` are present.

## HTTP API preflight: route experiment failed, app-level 204 hypothesized, 2026-11-07

**The app-level 204 below is a HYPOTHESIS. It is NOT deployed and NOT verified
until an image rebuild and the retest below.**

**Live findings (owner-run).** On 2026-11-06, after the stage 2 apply, `OPTIONS`
on `/health` and on `/projects`, with `Origin: https://app.<owner-domain>`,
`Access-Control-Request-Method: GET` and
`Access-Control-Request-Headers: authorization`, returned a non-2xx: 405 with
`allow: GET` from FastAPI on `/health`, and 500 once on `/projects`. The cause of
that one 500 is not recorded. This contradicts the stage 2 claim that API Gateway
answers preflight itself.

**The route experiment FAILED live.** On 2026-11-06 and 2026-11-07, with an
`OPTIONS /{proxy+}` route with no authorizer applied, `OPTIONS /projects` still
returned 405 with `allow: POST` from FastAPI, and the Lambda log shows the request
reached the function. API Gateway adds the configured
`access-control-allow-origin`, `-methods`, `-headers` and `-max-age` headers to
that response for the allowed origin and none for another origin. The only
missing piece appears to be a 2xx status.

**Code change.**

- `aws_apigatewayv2_route.preflight` and its `CKV_AWS_309` skip are removed. The
  `$default` route and the CORS block are unchanged.
- The API now answers a preflight, exactly method `OPTIONS` with an
  `Access-Control-Request-Method` header, with 204 and no body, before routing
  and authentication. It keeps `X-Correlation-ID` and the `api.request` trace, and
  sets no `Access-Control-*` header, because API Gateway adds them and a duplicate
  would make browsers reject the response. Any other `OPTIONS` request still gets
  405, and every other method is unchanged.

**When it takes effect.** Only after the next image rebuild and apply. The API
function keeps returning 405 until then. Removing the route is a destroy of one
route on apply, so that plan shows one route destroyed.

**Retest after the rebuild and apply (owner-run, not run here).** From PowerShell,
with the owner's values:

```powershell
curl.exe -si -X OPTIONS "<api-base-url>/health" -H "Origin: https://app.<owner-domain>" -H "Access-Control-Request-Method: GET" -H "Access-Control-Request-Headers: authorization"
curl.exe -si -X OPTIONS "<api-base-url>/projects" -H "Origin: https://app.<owner-domain>" -H "Access-Control-Request-Method: GET" -H "Access-Control-Request-Headers: authorization"
aws logs tail "/aws/lambda/<api-function-name>" --since 10m
```

The fix holds only if both return 204 with the CORS headers appearing once each,
for the allowed origin, and the log shows the requests with no authorization
denial. A request without a token to `GET <api-base-url>/projects` must still
return 401.

## Owner-app deployment runbook (INFRA-010 stage 6b, owner-run)

Written in stage 6a, 2026-11-06. **No step here has been executed.** Nothing is
applied or deployed, and no Cloudflare account, token, environment or secret
for the owner app exists yet. Decisions are in
[ADR-022](adr/ADR-022-owner-app-frontend-host.md). The owner fills every
`<placeholder>` privately. The domain name, account ID, project name, client ID
and API address are not written in the repository, and the Cloudflare screen
names below are from documentation, not from a run.

Direct Upload and `_headers` serving by Cloudflare are unverified until step 9.

**Update (2026-11-09):** the owner has since run these steps; the results are in
[Rebuild and owner-app verification, 2026-11-07 to 2026-11-09](#rebuild-and-owner-app-verification-2026-11-07-to-2026-11-09-owner-run)
and in "Evidence recorded" at the end of this runbook. Direct Upload and
`_headers` serving by Cloudflare are now verified: the deployed response carried
the generated CSP with hashes and no `'unsafe-inline'`.

**Corrections found in the 2026-11 run** (the steps below are unchanged text):

- Attach the custom domain to the Pages project and add the DNS record (step 8) **before** the AWS apply: steps 5 to 7 bind the web origin and the callback and logout URLs to that address. Found in the 2026-11 run.
- The CNAME to a Pages project in another Cloudflare account was accepted as DNS-only (proxy off) and reached Active with SSL. Found in the 2026-11 run.
- Run `wrangler login` in a private browser window signed in to the owner-app account, so the session cannot land in the guest demo's account. Found in the 2026-11 run.
- A trailing dot is not needed on the CNAME target in Cloudflare. Found in the 2026-11 run.
- The Docker credential-helper fallback from the image push runbook was needed again. Found in the 2026-11 run.
- Delete the saved plan after the apply (`Remove-Item tfplan`); `tfplan` is now git-ignored. Found in the 2026-11 run.
- Update `image_uris` in `production.tfvars` **before** planning: a plan with the old digests showed no image change. This is confirmed again. Found in the 2026-11 run.
- On Windows the test suite needs Git's bash first on `PATH`: a deploy-workflow test shells out to `bash`, and the WSL launcher fails. Found in the 2026-11 run.

**What stage 6a did NOT verify:**

- The Wrangler action on Pages. The pinned action and Wrangler version were taken as given and have not run.
- CORS live, between the owner app's address and the API.
- The Hosted UI default style.
- The 5 requests per second throttle under polling.
- The prefix-domain charge.

**Values used below:**

| Placeholder | Meaning |
|---|---|
| `app.<owner-domain>` | The owner app's address: the subdomain `app` of the owner's domain |
| `<pages-project-name>` | The Pages project in the owner-app Cloudflare account |
| `<cognito-prefix>` | The Cognito domain prefix; choose an unused one |
| `<api-base-url>` | The `http_api_endpoint` output, with no trailing slash |

**Step 1. OWNER RUNS THIS: create the second Cloudflare account.**

Create a separate Cloudflare account for the owner app, not a member of or the
same account as the guest demo's. Record its account ID privately. Keep nothing
else in this account: step 3's token reaches every Pages project in it.

**Step 2. OWNER RUNS THIS: create the Pages project for Direct Upload.**

A Wrangler session may still be signed in to the guest demo's account, so
confirm the account first and stop if `whoami` lists the guest demo's account:

```powershell
npx wrangler@4.158.0 login
npx wrangler@4.158.0 whoami
$env:CLOUDFLARE_ACCOUNT_ID = "<owner-app-account-id>"
npx wrangler@4.158.0 pages project create "<pages-project-name>" --production-branch=main
Remove-Item Env:CLOUDFLARE_ACCOUNT_ID
```

Do not connect a Git repository to the project: CI deploys it.

**Step 3. OWNER RUNS THIS: create the API token.**

In the Cloudflare dashboard, create a custom API token with exactly one
permission, *Account*, *Cloudflare Pages*, *Edit*, and under account resources
include only the owner-app account. Copy it only into step 4.

Its limits: it cannot be narrowed to one Pages project, as far as the official
documentation read shows (ADR-022 open items), so it can create, edit and delete
every Pages project in that account, including replacing the owner app. The
separate account is what keeps it away from the guest demo. Set an expiry if you
will rotate it, and revoke it at once if it may have leaked.

**Step 4. OWNER RUNS THIS: create the GitHub environment.**

In the repository settings, create the environment `owner-app-deploy`:

- Required reviewer: the owner.
- Deployment branches: limited to `main`.
- Secrets: `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.
- Variables, set as environment variables and not secrets:

| Variable | Value | When |
|---|---|---|
| `CLOUDFLARE_PAGES_PROJECT` | `<pages-project-name>` | Now |
| `NEXT_PUBLIC_AUTH_REDIRECT_URI` | `https://app.<owner-domain>/` | Now |
| `NEXT_PUBLIC_AUTH_LOGOUT_URI` | `https://app.<owner-domain>/` | Now |
| `NEXT_PUBLIC_API_BASE_URL` | `<api-base-url>` | Now, from `terraform output -raw http_api_endpoint` |
| `NEXT_PUBLIC_COGNITO_DOMAIN` | Output of step 7 | After step 7 |
| `NEXT_PUBLIC_COGNITO_CLIENT_ID` | Output of step 7 | After step 7 |

The workflow's validation step fails, without printing a value, until all six
are valid.

**Step 5. OWNER RUNS THIS: fill the private tfvars.**

Add these to the private `production.tfvars`, all from the same address. The
callback and logout URLs are the https site root with a trailing slash; the
origin has no trailing slash:

```hcl
web_origins           = ["https://app.<owner-domain>"]
cognito_domain_prefix = "<cognito-prefix>"
cognito_callback_urls = ["https://app.<owner-domain>/"]
cognito_logout_urls   = ["https://app.<owner-domain>/"]
```

**Step 6. OWNER RUNS THIS: plan `module.compute_api`.**

From `infra/environments/production`, with the owner's local credentials:

```powershell
terraform init -backend-config=backend.hcl
terraform plan "-var-file=production.tfvars" '-target=module.compute_api' "-out=tfplan"
```

Read the **whole** plan. Expected, from
[the stage 2 section](#owner-app-cors-and-cognito-oauth-infra-010-stage-2-2026-10-23):

- Added: the Cognito domain and the managed-login branding style.
- Changed in place: the HTTP API (CORS) and the app client (OAuth).
- No change to the pool tier.
- Nothing destroyed or replaced.

If the plan destroys or replaces anything, changes the tier, or lists anything
else you cannot explain, do not apply.

Stop and paste the plan to the reviewer before apply.

**Step 7. OWNER RUNS THIS: apply and read the outputs.**

Only after the reviewer has read the plan:

```powershell
terraform apply tfplan
terraform output -raw cognito_client_id
terraform output -raw cognito_domain_base_url
```

Set `NEXT_PUBLIC_COGNITO_CLIENT_ID` and `NEXT_PUBLIC_COGNITO_DOMAIN` in the
environment from these. Neither is a secret, and neither goes in the repository.

**Step 8. OWNER RUNS THIS: attach the address.**

In the Pages project, attach the custom domain `app.<owner-domain>`. At the DNS
provider, add a CNAME for `app` pointing to `<pages-project-name>.pages.dev`.
Wait until the Pages project shows the domain as active.

**Step 9. OWNER RUNS THIS: deploy.**

```powershell
gh workflow run deploy-owner-app.yml --ref main
```

Approve the `owner-app-deploy` environment when the run asks. Then confirm that
the CSP is served and allows no inline script by keyword:

```powershell
curl.exe -sI "https://app.<owner-domain>/" | Select-String "content-security-policy"
```

In the browser's developer tools, confirm `/` and `/demo` load with no CSP
violation. This is the first real test of Direct Upload and `_headers`.

**Step 10. OWNER RUNS THIS: the M2 acceptance run.**

Against the INFRA-010 acceptance text, in a browser over HTTPS on
`app.<owner-domain>`:

1. Sign in through the Hosted UI, and note which sign-in page style appears.
2. Create a project.
3. Submit synthetic text, and see the analysis run saved.
4. Upload a Markdown file and watch its status reach a final state.
5. Without a token, an owner route returns 401:

   ```powershell
   curl.exe -s -o NUL -w "%{http_code}`n" "<api-base-url>/projects"
   ```

6. Record the Cognito tier and any domain charge once a bill shows it.

**Evidence to paste back, with no token, client ID, account ID or domain name:**

- [ ] The step 6 plan summary line, and confirmation that nothing was destroyed.
- [ ] The deploy run's conclusion and commit, from `main`.
- [ ] The CSP header check from step 9, with hosts and hashes removed.
- [ ] Sign-in succeeded, and the page style seen.
- [ ] The token is in `sessionStorage`, and no refresh token is in browser storage.
- [ ] A project created and a synthetic analysis saved.
- [ ] The Markdown upload's final status.
- [ ] The 401 from step 10.
- [ ] Any CORS, CSP or 429 error seen in the browser while polling.
- [ ] The Cognito tier, and any domain charge or that no bill has shown one yet.

**Evidence recorded (owner-run, 2026-11-07 to 2026-11-09):**

- Sign-in through the Hosted UI over HTTPS worked. The page looked like Cognito's default managed-login style; the version was **not** confirmed from the page.
- The browser's token exchange to the Cognito token endpoint returned 200 with the allowed-origin header.
- The access token is the only token kept: `sessionStorage` held exactly an access-token key and an expiry key, with no refresh or ID token key, and `localStorage` was empty.
- Preflights returned 204. The project list, project create (201), upload (202) and document-status calls worked from the owner-app origin.
- A synthetic analysis run saved a result (about 90 tokens).
- The 401 without a token was observed.
- The deployed response carried the generated CSP with hashes and no `'unsafe-inline'`, and no console violation appeared on the pages exercised.
- The cross-account custom domain attached with a DNS-only CNAME and reached Active with SSL.

**Not verified:** `sessionStorage` contents after sign-out; the 3 s polling
spacing and the 5 requests per second throttle under real polling; the Cognito
prefix-domain charge; CSP violations on pages not exercised. Accepting INFRA-010
or INFRA-002 is the owner's decision; neither is marked Accepted here.

*Updated 2026-11-12:* the sentence above predates the owner's acceptance of
INFRA-010 and INFRA-002 on 2026-11-09 (BACKLOG.md); it is kept as history.

**Billing access for the prefix-domain charge (2026-11-12, owner-reported):**
the owner's IAM user could not read Cost Explorer or Bills ("You need
permissions"). The root user's one-time account setting "IAM user and role
access to Billing information" is off. **Plan, not done:** turn that setting on
once in early December and read the Cognito line of the first bill. Until then
the prefix-domain charge stays **UNCONFIRMED**.

*Updated later on 2026-11-12 (owner-observed):* Bills and Cost Explorer now load
for the owner's IAM user. Which setting change caused this is not recorded here.
Cost Explorer shows no Cognito charge through 2026-11-12, but it lags, so the
prefix-domain charge stays **UNCONFIRMED** until the first monthly bill. See
[HARD-003 alarms, 2026-11-12](#hard-003-alarms-2026-11-12).

## Rebuild and owner-app verification, 2026-11-07 to 2026-11-09 (owner-run)

Recorded from the owner's report; no step was re-run for this entry. Image
digests, account IDs, the owner's domain and the API address stay in the owner's
private notes.

**Rebuild and apply:**

- The five images were built from `main` at
  `23c59a88f6f30b54e16acde433ce3caa2830d45e`, on the base digest pinned on
  2026-11-07 (see [Refresh the base image digest](#refresh-the-base-image-digest)).
- pypdf 6.21.4 and certifi 2026.10.19 were verified inside all five built images.
  The API image contains the preflight middleware and the archived-upload refusal.
- The images were pushed with the documented credential-helper fallback. Each ECR
  manifest is a single OCI image manifest and equals the local manifest digest.
- The targeted apply reported 0 added, 4 changed, 1 destroyed: the four
  `image_uri` updates, and the `OPTIONS /{proxy+}` route that had been removed
  from code.
- The four functions read back Active and Successful on the pushed digests. A
  follow-up targeted plan reported no changes.

**ECR scan on push:**

- `api` and `parser`: `COMPLETE`, with MEDIUM 2 and no HIGH key in the counts.
- `general` and `executor`: the CLI errored ("NoneType" item assignment), so their
  results were not read.
- The two MEDIUM findings were **not** named and **not** triaged.

**SG-07 item 2 stays OPEN.** A count is not a by-name comparison against the six
HIGH CVEs of the
[2026-10-22 triage](#sg-07-item-2-triage-2026-10-22), two of the five images were
not read, and the owner's risk acceptance runs until 2026-11-20.

**Live checks against the API address:**

- `OPTIONS` preflight from the allowed origin returns 204, with
  `access-control-allow-origin` present once.
- From another origin it returns 204 without that header.
- `/health` returns 200, and `/projects` returns 401 without a token.

The owner-app M2 evidence is listed under "Evidence recorded" in the
[owner-app deployment runbook](#owner-app-deployment-runbook-infra-010-stage-6b-owner-run).

### Finding: the sample requirements yield no Markdown requirements (OPEN)

The Markdown parser (`apps/api/src/ai_qa_copilot_api/markdown_parser.py`,
`_REQUIREMENT`, read 2026-11-09) recognizes a requirement only on a line such as
`- REQ-ID: text`: an optional list marker, then a `REQ-` or `REQUIREMENT-` ID,
then a colon or dash separator. Heading lines are treated only as context. The
repository's own `fixtures/sample-requirements.md` writes each requirement as a
heading (`### REQ-AUTH-001 — ...`), so parsed as Markdown it yields 0
requirements. The promoter (`parser_evidence_promotion.py`) then rejects the empty
result as `PARSER_EVIDENCE_INVALID`, and the status panel shows only "parser:
rejected".

Observed twice in production on 2026-11-07, and reproduced locally by the owner
(Markdown: 0 requirements; text: 167). A small file with two
`- REQ-ORDER-00N: ...` lines reached accepted (sections 2, requirements 2).

**OPEN:** either the sample or the parser pattern should change, and the
empty-result rejection reason is misleading. Neither is changed here.

**Plan, OWNER DECISION 2026-11-12 (finding still OPEN):** the parser's matching
rules and the hash-pinned sample fixture are **not** changed before the freeze. A
web-only change will show a hint when a Markdown file ends as `parse_failed`
("No requirement lines found. Use lines like - REQ-ORDER-001: text"), and a docs
section will describe the accepted format. Heading-form requirements
(`### REQ-X - title`) and a clearer rejection reason in the API are post-freeze
design work. The hint and the docs section are **NOT done**.

*Updated 2026-11-13:* the hint and the format section are implemented in code
but **NOT deployed**. The hint is in
`apps/web/src/app/document-status-panel.tsx`, and the format section is
[Accepted Markdown requirement format](#accepted-markdown-requirement-format)
below. The deploy is the owner-run owner-app deploy workflow. The parser rules
and the sample fixture are unchanged, and the finding stays **OPEN**.

*Deploy update 2026-11-13:* the "NOT deployed" note above is stale. The
owner-app deploy workflow (run #2, on commit 2d2b237) deployed the hint and
the format section. The hint was seen live on the rejected sample file and was
absent on parsed files. The finding stays **OPEN**.

### Accepted Markdown requirement format

What the parser code does, read from
`apps/api/src/ai_qa_copilot_api/markdown_parser.py` (`PARSER_VERSION`
`markdown-text-v1`) on 2026-11-13. Each line is checked first against the
heading rule, then against the requirement rule:

```python
_HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
_REQUIREMENT = re.compile(
    r"^\s*(?:[-*+]\s+)?((?:REQ|REQUIREMENT)-[A-Z0-9][A-Z0-9_-]*)\s*[:—-]\s*(.+?)\s*$",
    re.IGNORECASE,
)
```

- **Requirement line:** a requirement unit is one line of this form:
  - optional leading spaces;
  - an optional list marker (`-`, `*` or `+`, then whitespace);
  - an ID starting with `REQ-` or `REQUIREMENT-` (any case; stored in upper
    case), then letters, digits, `_` or `-`;
  - a separator: a colon, an em dash or a hyphen;
  - non-empty text.

  That is, `- REQ-ID: text`.
- **Headings:** a heading line (`#` to `######`, then a space) is never a
  requirement. It only sets the heading context recorded with the following
  requirement lines.
- **Other lines:** in a Markdown document, every other line is ignored. In a
  text document (`.txt`), every other non-empty line becomes a requirement
  without an ID.

Example that yields two requirements under the heading "Orders":

```markdown
## Orders

- REQ-ORDER-001: The owner can create an order.
- REQ-ORDER-002: An order total is never negative.
```

**Not recognized:** heading-form requirements such as
`### REQ-X - title`. The heading rule matches such a line first, so it only
sets context. `fixtures/sample-requirements.md` writes each requirement that
way, so as Markdown it parses to **zero** requirements. The empty result is
then rejected (see the finding above), and the document ends as
`parse_failed`.

**Size:** the per-type limit for Markdown and text is 2 MiB (`_FILE_TYPES` in
`ingestion.py`). Terraform does not set `DOCUMENT_UPLOAD_MAX_BYTES`, so 2 MiB
is the effective cap in production (INFRA-006).

## HARD-003 alarms, 2026-11-12

**Status:** code only, on a branch. Nothing is planned or applied, and no AWS
call was made for this entry. The facts under "Found today" were read by the
owner.

*Updated 2026-11-12, later:* the code was merged (PR #257) and applied by the
owner the same evening. Both acceptance observations were made; see
[Apply and observations](#apply-and-observations-2026-11-12-owner-run). The
status line above is kept as history.

### What the code adds

- **Module `infra/modules/alarm_notifications`:**
  - A customer managed KMS key with rotation on and a 7-day deletion window,
    plus an alias named `alias/<name prefix>-alarms`. Its key policy has two
    statements: the account root administers the key, and
    `cloudwatch.amazonaws.com` may call `kms:GenerateDataKey*` and
    `kms:Decrypt`, limited by `aws:SourceAccount` to this account. There is no
    `sns.amazonaws.com` grant, and no `aws:SourceArn` condition (not checked).
  - An SNS topic `<name prefix>-alarms` encrypted with that key.
  - A topic policy that lets only `cloudwatch.amazonaws.com` publish, limited
    by `aws:SourceAccount`.
  - One email subscription to the root variable `alarm_email`. That variable
    is sensitive, has no default and is validated as non-empty with an `@`.
    The real address goes only in the git-ignored `production.tfvars`; the
    example file has the placeholder `alerts@example.invalid`.
- **Database module:** a new input `alarm_topic_arn` (default empty). The
  production root passes the topic ARN, so the two existing RDS alarms gain
  `alarm_actions` and `ok_actions`. Their names, metrics, dimensions and
  thresholds are unchanged. Their descriptions change from "Console only; no
  notification." to "Notifies the HARD-003 alarm topic.", so a plan should
  show in-place updates only (not yet planned).
- **Compute API module, new file `alarms.tf`:** three alarms. Each uses one
  5-minute period, `Sum`, `GreaterThanOrEqualToThreshold`,
  `treat_missing_data = "notBreaching"`, and actions on ALARM and OK. Each
  threshold is a production-root variable with a default:

  | Alarm | Metric | Dimension | Default threshold | Why |
  |---|---|---|---|---|
  | `<name prefix>-api-lambda-errors` | `AWS/Lambda` `Errors` | API function name | 1 (`api_errors_alarm_threshold`) | Little traffic, so one unhandled error is worth an email |
  | `<name prefix>-http-api-4xx` | `AWS/ApiGateway` `4xx` | `ApiId` | 10 (`http_api_4xx_alarm_threshold`) | The throttling signal; see below |
  | `<name prefix>-api-lambda-throttles` | `AWS/Lambda` `Throttles` | API function name | 1 (`api_throttles_alarm_threshold`) | No reserved concurrency, so any throttle refused a request |

  The dimensions come from the module's own resources. A new output,
  `http_api_id`, exports the HTTP API ID.
- **Monthly cost:** one customer managed KMS key at about 1 USD per month,
  plus request charges. This is an **unverified estimate** from memory, not
  read from the KMS pricing page or the repository's pricing files. Alarm and
  SNS email charges are not estimated here.

### Why a customer managed key

The topic cannot use the AWS managed key `alias/aws/sns` for CloudWatch
alarms. The Amazon SNS Developer Guide page "Managing Amazon SNS encryption
keys and costs" was read for this change on 2026-11-12. Its section "Enable compatibility
between event sources from AWS services and encrypted topics" says to:

- use a customer managed key;
- grant the service principal `kms:GenerateDataKey*` and `kms:Decrypt` in the
  key policy (it lists `cloudwatch.amazonaws.com` for Amazon CloudWatch);
- optionally add `aws:SourceAccount` and `aws:SourceArn` conditions.

It does not ask for an `sns.amazonaws.com` grant. **Whether an alarm email
actually arrives is NOT verified** until the owner's test below.

### Why the throttling alarm uses 4xx

The API Gateway Developer Guide page "Monitor CloudWatch metrics for HTTP
APIs", read for this change on 2026-11-12, lists only `4xx`, `5xx`, `Count`,
`IntegrationLatency`, `Latency` and `DataProcessed`, with the `ApiId`
dimension. There is **no throttle metric** for HTTP APIs. A request rejected
by the stage throttle (5 requests per second, burst 10) returns 429, which
counts in `4xx`.

But `4xx` also counts 401, 403, 404 and 413 responses, so the alarm is not
specific to throttling. The default threshold of 10 in 5 minutes was chosen
so that normal owner use (an occasional 401 after a token expires) stays below
it, while a throttled burst would go over it.

### Checkov

Checkov 3.3.20 passes with no new skip: 400 passed, 0 failed, 63 skipped,
the same skip count as before. A first version wrote the key policy as an
`aws_iam_policy_document`. Three generic IAM-document checks failed on it
(CKV_AWS_109, CKV_AWS_111, CKV_AWS_356), because they read the key policy's
`"Resource": "*"` as every resource, while in a key policy it means this key.
The same statements are now inline on the key. The KMS and SNS checks
CKV_AWS_7, CKV_AWS_33, CKV_AWS_227, CKV2_AWS_64 and CKV_AWS_26 pass.

### Found today (owner-read, 2026-11-12)

- **Budgets:** two budgets exist in the account, outside Terraform. They stay
  that way.
  - `monthly-35`: 35 USD, with alerts at 80% and 100% of actual and 100% of
    forecast. Both of its 2 emails are verified. No actions.
  - `monthly-50-hard`: 50 USD, with alerts at 80% and 100% of actual. Its
    subscribers were not checked.
- **RDS alarms:** the two alarms had zero actions.
- **Cost, 2026-11-01 to 2026-11-12, by service (Cost Explorer, USD):**

  | Service | USD |
  |---|---|
  | RDS | 5.32 |
  | VPC | 1.38 |
  | EC2 compute | 1.15 |
  | Secrets Manager | 0.61 |
  | EC2-Other | 0.24 |
  | ECR | 0.11 |
  | Cognito | 0 |
  | Tax | 1.59 |

  Cost Explorer lags, so Cognito shows no charge through 2026-11-12. Recheck it
  on the first monthly bill. The cause of the VPC line is **NOT verified**.
- **Billing access:** Bills and Cost Explorer now load for the owner's IAM
  user. Which setting caused this is not recorded.

### Owner-run steps, TO DO

1. A targeted plan and apply of the new module and the changed alarms. Check
   that the plan creates the key, the alias, the topic, the topic policy, the
   subscription and three alarms, and updates the two RDS alarms in place
   only.
2. Click the SNS subscription confirmation email. The subscription stays
   **Pending** until then.
3. Set one alarm to ALARM by hand with `aws cloudwatch set-alarm-state` and
   see the email arrive. This is the first evidence that the key policy
   works.
4. Exceed the 5 requests per second API throttle and observe HTTP 429. How the
   HTTP API throttle behaves on `/health` is **NOT verified**.

HARD-003 stays **NOT Accepted** until these observations are done.

*Updated 2026-11-12, later:* steps 1 to 4 are **DONE**; see below. Nothing that
the acceptance requires remains. The list above is kept as history.

### Apply and observations, 2026-11-12 (owner-run)

Recorded from the owner's report; no step was re-run for this entry, and no
AWS call was made.

- **Apply (evening of 2026-11-12):** the plan showed 8 to add, 2 to change and
  0 to destroy, with nothing outside the alarm path. The apply completed with
  the same counts.
- **Subscription:** created as `PendingConfirmation`, then confirmed by the
  owner by clicking the SNS email. An earlier test alarm that fired while the
  subscription was still unconfirmed delivered nothing, as expected.
- **Test alarm (observed):**
  - The owner ran `aws cloudwatch set-alarm-state` on the API Lambda `Errors`
    alarm.
  - An ALARM email arrived at 03:23:16 UTC on 2026-11-13, and an OK email at
    03:24:24 UTC.
  - The alarm history showed "Successfully executed action" for the topic.

  This verifies that CloudWatch can publish to the topic encrypted with the
  customer managed key under the `aws:SourceAccount` condition. The alarm went
  back to OK about a minute after the test because no datapoints were received
  (`treat_missing_data = "notBreaching"`), not after a full 5-minute period.
- **Quota rejection (observed):** 60 simultaneous GET requests to the API
  health route from the owner's machine returned 52 × 200 and 8 × 429, with no
  5xx. How the token bucket behaves is **NOT verified**.

**Still optional, not exercised:**

- The `4xx` alarm (threshold 10 in 5 minutes) was not exceeded by the 8
  rejections, and its email path was not separately exercised.

**Other notes:**

- Bills and Cost Explorer load for the owner's IAM user (recorded above).
- The KMS key's monthly cost is still an **unverified estimate**.

Accepting HARD-003 is the owner's decision; it is not recorded here.

*Updated 2026-11-12, later:* OWNER DECISION 2026-11-12: HARD-003 is
**ACCEPTED** on these observations. The gaps stay recorded: the `4xx` alarm's
email path was not exercised, the token-bucket behavior is not verified, the
KMS key cost is an unverified estimate, and two budgets exist outside Terraform
(the second one's subscribers were not checked). The sentence above is kept as
history. See BACKLOG.md, HARD-003.

## Restore exercise, 2026-11-12 (owner-run)

Recorded from the owner's report; no step was re-run for this entry, and no
AWS call was made. Times are UTC unless marked otherwise. The exercise ran on
the evening of 2026-11-12 (UTC-05:00).

- **Source:** the newest automated snapshot, from 2026-11-12 05:34 UTC. Eight
  daily snapshots existed, backup retention is 7 days, and the latest
  restorable time was within minutes of the query.
- **Restore:** `aws rds restore-db-instance-from-db-snapshot` created a
  temporary instance, named like the production instance with a
  `-restore-test` suffix, with these settings:
  - the production DB subnet group;
  - the production database security group;
  - the production parameter group;
  - no public access;
  - Single-AZ;
  - IAM authentication on;
  - deletion protection on.
- **Result:** it reached `available` in about 10 minutes, with engine 17.10,
  20 GiB of storage, encrypted and not publicly accessible.
- **Deletion:** deletion protection was turned off, then the instance was
  deleted with skip-final-snapshot and delete-automated-backups. A later
  listing showed only the production instance.
- **Production:** the production database was not modified.
- **NOT checked:**
  - Data integrity: nobody connected to the copy or ran the migration runner's
    status action against it.
  - How the RDS-managed master secret behaves for a restored copy.
- **Cost:** about 20 minutes of a db.t4g.micro. This is an estimate, not read
  from a bill.

Owner decisions 2026-11-12: INFRA-003 and HARD-004 **ACCEPTED** with the limit
that data integrity was not checked (BACKLOG.md).

## Image rollback exercise, 2026-11-12/13 (owner-run)

Recorded from the owner's report; no step was re-run for this entry. The
exercise covered the parser function only. Each targeted plan showed 0 to
add, 1 to change and 0 to destroy, and only `image_uri` changed.

- **Forward:** from the 2026-11-07 image to the 2026-11-09 image, which was
  already pushed but never deployed. The apply took about 20 s, and the
  function showed `Active` / `Successful`. An upload (`test-2.md`) reached
  `parsed` with "parser: accepted".
- **Back:** to the 2026-11-07 image. The apply took about 21 s, and the
  function showed `Active` / `Successful`. An upload (`test-3.md`) reached
  `parsed` with "parser: accepted".
- **End state:** the final tfvars image set equals the 2026-11-07 set.
- **Targeting quirk:** in PowerShell, quoting a single instance index in
  `-target` failed, so the target was the whole function set
  (`-target=module.compute_api.aws_lambda_function.this`). The plan still
  showed only the parser changing.
- **Not exercised:** the API, general and executor functions were not rolled
  back.

## Restore and rollback procedures (HARD-004), 2026-11-12

Owner-run procedures, written as the exercise above was performed. Run them in
PowerShell with the owner's local credentials (the INFRA-005 exception).
Placeholders in angle brackets are private values from the owner's notes or
`terraform output`; do not commit them.

- `<prefix>` is the naming prefix, so the production instance is
  `<prefix>-postgres`, the subnet group `<prefix>-database` and the parameter
  group `<prefix>-postgres17`.
- `<copy>` is `<prefix>-postgres-restore-test`.

**Exact flags:** the restore and delete flags below match the settings
recorded for the exercise. The owner's exact command lines are not recorded
here.

*Updated 2026-11-13:* step (c) now matches the restore the owner ran,
including `--db-instance-class db.t4g.micro`. The sentence above is kept as
history.

### Database restore to a temporary instance

(a) List the automated snapshots and the latest restorable time:

```powershell
aws rds describe-db-snapshots --db-instance-identifier <prefix>-postgres --snapshot-type automated --query "DBSnapshots[].[DBSnapshotIdentifier,SnapshotCreateTime,Status]" --output table
aws rds describe-db-instances --db-instance-identifier <prefix>-postgres --query "DBInstances[0].LatestRestorableTime"
```

Pick the newest snapshot whose status is `available`.

(b) Read the source instance's placement and flags:

```powershell
aws rds describe-db-instances --db-instance-identifier <prefix>-postgres --query "DBInstances[0].{SubnetGroup:DBSubnetGroup.DBSubnetGroupName,SecurityGroups:VpcSecurityGroups[].VpcSecurityGroupId,ParameterGroups:DBParameterGroups[].DBParameterGroupName,Class:DBInstanceClass,MultiAZ:MultiAZ,Public:PubliclyAccessible,IAMAuth:IAMDatabaseAuthenticationEnabled}"
```

Keep the security group ID in a shell variable or the private notes, never in
the repository.

(c) Restore into a new identifier. A restore always creates a new instance; it
never overwrites the source.

```powershell
aws rds restore-db-instance-from-db-snapshot --db-instance-identifier <copy> --db-snapshot-identifier <snapshot> --db-instance-class db.t4g.micro --db-subnet-group-name <prefix>-database --vpc-security-group-ids <database security group ID> --db-parameter-group-name <prefix>-postgres17 --no-publicly-accessible --no-multi-az --enable-iam-database-authentication --deletion-protection
```

(d) Wait, then check the copy:

```powershell
aws rds wait db-instance-available --db-instance-identifier <copy>
aws rds describe-db-instances --db-instance-identifier <copy> --query "DBInstances[0].{Status:DBInstanceStatus,Engine:Engine,Version:EngineVersion,StorageGiB:AllocatedStorage,Encrypted:StorageEncrypted,Public:PubliclyAccessible}"
```

Expect `available`, `postgres`, 17.x, 20, `true` and `false`. In the exercise
this took about 10 minutes.

(e) Delete the copy safely. First confirm that the identifier ends in
`-restore-test`; never run these steps against `<prefix>-postgres`.

```powershell
aws rds modify-db-instance --db-instance-identifier <copy> --no-deletion-protection --apply-immediately
aws rds delete-db-instance --db-instance-identifier <copy> --skip-final-snapshot --delete-automated-backups
aws rds wait db-instance-deleted --db-instance-identifier <copy>
aws rds describe-db-instances --query "DBInstances[].DBInstanceIdentifier"
```

The last listing must show only `<prefix>-postgres`.

### Image rollback of a Lambda function

(f) Roll back by digest through Terraform:

1. Confirm that the target image still exists in the function's ECR
   repository (see the warnings below).
2. In the private `production.tfvars`, set that function's entry in
   `image_uris` to the target image by digest.
3. Plan with the whole function set as the target. Quoting a single instance
   index failed in PowerShell.

   ```powershell
   terraform plan "-var-file=production.tfvars" "-target=module.compute_api.aws_lambda_function.this" "-out=tfplan"
   ```

   Expect 0 to add, 1 to change and 0 to destroy, with only that function's
   `image_uri` changing. Otherwise, stop and do not apply.
4. Apply with `terraform apply tfplan`.
5. Check the function:

   ```powershell
   aws lambda get-function-configuration --function-name <prefix>-<function> --query "{State:State,LastUpdateStatus:LastUpdateStatus}"
   ```

   Expect `Active` and `Successful`.
6. For the parser, upload one small Markdown file from the owner app and see
   it reach `parsed` with "parser: accepted".
7. Roll forward the same way.

### Warnings

- A restore never overwrites production: it creates a new instance under a
  new identifier.
- A restored instance must not be public. Keep `--no-publicly-accessible`, and
  check `PubliclyAccessible` is `false` in step (d).
- Delete copies promptly. A copy is billed like a second instance while it
  exists, and its deletion protection must be turned off first.
- ECR keeps only the 5 newest images per repository (`ecr_images_to_keep` in
  `infra/modules/data_plane` and `images_to_keep` in
  `infra/modules/migration`, both default 5). A rollback target must still
  exist; check before planning.
- **Open improvement:** add a data-integrity step, either connecting to the
  copy or running the migration runner's status action against it. Add it
  once the runner's target selection has been read; it was not done in the
  exercise.

## Dependabot and the Python lock, 2026-11-12

### Finding: Dependabot cannot maintain the Python lock (OPEN)

Observed on 2026-11-12 (owner-reported) on Dependabot PRs #230, #235, #250, #251
and #252: `uv sync --locked` fails in CI with "The lockfile at uv.lock needs to
be updated, but --locked was provided". Dependabot had reported earlier that it
does not support the repository's pinned uv 0.11.16 (it listed 0.13.7). The five
dev-tool updates (alembic, mypy, ruff, types-pyyaml and pytest) were applied by
hand with the pinned uv (PR #253), and the five PRs were closed.

Dependabot's `github-actions` updates work. But whenever one edits
`.github/workflows/docs-validation.yml`, it fails the manifest check and the
pinned-workflow-hash test (`test_existing_workflows_are_unchanged`), so each such
PR needs a manual manifest regeneration and a one-line hash update.

**Open decisions, NOT made:**

- raise the pinned uv to a version Dependabot supports;
- stop Dependabot from updating the Python lock;
- drop `docs-validation.yml` from the pinned-hash test.

**OPEN:** to be decided after the 2026-12-06 freeze.

### Note: a pytest warning that pytest 10 will turn into a failure

With pytest 9.2.0 (PR #253), the test run shows a `PytestRemovedIn10Warning`
from anyio's pytest plugin, which still uses the renamed `CallSpec2`. It is a
warning today, and it will become a failure under pytest 10 unless anyio
changes. It is not a defect in this repository.

## ECR retention apply, 2026-11-29 (HARD-005 a)

Owner-run on 2026-11-29; not re-checked here. This implements HARD-005
deliverable (a) (`docs/BACKLOG.md`): the production root passes
`ecr_images_to_keep = 10` to the `data_plane` module.

- **Plan:** from `main` at `d9a8fcd`, targeted at
  `aws_ecr_lifecycle_policy.function`, the result was "4 to add, 0 to change,
  4 to destroy".
  - Each of `api`, `parser`, `general` and `executor` was replaced, because
    the provider forces replacement when the policy text changes.
  - The only differences were the description and `countNumber`, each going
    from 5 to 10.
  - No image, repository, IAM or Lambda resource, and no `migrate`
    repository, was in the plan.
  - The earlier expectation of "0 to add, 4 to change" was wrong.
- **Apply:** "Apply complete! Resources: 4 added, 0 changed, 4 destroyed."
  Each destroy and create took about a second.
- **Live re-read after the apply:**
  - All four repositories' policies read "Keep the 10 most recent images",
    `tagStatus` any, `countType` `imageCountMoreThan`, `countNumber` 10.
  - The `api` repository still holds five images, including the deployed
    image (digest prefix f31929c1, the oldest, pushed 2026-11-07).
  - The image counts of `parser`, `general` and `executor` are not recorded
    here.
- **Drift check:** a plain plan after the targeted apply (owner-run,
  2026-11-30 local time; `terraform plan -var-file=production.tfvars
  -lock=false` from `infra/environments/production`) printed "No changes. Your
  infrastructure matches the configuration." It used the `aws` provider
  v6.68.0; the Dependabot bump to 6.73 is not applied. This is the check that
  the targeted apply left no other drift.
- **Not changed:** the `migrate` repository, which keeps its own
  `images_to_keep` (default 5, `infra/modules/migration`). Whether its image is
  deployed is **NOT VERIFIED**, so the no-push rule stays in force for
  `migrate` only.
- **Not tested:** whether a running Lambda function survives the deletion of
  its image stays **NOT VERIFIED**.
- **No-push rule:** lifted for `api`, `parser`, `general` and `executor`. Any
  deploy of new images to a deployed function still requires a HARD-002 rerun
  before the 2026-12-06 freeze (HARD-002 rerun rule of 2026-11-25; SG-07 item
  2). Pushing an image alone changes no running image, but the ECR push rule
  for `migrate` stays until its deployment is checked.

## Quarantine delete grant apply, 2026-11-30 (HARD-005 b)

Owner-run on 2026-11-30; not re-checked here. This implements HARD-005
deliverable (b) (`docs/BACKLOG.md`): the API role's `DeleteQuarantine`
statement in `infra/modules/data_plane`.

- **Plan:** from `main`, targeted at
  `module.data_plane.aws_iam_role_policy.function`, the result was "0 to add,
  1 to change, 0 to destroy".
  - Only the `api` role policy changed, in place, by adding the statement
    `DeleteQuarantine` (`s3:DeleteObject`, Allow, on `quarantine/*` of the data
    bucket).
  - The other roles' policies and all other statements were unchanged.
- **Apply:** "Apply complete! Resources: 0 added, 1 changed, 0 destroyed."
- **Live re-read (`aws iam get-role-policy`):** exactly one statement has Sid
  `DeleteQuarantine`: Action `s3:DeleteObject`, Effect Allow, Resource the
  data bucket's `quarantine/*`.
- **Drift check:** a plain plan afterwards (`terraform plan
  -var-file=production.tfvars -lock=false`) printed "No changes. Your
  infrastructure matches the configuration."
- **Not tested live:** the compensating delete itself (a failed database
  insert after the quarantine write). The grant is verified; the behavior is
  **NOT VERIFIED** live.
- **Versioning:** a delete adds a delete marker, and the bucket's 30-day
  noncurrent-version rule removes the version later.
- **No expiry rule:** there is none on `quarantine/` (owner decision
  2026-11-30), so raw uploads are retained indefinitely.

## Cost guardrails read, 2026-11-29 (HARD-005 e)

Live reads by the owner on 2026-11-29; not re-checked here. A record only:
nothing was applied or changed. Both budgets stay outside Terraform (see "Found
today (owner-read, 2026-11-12)" under HARD-003 alarms).

- **AWS budgets:** `monthly-35` (35 USD) and `monthly-50-hard` (50 USD) exist.
  - `monthly-50-hard` has two ACTUAL notifications, at greater than 80 percent
    and greater than 100 percent. Both were in state OK at the time of the
    read.
  - Each of those notifications goes to two email subscribers. The addresses
    are not recorded here.
  - `monthly-50-hard` has **no budget actions**, so it alerts and does not stop
    spend.
  - The `monthly-35` notifications and subscribers are **NOT VERIFIED** in this
    read. The 2026-11-12 read recorded them, but they were not re-read on
    2026-11-29.
- **OpenAI project `ai-qa-copilot-production`:**
  - a project spend limit of 6.00 USD, shown as "Limit enforced" (requests
    fail when it is reached), resetting in 2 days at the time of the read;
  - one spend alert at 100 percent (6 USD);
  - 0.00 USD spent at the time of the read.

  The project's rate limits and model allow-list are **NOT VERIFIED**.
- **What these controls do:**
  - **`monthly-50-hard` is an alert, not a hard cap.** Despite its name, it
    sends email and does not stop spend.
  - **The 6 USD OpenAI project limit is the only enforced spend cap found.** It
    covers OpenAI usage in that project only, not AWS charges.
  - Older wording that calls 50 USD a "hard limit" (the project charter's
    budget target and ADR-022's context) describes the budget target, not an
    enforced cap.

## CloudFront verification declined; guest demo host, 2026-10-21

Owner decision, documentation only: no Terraform, tfvars or AWS change. The
case number, account ID and correspondence stay in the owner's private notes.

- **AWS decision.** AWS declined the account's CloudFront verification
  request "at this time". The account can ask for a re-evaluation after it
  has established a history of paid billing.
- **`demo_cdn_enabled = false` is the intended state**, not a temporary one.
- **The CloudFront resources stay gated** behind the flag in Terraform,
  unchanged (distribution, origin access control, the two managed-policy data
  sources and the demo bucket policy statement; see
  [`demo_cdn_enabled`](#demo_cdn_enabled)), for a later re-evaluation.
- **Re-evaluation condition:** a history of paid billing on the account. **Do
  not open a second request until paid billing history exists.**
- **Guest demo host:** Cloudflare Pages, Direct Upload with
  `wrangler pages deploy <folder>` run locally by the owner after an
  interactive `wrangler login`, on the default `*.pages.dev` HTTPS address
  ([ADR-019](adr/ADR-019-guest-demo-snapshot.md) Decision 13). The demo
  bucket stays private and remains the record. The headers in
  [Headers a host must send for the guest demo](#headers-a-host-must-send-for-the-guest-demo)
  are set through a `_headers` file; its generator, the publish script and the
  entry page are INFRA-011 stage 4, and the first deploy is stage 5.
- **Owner-app frontend (INFRA-010):** still has no HTTPS host; its hosting
  question is open and not decided here. *(Note 2026-10-23: decided in
  [ADR-022](adr/ADR-022-owner-app-frontend-host.md), a separate Cloudflare
  Pages project; not yet built or deployed.)*

## Optional guest-demo CloudFront and the parser queue grant (2026-10-18)

Code only: **not planned, not applied.**

### Parser `sqs:SendMessage` removed

No parser code path sends to SQS or reads `GENERAL_QUEUE_URL`. The parser
handler (`lambda_workers.build_parser_composition`) reads only the claim
duration, `DATABASE_URL` and `DATA_BUCKET_NAME`, builds only an S3 client
(`s3_quarantine.py`), and imports neither `general_wakeup`, `parser_wakeup`
nor `main`; `GENERAL_QUEUE_URL` is read only by the API (`general_wakeup.py`,
through `main.py`). ADR-018 option A keeps the parser-to-general handoff in
the database and removes this grant.

- `infra/modules/data_plane`: the parser policy document loses the
  `EnqueueAcceptedGeneralJob` statement. It now has `WriteOwnLogs`,
  `ConsumeParserQueue` and `ReadQuarantine` only. The API's `EnqueueJobs` and
  the general policy are unchanged.
- `infra/modules/compute_api`: `GENERAL_QUEUE_URL` is removed from the parser
  environment as a leftover.
- `apps/api/tests/test_infra_contracts.py` pins both.

### `demo_cdn_enabled`

**Why the CloudFront distribution reached data-plane plans.** The demo bucket
policy (`aws_iam_policy_document.tls_only`) adds the CloudFront read statement
with `for_each = ... var.demo_cloudfront_distribution_arn != null ...`, and the
root fed that input from `module.compute_api.demo_distribution_arn`. Before
the distribution exists its ARN is unknown, so the condition and the whole
policy document were "known after apply", and a targeted `module.data_plane`
plan included the distribution and its origin access control as dependencies.

**The flag** (`compute_api` and the production root; bool, default **true**,
not nullable):

- `true` (default): unchanged. The distribution, its origin access control and
  the two managed-policy data sources are created as before (now `[0]`
  instances; `moved` blocks map the old addresses).
  **Correction (2026-10-19):** this said the old addresses were never
  applied. The origin access control **was** applied on 2026-10-13 (with the
  targeted `data_plane` apply), so its `moved` block does real work: it keeps
  the existing origin access control from being replaced. It is not a no-op.
  The distribution was never applied. Targeted plans must now include the
  moved objects; see
  [Targeted plans while `demo_cdn_enabled` is true](#targeted-plans-while-demo_cdn_enabled-is-true).
  Checkov results are identical (381 passed, 0 failed, 61 skipped).
- `false`: no `aws_cloudfront_*` resource and no CloudFront data-source lookup.
  The origin access control is gated too, because only the distribution uses
  it. The root passes `demo_cloudfront_distribution_arn = null`, a known value,
  so the demo bucket policy contains only `DenyInsecureTransport` and is fully
  known at plan time. The outputs `demo_distribution_domain_name` and
  `demo_distribution_arn` (module and root) are null. The root still
  references the compute module's output in that expression, so Terraform keeps
  the edge, but it resolves to zero CloudFront instances: a targeted
  `module.data_plane` plan no longer plans CloudFront.
- Either way the demo bucket stays private with Block Public Access on; there
  is no public-read alternative.

**While the flag is false the guest page has no HTTPS host.** No hosting
fallback is designed or built; INFRA-010 and INFRA-011 depend on the flag
being true again. Any AWS support case about CloudFront access (ID, date,
correspondence) stays in the owner's private notes, not in the repository.
**Update (2026-10-21):** the request was declined and the guest demo moves to
an external static host; see
[CloudFront verification declined; guest demo host, 2026-10-21](#cloudfront-verification-declined-guest-demo-host-2026-10-21).
INFRA-010 still depends on a host. **Update (2026-10-23):** INFRA-010 no
longer depends on this flag; the owner app is served from its own Cloudflare
Pages project ([ADR-022](adr/ADR-022-owner-app-frontend-host.md)), and the
flag stays `false`.

**Owner steps** (no plan was run for this change):

1. In the private `production.tfvars`, set `demo_cdn_enabled = false` (the
   example file has a commented line).

   **Expected plan while the flag is false (added 2026-10-19).** The origin
   access control applied on 2026-10-13 is **destroyed**: exactly 1 destroy,
   `module.compute_api.aws_cloudfront_origin_access_control.demo`. It has no
   charge, and it is recreated if the flag is turned back on. Nothing else is
   destroyed, and no `aws_cloudfront_distribution` appears (none was ever
   applied). **Not verified:** how the `moved` blocks behave when the count
   is 0. If Terraform reports "Moved resource instances excluded by
   targeting", add the `-target` options it lists to that plan.
2. Data-plane role policies, which carry this change and the INFRA-008 secret
   grants that were not applied yet:

   ```powershell
   terraform plan "-var-file=production.tfvars" '-target=module.data_plane.aws_iam_role_policy.function' "-out=tfplan"
   ```

   Expected in words: the parser role policy **updated in place** (the
   `EnqueueAcceptedGeneralJob` statement removed), and the api and general
   role policies updated in place (the `ReadApplicationSecrets` statement from
   INFRA-008 Stage A); no resource added, no destroy other than the origin
   access control above, and no `aws_cloudfront_distribution`. Stop on
   anything else.
3. A targeted `module.data_plane` plan with the flag false should show the
   demo bucket policy without a CloudFront statement and without "known after
   apply" for its policy; the only `aws_cloudfront_*` address is the origin
   access control destroy above.
4. In the later compute apply, the parser function is created without
   `GENERAL_QUEUE_URL`, and with the flag false the plan has two fewer
   resources (no distribution, no origin access control) than with it true.

## Migration runner (INFRA-012, 2026-10-17)

**Applied and run by the owner on 2026-10-17, then turned off again** (see
[Migration runner apply, 2026-10-17](#migration-runner-apply-2026-10-17)).
INFRA-012 is not Accepted.

**What it is.** A Lambda function, `ai-qa-copilot-production-migrate`, built
from the `migrate` target of `apps/api/Dockerfile.lambda` (arm64) and invoked
manually by the owner with the AWS CLI. It has no HTTP API, event source or
schedule. It runs in the egress-compute subnet with the `egress_compute`
security group: TCP 5432 to the database group was already allowed, and
Secrets Manager is reached through the NAT instance.

**Image.** The four function images are unchanged. Two new stages,
`migrate-dependencies` and `migrate`, install the runtime dependencies plus the
locked `migrate` dependency group (`alembic==1.19.0`, which brings `mako` and
`markupsafe`; all have arm64 wheels or are pure Python) and copy
`apps/api/alembic.ini` and `apps/api/alembic/` to `migrations/` in the task
root. A top-level `alembic/` there would shadow the installed `alembic`
package. The ignore-file allowlist gains the two Alembic paths. `uv.lock`
changed only by the group metadata (no version moved).
`scripts/build_lambda_images.py --function migrate` builds it; the default
build stays the four functions.

**Handler** (`ai_qa_copilot_api.lambda_migrate.handler`), event field
`action`:

| Action | What it does | Response |
|---|---|---|
| `status` | Reads `alembic_version`, the packaged head and the installed pgvector version; no lock. | `revision`, `head`, `at_head`, `pgvector_version` |
| `migrate` (default, also for `{}`) | `pg_try_advisory_lock` (a second run fails instead of waiting), `alembic upgrade head` through the unchanged `env.py`, revision and pgvector version read back, lock released. | `revision_before`, `revision`, `head`, `at_head`, `upgraded`, `pgvector_version` |
| `create_app_user` | Under the same lock: requires a migrated database; creates the application role (or, with `"rotate": true`, resets its password); grants; then writes the URL to the `database-url` secret. | `role_created`, `password_rotated`, `secret_written`, `tables_granted`, `append_only_tables` |
| `apply_grants` | Under the same lock: requires the role to exist; re-runs the grant statements below (REVOKE, GRANT, default privileges). No password change, no secret write; `rotate` is refused. | `tables_granted`, `append_only_tables` |

Unknown actions, unknown event fields, a non-boolean `rotate` and `rotate` on
another action fail closed before any AWS or database call.

**Transactions.** `env.py` reads `DATABASE_URL` and runs all pending
migrations inside one `context.begin_transaction()`;
`transaction_per_migration` is not set, and PostgreSQL has transactional DDL,
so a failed upgrade rolls back every pending migration and `alembic_version`
keeps its old value. No migration uses `CONCURRENTLY` or an autocommit block.
`env.py` and the migrations are unchanged; the runner sets `DATABASE_URL` in
its own process for the upgrade only and removes it afterwards. A failure is
reported as `Upgrade failed (<exception type>); revision before X, after Y`
with Y read back from the database. A PostgreSQL integration test in
`db-check` proves this with a probe migration that creates a table and then
raises: the revision stays at head and the table does not exist.

**Credentials.** The RDS-managed master secret (`MASTER_SECRET_ARN`) is read
at invocation; it must hold `username` and `password` (other keys are
ignored). Host, port and database come from `DB_HOST`, `DB_PORT`, `DB_NAME`.
Connections used `sslmode=require` until INFRA-008 Stage B (2026-10-19), which
copies the RDS CA bundle into every image and switches every runner URL and
connection to `sslmode=verify-full` (see the Stage B section). The master user is a
member of `rds_superuser`, which `CREATE EXTENSION vector` in
`0001_enable_pgvector` needs because pgvector is not a trusted extension on
RDS (ADR-020).

**Application role** (`APP_DB_USER`, default `ai_qa_copilot_app`):

- `CREATE ROLE ... WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT
  NOREPLICATION NOBYPASSRLS`; a password from `secrets.token_urlsafe(32)` (32
  random bytes).
- The password is sent to PostgreSQL only as a **SCRAM-SHA-256 verifier**
  computed by the runner; PostgreSQL stores a pre-encrypted password as-is.
  The PostgreSQL docs warn that a cleartext `PASSWORD` may be logged in the
  server log (for example when the statement fails); with the verifier, no
  SQL text, server log, exception, log record or response contains the
  password. All SQL is composed with `psycopg.sql` (`Identifier`, `Literal`);
  a test checks every `sql.SQL(...)` argument is a constant string.
- Grants: `CONNECT` on the database; `USAGE` on schema `public`; `CREATE` on
  the schema revoked; per table `REVOKE ALL`, then:

  | Tables | Privileges | Why |
  |---|---|---|
  | `document_versions`, `execution_approvals`, `execution_jobs`, `indexing_jobs`, `parser_jobs`, `projects` | SELECT, INSERT, UPDATE | The application updates them (claims, leases, terminal states, `parser_version_id`, `archived_at`). |
  | `quality_report_revisions` | SELECT, INSERT, UPDATE | Rows are never updated. UPDATE is granted **only** because the code locks rows with `SELECT ... FOR UPDATE`, which PostgreSQL allows only with UPDATE privilege; the table's immutability therefore rests on application code, not on the grant. |
  | The other 20 tables | SELECT, INSERT | Append-only for the application. |
  | Any table in neither list | SELECT, INSERT | Fail closed: never the mutable grant. |
  | `alembic_version` | none | Only the runner reads it. |

  **No DELETE on any table:** no runtime DELETE was found in the code.
  `USAGE, SELECT` on all sequences (there are none today).
  `ALTER DEFAULT PRIVILEGES FOR ROLE <master> IN SCHEMA public` first revokes
  all table defaults, then grants **SELECT, INSERT** on future tables (and
  USAGE, SELECT on future sequences), so a table created by a later migration
  starts append-only. **To give a new table UPDATE:** add it to
  `MUTABLE_TABLES` in `lambda_migrate.py`, rebuild and push the migrate image,
  run `migrate`, then `apply_grants` (runbook step d); no password rotation
  is needed. The split was found by reading the code (ORM updates,
  `update()` statements and row locks), not by running every workflow as
  the role; the PostgreSQL integration test exercises it as the role
  (UPDATE allowed on a mutable table, refused on an append-only one, DELETE
  refused everywhere, a later table SELECT/INSERT only). A contract test
  fails when a migration adds a table that is in neither list.
- Order and failure window: the role change and all grants commit in one
  transaction **first**; the secret is written **last**. If the secret write
  fails, the database has the new password and the secret does not: the
  error says so and the fix is to rerun with `"rotate": true`.
- **A rotate breaks warm functions until their next cold start:** the API
  and general functions read the URL once per execution environment, so
  environments that are already warm keep the old password and their new
  connections fail until Lambda replaces them. After a rotate,
  `PutSecretValue` moves `AWSCURRENT` to the new version and `AWSPREVIOUS`
  to the previous one, so the previous URL (with the old, now invalid
  password) stays readable as `AWSPREVIOUS` (Secrets Manager
  PutSecretValue reference).
- The secret value is never read back or returned. If the role already
  exists, the action fails unless `rotate` is true; `rotate` on a role that
  does not exist also fails.

**Errors.** Every failure is a `MigrationRunnerError` with the step and an AWS
error code or exception type only; the AWS or database exception is not
chained, and no value, ARN, host, user name or SQL text appears. boto3 uses
standard retries with 3 attempts in total and 5 s timeouts.

**Terraform** (`infra/modules/migration`, wired in the production root):

- Always created: the `ai-qa-copilot-production-migrate` ECR repository
  (immutable tags, scan on push, AES256) and its lifecycle policy (5 images),
  so the image can be pushed before the runner is turned on.
- Only while `migration_enabled = true` (default false, count 0): the log group
  `/aws/lambda/ai-qa-copilot-production-migrate` (14 days), the role, the
  `AWSLambdaVPCAccessExecutionRole` attachment, the inline policy, the ECR
  pull policy for this function, and the function (arm64, image by digest,
  900 s, 1024 MB, egress subnet, `egress_compute` group).
- The inline policy: `logs:CreateLogStream`/`PutLogEvents` on its own log
  group; `secretsmanager:GetSecretValue` on the **RDS master secret ARN
  only**; `secretsmanager:PutSecretValue` on the **database-url secret ARN
  only**. No wildcard resource. The master secret uses the AWS managed key
  `aws/secretsmanager`, so no `kms:Decrypt` grant is needed. **No other
  function role can read the master secret**; the api and general roles can
  read only the two application secrets.
- Environment: `APP_ENV=production`, `DB_HOST`, `DB_PORT`, `DB_NAME`,
  `MASTER_SECRET_ARN`, `DATABASE_URL_SECRET_ARN`, `APP_DB_USER`; no value.
- `migration_image_uri` must end in `@sha256:<64 hex>` and not be the all-zero
  digest (validation), and must point at this module's repository
  (precondition when enabled).
- Checkov 3.3.20: 381 passed, 0 failed, 61 skipped. New suppressions on the
  module, each confirmed to fail without it and each with the same reason as
  the existing functions: `CKV_AWS_50` (X-Ray), `CKV_AWS_115` (reserved
  concurrency; overlapping runs are excluded by the advisory lock),
  `CKV_AWS_116` (DLQ; the owner invokes synchronously), `CKV_AWS_173`
  (environment holds no secret value), `CKV_AWS_272` (code signing),
  `CKV_AWS_136` (ECR AES256), `CKV_AWS_158` (log group default encryption),
  `CKV_AWS_338` (14-day retention).

**Cost.** No new secret is created. While the runner is enabled the log group
and function cost nothing material at a few manual invocations; the function
is meant to be turned off again. ECR storage for a few migrate images is not
material. No figure is claimed.

**Not here:** the parser database user and any `rds_iam` grant (INFRA-008
Stage B, which moves that item from INFRA-012), the CA bundle and
`verify-full`, parameter tuning, rotation automation, the compute apply.

**OPEN:** what happens to an open migration transaction when Lambda stops at
its timeout is not documented (PostgreSQL rolls back an open transaction
when its session ends; when the session ends after a Lambda timeout is
unverified). **Closed on 2026-10-17 by the owner's run:** the RDS-managed
master secret holds `username` and `password` keys, and a plain
`secretsmanager:GetSecretValue` grant is enough to read it (no `kms:Decrypt`).

**pgvector drift.** `status` and `migrate` return `pgvector_version`
(`extversion` of `vector` in `pg_extension`, or null). The owner records the
value from the first production `migrate` in ADR-020's pgvector drift item
(RDS at most 0.8.2, local Compose 0.8.6-pg17).

**Tests run (2026-10-17):** `db-check` on local Docker passed with the five
runner integration tests (SCRAM login, grants as the role, a later table,
the pgvector read, the advisory lock and the failing probe migration).

### Migration runner apply, 2026-10-17

Owner-observed facts; the account ID, registry host, database endpoint and
secret ARNs stay in the owner's private notes.

**Applied** (targeted plans, no CloudFront in any of them):

1. The two secret containers
   (`module.data_plane.aws_secretsmanager_secret.application`): plan 2 to add,
   applied.
2. `module.migration` with `migration_enabled` false: the migrate ECR
   repository and its lifecycle policy, plan 2 to add, applied.
3. `module.migration` with `migration_enabled = true` and the image digest:
   plan 6 to add, applied.
4. After the invocations, `migration_enabled = false`: 6 destroyed. The ECR
   repository and the image are kept.

**Image.** Built from `main` at `a150616` with
`scripts/build_lambda_images.py --function migrate` and pushed: digest
`sha256:e6e1c0af953800fb6c04d005b00fdaeddd75a66121b7b7e7e4d8a3162c1e2092`,
a single OCI image manifest, ECR size 244,510,788 bytes. ECR scan on push
complete: HIGH 12, MEDIUM 20, LOW 5, UNDEFINED 1, the same counts as the four
function images (shared base layers). Not triaged; the SG-07 context in the
INFRA-009 push record is unchanged. One `docker login` attempt returned HTTP
400 and the same procedure succeeded on retry; the cause is unknown.

**Invocations** (AWS CLI, `AWS_MAX_ATTEMPTS=1`, 960 s read timeout):

| Action | Result |
|---|---|
| `status` (empty database) | `revision` null, `head` `0021_analysis_run_provider`, `at_head` false, `pgvector_version` null |
| `migrate` | `revision_before` null, `revision` `0021_analysis_run_provider`, `at_head` true, `upgraded` true, `pgvector_version` `0.8.2` |
| `create_app_user` | `role_created` true, `password_rotated` false, `secret_written` true, `tables_granted` 27, `append_only_tables` 20 |
| `status` (final) | `at_head` true, `pgvector_version` `0.8.2` |

The `database-url` secret's `LastChangedDate` changed after `create_app_user`;
its value was never read.

**What this verified:**

- The RDS-managed master secret has `username` and `password` keys, and a plain
  `GetSecretValue` grant on its ARN is enough to read it (the first `status`
  call succeeded).
- The function reaches Secrets Manager through the NAT instance and the
  database over TLS (`sslmode=require`) from the egress subnet.
- A clean production database was migrated to head and the revision read back
  (the INFRA-012 acceptance's first part). `CREATE EXTENSION vector` ran as the
  master user (`rds_superuser`) inside the single migration transaction.
- **pgvector drift (ADR-020):** RDS installed **0.8.2**; local Compose runs
  0.8.6-pg17. The difference is now recorded, not resolved; the retrieval
  index behaviour on 0.8.2 is not yet tested.
- The application role exists with the grants above (27 tables, 20
  append-only) and its URL is in the `database-url` secret.

**Not verified:**

- That the application role logs in to RDS: the SCRAM verifier login was
  verified only against local PostgreSQL (`db-check`).
- That the API and general bootstrap reads the URL and connects: that needs
  the compute apply.
- What a Lambda timeout does to an open migration transaction.
- The `openai-api-key` secret is still **empty**, so the API and general
  functions would fail closed at cold start today.

**Recovery window.** Both application secrets have a 30-day recovery window:
if one is deleted (by Terraform or by hand), a secret with the same name cannot
be created again for 30 days unless the deletion is cancelled with
`restore-secret` first.

### Migration runbook (owner, local credentials)

PowerShell, from `infra/environments/production` unless noted, under the
[local-credential apply exception](#local-credential-apply-exception).
`production.tfvars` must contain `database_freeable_memory_alarm_threshold_mib`
(every plan needs it). Read every plan in full. **Stop rule** for every plan
below: stop if it shows any destroy or replace (except step f), anything in
`module.compute_api`, or any IAM permission other than the ones listed in the
migration section. **Since 2026-10-19**, while `demo_cdn_enabled` is true,
every targeted plan below needs the three extra `-target` options in
[Targeted plans while `demo_cdn_enabled` is true](#targeted-plans-while-demo_cdn_enabled-is-true);
the three moved objects in `module.compute_api` are the only exception to the
rule above, and must show as moved only.

**a. Secret containers (INFRA-008 Stage A).** The two
`aws_secretsmanager_secret.application` resources depend only on the name
prefix, so they can be applied without CloudFront. The api and general role
policies and function environments are not needed for migrations and wait for
the compute apply. Smallest safe target list:

```powershell
terraform plan "-var-file=production.tfvars" '-target=module.data_plane.aws_secretsmanager_secret.application' "-out=tfplan"
```

Expect 2 to add, 0 to change, 0 to destroy; then `terraform apply tfplan`.
Do **not** set the `database-url` value by hand: step d writes it.

**b. ECR repository, then build and push only the migrate image.** With
`migration_enabled` unset or false:

```powershell
terraform plan "-var-file=production.tfvars" '-target=module.migration' "-out=tfplan"
```

Expect 2 to add (`aws_ecr_repository.migrate`, `aws_ecr_lifecycle_policy.migrate`)
and nothing else; apply. Then from the repository root on a clean commit:

```powershell
py scripts/build_lambda_images.py --function migrate
```

Push with the [image push runbook](#image-push-runbook-owner-local-credentials)
for the one repository `ai-qa-copilot-production-migrate` (replace the
`foreach` list with `"migrate"`; same commit, tag = SHA, same Windows
credential-helper fallback if `docker login` fails), and read the digest back
with the `describe-images` line. Expect a single OCI image manifest.

**c. Turn the runner on.** In `production.tfvars`:

```hcl
migration_enabled   = true
migration_image_uri = "<terraform output migration_ecr_repository_url>@sha256:<digest from step b>"
```

```powershell
terraform plan "-var-file=production.tfvars" '-target=module.migration' "-out=tfplan"
```

Expect 6 to add: the log group, the role, the VPC-access attachment, the
inline policy, the ECR repository policy and the function; 0 to change, 0 to
destroy. Check that the inline policy has exactly the three statements above.
Apply.

**d. Invoke** (repeat the block with each payload, in this order: status,
migrate, status, create_app_user). `apply_grants` is for later: after a
table is added to `MUTABLE_TABLES` and the new image is migrated, invoke it
with `'{"action":"apply_grants"}'`. The payload is written to a temporary
ASCII file; the response file holds only revisions, booleans and counts and is
deleted afterwards. `AWS_MAX_ATTEMPTS=1` stops the CLI from retrying a long
call, and the read timeout covers the 900 s function timeout.

```powershell
$Region = "us-east-1"
$Function = "ai-qa-copilot-production-migrate"
$Body = '{"action":"status"}'   # then '{"action":"migrate"}', then '{"action":"create_app_user"}'
$Payload = Join-Path $env:TEMP ("migrate-in-" + [guid]::NewGuid().ToString() + ".json")
$Response = Join-Path $env:TEMP ("migrate-out-" + [guid]::NewGuid().ToString() + ".json")
$env:AWS_MAX_ATTEMPTS = "1"
try {
    $null = [System.IO.File]::WriteAllText($Payload, $Body, [System.Text.Encoding]::ASCII)
    aws lambda invoke --region $Region --function-name $Function --cli-binary-format raw-in-base64-out --cli-read-timeout 960 --payload "file://$Payload" $Response --query "[StatusCode,FunctionError]" --output text
    Get-Content -LiteralPath $Response
} finally {
    Remove-Item -LiteralPath $Payload, $Response -Force -ErrorAction SilentlyContinue
    Remove-Item Env:AWS_MAX_ATTEMPTS -ErrorAction SilentlyContinue
}
```

The status code is 200 even when the function fails; a second column
`Unhandled` means a `MigrationRunnerError`, whose sanitized message is in the
response. Expected results: the first `status` shows `revision` null; `migrate`
shows `revision_before` null, `revision` equal to `head`, `upgraded` true and
`pgvector_version` (record it in ADR-020's pgvector drift item);
`create_app_user` shows `role_created` true and `secret_written` true. If
`create_app_user` reports that the secret was not written, rerun it with
`'{"action":"create_app_user","rotate":true}'`.

**e. Read back.** Run `status` again (expect `at_head` true), and check that
the `database-url` secret now has a version without printing it:

```powershell
aws secretsmanager describe-secret --region $Region --secret-id "ai-qa-copilot-production/database-url" --query "length(VersionIdsToStages)" --output text
```

**f. Turn the runner off.** Set `migration_enabled = false` (the image URI may
stay), then:

```powershell
terraform plan "-var-file=production.tfvars" '-target=module.migration' "-out=tfplan"
```

Expect exactly 6 to destroy (the resources from step c) and nothing else; the
ECR repository and its images stay. Apply.

## Secrets and the cold-start bootstrap (INFRA-008 Stage A, 2026-10-16)

**Secret containers applied on 2026-10-17** (targeted, 2 to add). The
`database-url` value was written by the migration runner
(`create_app_user`); `openai-api-key` is still **empty**. The bootstrap has
not run in AWS yet (no function exists before the compute apply). Stage B
(the parser database credential, the RDS CA bundle and
`sslmode=verify-full`) was applied and run on 2026-10-19 and is not
Accepted (see the Stage B section).

**Application code.** `apps/api/src/ai_qa_copilot_api/secrets_bootstrap.py`:

- In production the API and general functions receive only two ARNs,
  `DATABASE_URL_SECRET_ARN` and `OPENAI_API_KEY_SECRET_ARN`. Before the
  composition is built, the bootstrap calls `GetSecretValue` once for each and
  sets `DATABASE_URL` and `OPENAI_API_KEY` in `os.environ`. Every existing
  reader (`main.py` lifespan, the repositories, `model_gateway.py`) reads
  `os.environ` at startup, so none of them changed. The values stay in the
  process for the life of the execution environment; a successful load is not
  repeated.
- Where it runs: the API handler (`lambda_api.py`) before the once-per-process
  lifespan startup, and the general handler (`lambda_workers.py`) before its
  composition. The parser and executor handlers never load secrets.
- Fail closed (`SecretBootstrapError`, before any request or message is
  served): in `APP_ENV=production` both ARN variables are required; a value
  that is not a Secrets Manager ARN, a plain `DATABASE_URL` or
  `OPENAI_API_KEY` already in the environment, a missing, empty or binary
  secret, any AWS error (for example `ResourceNotFoundException`,
  `AccessDeniedException`, `DecryptionFailure`), any transport error, a
  database URL that is not PostgreSQL with host, database, user and password,
  and a key that is not one printable token. Both values are written only
  after both validate.
- Sanitized: messages name only the logical secret (`database-url`,
  `openai-api-key`) and the AWS error code or exception type; never a value,
  an ARN or a response body, and the AWS exception is not chained into the
  traceback. One log event, `secrets.loaded count=2`, with no value.
- Client: standard retry mode with **3 attempts in total** (one request and
  two retries), connect and read timeouts of 5 s. The boto3 default is legacy
  mode with 5 attempts in total, so this retries less than the default.
  Finding while testing: in a botocore `Config`, `retries={"max_attempts":
  3}` means 3 *retries* (botocore stores `total_max_attempts: 4`); the
  bootstrap uses `total_max_attempts` to avoid that. The existing S3 adapters
  use `max_attempts: 3`, so they make up to 4 attempts; they are unchanged
  here.
- Local and test runs without the ARN variables are unchanged: the bootstrap
  does nothing unless `APP_ENV` is `production` or an ARN variable is set.
- Tests: `apps/api/tests/test_secrets_bootstrap.py` (fake client and botocore
  `Stubber`, unsigned, no network).

**Terraform.**

- `infra/modules/data_plane`: two secret **containers**,
  `ai-qa-copilot-production/database-url` and
  `ai-qa-copilot-production/openai-api-key`, with no
  `aws_secretsmanager_secret_version`, so no value is in configuration,
  variables, tfvars or state. AWS managed key `aws/secretsmanager`; recovery
  window 30 days, so a deleted secret's name cannot be reused for 30 days
  unless the deletion is cancelled. A `ReadApplicationSecrets` statement grants
  `secretsmanager:GetSecretValue` on exactly those two ARNs to the **api** and
  **general** roles only. The parser and executor roles get nothing, and no
  function role may read the RDS-managed master secret. Output
  `application_secret_arns` (ARNs, not values).
- `infra/modules/compute_api`: input `application_secret_arns`; the api and
  general environments gain `DATABASE_URL_SECRET_ARN` and
  `OPENAI_API_KEY_SECRET_ARN`. No database endpoint and no password in any
  environment. `MODEL_PROVIDER` is unchanged (unset on the API, which means
  OpenAI; `openai` on the general worker).
- `infra/modules/database`: alarm `<prefix>-postgres-freeable-memory-low` on
  `FreeableMemory` (`AWS/RDS`, Bytes), statistic Minimum, below the threshold
  for 3 consecutive 300 s periods, `treat_missing_data = missing`, **no alarm
  action and no SNS topic** (console only, like the CPU alarm). The threshold
  is `freeable_memory_alarm_threshold_mib`, a whole number of MiB from 1 to
  1023 with **no default**; the production root passes
  `database_freeable_memory_alarm_threshold_mib`, also without a default.
  ADR-020 keeps the threshold OPEN, so no number is in code or in
  `production.example.tfvars`; the owner sets it in `production.tfvars`.
  Because it has no default, **every plan of the production root now needs
  it**, including a targeted one.
- Checkov (offline, 3.3.20): 334 passed, 0 failed, 53 skipped. New
  suppressions, both on the two secrets: `CKV_AWS_149` (no customer managed
  key: the AWS managed key works for same-account access, a customer managed
  key is required only for cross-account access and has a monthly charge) and
  `CKV2_AWS_57` (no automatic rotation in Stage A: AWS rotation needs a
  rotation function, the OpenAI key cannot be rotated by AWS, and the
  database-url value is a URL string, not the JSON a PostgreSQL rotation
  function expects; rotation is manual, revisit in HARD-001). Passed fell
  from 338 to 334 because Checkov no longer expands the
  `aws_iam_role_policy.function` instances (their policies now depend on the
  secret ARNs): `CKV_AWS_62` and `CKV_AWS_63` run once on that resource
  instead of four times each and still pass, and `CKV2_AWS_40` on it and
  `CKV_AWS_319` on the new alarm were added. No check that ran before fails.

**Network.** The api and general functions are in the egress-compute subnet:
its security group allows TCP 443 to `0.0.0.0/0`, and its route goes through
the NAT instance, so Secrets Manager is reached at its public regional HTTPS
endpoint. No VPC interface endpoint is created or assumed (ADR-018 rejected
one for cost; the only endpoint is the S3 gateway). NAT forwarding for a
client is still unproven (first apply, 2026-10-13).

**Verified on 2026-10-16** (sources below):

| Question | Result |
|---|---|
| `GetSecretValue` | `SecretId` takes the ARN or name; returns `SecretString` or `SecretBinary`; errors `DecryptionFailure`, `InternalServiceError`, `InvalidParameterException`, `InvalidRequestException` (for example scheduled for deletion), `ResourceNotFoundException`, plus the common errors such as `AccessDeniedException`. Requires `secretsmanager:GetSecretValue`, and `kms:Decrypt` only for a customer managed key. |
| Price | AWS Price List `AWSSecretsManager` us-east-1, publication 2026-09-11 (re-read 2026-10-16): 0.40 USD per secret per month and 0.05 USD per 10,000 API requests; the pricing page shows the same and prorates partial months by the hour. |
| Encryption | Default is the AWS managed key `aws/secretsmanager`; "you can't use the AWS managed key (`aws/secretsmanager`) for cross-account access", so a customer managed key is needed only for that. |
| RDS-managed master secret | RDS generates and stores the master password and "rotates the secret every seven days by default". The JSON field names are not listed on the page read (OPEN; the GetSecretValue example shows `username` and `password`). The INFRA-012 migration runner, not the API, will read it. |
| Provider 6.68.0 `aws_secretsmanager_secret` | Arguments include `name`, `description`, `kms_key_id` (default `aws/secretsmanager`) and `recovery_window_in_days` (0, or 7 to 30, default 30); the resource has no value argument, so without `aws_secretsmanager_secret_version` no value is in state. |
| `FreeableMemory` | `AWS/RDS` instance metric, Bytes; for PostgreSQL it reports `MemAvailable` from `/proc/meminfo`. |
| boto3 retries | Legacy mode is the default, with 5 attempts in total; standard mode defaults to 3. |

**Cost.** Two secrets at 0.40 USD each: **+0.80 USD per month**. API calls:
two per cold start of the API or general function at 0.05 USD per 10,000,
for example 1,000 cold starts a month cost 0.01 USD. Against ADR-020's
running total of 21.34 USD (NAT instance and database tier) this makes
**22.14 USD per month plus API calls**, of the 35 USD target. This is not a
total for everything: Lambda, logs, CloudFront, Cognito and transfer are not
included. The alarm is one standard metric alarm; its price was not re-read
here.

### Secret values runbook (owner, local credentials)

Run under the [local-credential apply exception](#local-credential-apply-exception),
in a PowerShell window. The value is read from a prompt, written to a
temporary ASCII file (no byte order mark: the AWS CLI reads `file://` content
in the system locale encoding) and the file is deleted; it never appears on a
command line, in history or in the repository.

1. Create the two containers only (no other change). `production.tfvars` must
   already contain `database_freeable_memory_alarm_threshold_mib`:

   ```powershell
   terraform plan "-var-file=production.tfvars" '-target=module.data_plane.aws_secretsmanager_secret.application' "-out=tfplan"
   ```

   Expect **2 to add** (the two `aws_secretsmanager_secret.application`
   instances), 0 to change, 0 to destroy. Stop if anything else appears. Then
   `terraform apply tfplan`.

2. Set the OpenAI key. The `database-url` value is **not** set by hand: the
   INFRA-012 runner writes it (`create_app_user`, migration runbook step d).

   ```powershell
   $Region = "us-east-1"
   $SecretId = "ai-qa-copilot-production/openai-api-key"
   $Secure = Read-Host -AsSecureString "Value for $SecretId"
   $File = Join-Path $env:TEMP ("secret-" + [guid]::NewGuid().ToString() + ".txt")
   try {
       $null = [System.IO.File]::WriteAllText($File, [System.Net.NetworkCredential]::new("", $Secure).Password, [System.Text.Encoding]::ASCII)
       aws secretsmanager put-secret-value --region $Region --secret-id $SecretId --secret-string "file://$File" --query "VersionId" --output text
   } finally {
       Remove-Item -LiteralPath $File -Force -ErrorAction SilentlyContinue
       Remove-Variable Secure
   }
   ```

   The query prints only the new version ID, not the ARN. For reference, the
   runner writes `database-url` in the form
   `postgresql+psycopg://<application user>:<password>@<endpoint>:5432/ai_qa_copilot?sslmode=verify-full&sslrootcert=<bundle path>`
   since Stage B (the value written on 2026-10-17 had `sslmode=require`; it
   was rewritten with `create_app_user` and `rotate` on 2026-10-19).

3. Check that a value exists without printing it:

   ```powershell
   aws secretsmanager describe-secret --region $Region --secret-id $SecretId --query "length(VersionIdsToStages)" --output text
   ```

**Plan expectations (in words; no plan was run).**

- Targeted step 1 above: 2 secrets to add.
- A plan of `module.database`: 1 alarm to add.
- The two role policies (`api`, `general`) change in place when the data plane
  is next applied, which happens with the compute apply (targeting
  `module.data_plane` pulls in CloudFront, see the database runbook).
- The compute apply creates the functions with the two ARN variables; the
  API and general functions fail closed at cold start until both values are
  set.

**Stage B (implemented 2026-10-19, applied and run by the owner the same
day, not Accepted):** the parser
credential (ADR-018 fallback, ADR-021) and the RDS CA bundle with
`sslmode=verify-full`; see the Stage B section. Parameter-group tuning
remains open.

Sources (read 2026-10-16):
<https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html>;
<https://aws.amazon.com/secrets-manager/pricing/>;
<https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSSecretsManager/current/us-east-1/index.json>;
<https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html>;
<https://docs.aws.amazon.com/secretsmanager/latest/userguide/auth-and-access_examples_cross.html>;
<https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-secrets-manager.html>;
<https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v6.68.0/website/docs/r/secretsmanager_secret.html.markdown>;
<https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html>;
<https://docs.aws.amazon.com/boto3/latest/guide/retries.html>;
<https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-parameters-file.html>.

## Lambda container images (INFRA-009, 2026-10-16)

**Pushed 2026-10-16, nothing deployed.** The owner built the four images
from `main` at `4fdbfc2` and pushed them to ECR (see
[Push record, 2026-10-16](#push-record-2026-10-16)). No Lambda function
exists yet. INFRA-009 is not Accepted.

**Files:**

- `apps/api/Dockerfile.lambda`: one multi-stage Dockerfile. The base is
  `public.ecr.aws/lambda/python:3.13-arm64` pinned by digest (the
  single-architecture arm64 manifest of the 3.13 tag, Amazon Linux 2023).
  The `dependencies` stage installs `uv==0.11.16`, runs `uv export --locked
  --no-dev --no-emit-workspace` and installs the result with `pip
  --require-hashes --only-binary=:all: --no-deps` (no compilation). The
  `runtime` stage copies those packages and `apps/api/src/ai_qa_copilot_api`
  into `${LAMBDA_TASK_ROOT}`. Four targets, `api`, `parser`, `general` and
  `executor`, differ only in `CMD`:

  | Target | Handler (`CMD`) |
  |---|---|
  | `api` | `ai_qa_copilot_api.lambda_api.handler` |
  | `parser` | `ai_qa_copilot_api.lambda_workers.parser_handler` |
  | `general` | `ai_qa_copilot_api.lambda_workers.general_handler` |
  | `executor` | `ai_qa_copilot_api.lambda_workers.executor_handler` |

  One image per function class, each pushed to its own ECR repository, as
  `compute_api` expects (`image_uris` with the keys `api`, `parser`,
  `general`, `executor`). No `USER` is set: Lambda runs the function as its
  own least-privileged default user. No secret, `.env`, credential, AWS
  configuration, database setting or CA bundle is in the image.
- `apps/api/Dockerfile.lambda.dockerignore`: a Dockerfile-specific allowlist
  (only `pyproject.toml`, `uv.lock`, `apps/api/pyproject.toml` and the
  application package; `.env` files, `.git`, tests, docs, infra,
  `node_modules` and `HANDOFF*.md` are excluded). Because it is specific to
  this Dockerfile, the parser-worker Compose build and
  `apps/api/Dockerfile.parser-worker` are unchanged.
- `scripts/build_lambda_images.py`: builds the selected targets (default
  all four) with `docker buildx build --platform linux/arm64
  --provenance=false --sbom=false --load`, tags them
  `ai-qa-copilot-lambda/<function>:<commit SHA>`, refuses to build when the
  build inputs differ from the commit, and prints each local image ID, size
  and platform. It never pushes and makes no AWS call.
- `apps/api/tests/test_lambda_images.py`: Docker-free contract tests.

**Parser image.** The parser image has the same contents as the others. It
gets no network from the image: its isolation is the parser subnet with no
route except the S3 gateway endpoint (ADR-017) and the ADR-009/ADR-018
runtime check in `parser_worker.py`, which is unchanged.

**RDS CA bundle (INFRA-008 Stage B, 2026-10-19).** Now copied into all five
targets at `${LAMBDA_TASK_ROOT}/certs/rds-global-bundle.pem`, from the
repository with its sha256 asserted by a test; see the Stage B section.

**Migrations are not in the images (INFRA-012).** The ignore-file allowlist
and the `COPY` lines include only `apps/api/src/ai_qa_copilot_api`. The
Alembic configuration is `apps/api/alembic.ini` (`script_location =
%(here)s/alembic`) and the migration environment and revisions are under
`apps/api/alembic/` (`env.py`, `script.py.mako`, `versions/`), outside that
package; `env.py` imports `ai_qa_copilot_api.migration_config`, which is in
the image. `alembic==1.19.0` is only in the root `dev` dependency group, so
it is not in the `uv export --no-dev` set the images install. A migration
image built from this Dockerfile (INFRA-012) must therefore add Alembic to
its installed dependencies and add `apps/api/alembic.ini` and
`apps/api/alembic/**` to the allowlist and its `COPY` lines, preferably in a
separate target so the four function images stay unchanged.

**Verified on 2026-10-16** (sources below):

| Question | Result |
|---|---|
| Base image and tags | `public.ecr.aws/lambda/python`, tag `3.13`, Amazon Linux 2023, deprecation Jun 30, 2029 (block create Jul 31, 2029; block update Aug 31, 2029). The `3.13` tag is a manifest list with `linux/arm64/v8` and `linux/amd64`; `3.13-arm64` is the single arm64 manifest (registry read with `docker buildx imagetools inspect`). |
| Handler convention | Copy code and dependencies to `${LAMBDA_TASK_ROOT}` and set `CMD` to the handler. |
| `boto3` | The docs say the Python runtime includes the SDK; the smoke build printed `base image boto3: present`, which answers the presence part of the ADR-018 open item. **Precedence verified 2026-10-16 (owner):** `python -c` in the pushed parser image printed `1.43.113` from `/var/task/boto3/__init__.py`, so the locked copy in `${LAMBDA_TASK_ROOT}` is the one that loads. |
| Image format | Docker image manifest V2 schema 2 or OCI v1.0.0 and later; the image must target one architecture (no multi-architecture images); `--provenance=false` is required; maximum 10 GB uncompressed. |
| User and filesystem | Lambda defines a least-privileged default user, so no `USER` is needed; the image must run on a read-only filesystem with a writable `/tmp`. |
| arm64 on a Windows host | Docker Desktop builds other platforms under QEMU emulation with no configuration; the Docker docs say emulation "can be much slower than native builds". |
| ECR tags | With tag immutability, pushing an existing tag returns `ImageTagAlreadyExistsException`. |
| Digest | Lambda resolves an image tag to a digest when the function is created or updated; `compute_api` is given `@sha256:` URIs directly. |
| aarch64 wheels | Every compiled runtime package in `uv.lock` has an aarch64 wheel for CPython 3.13 or abi3: `cffi 2.1.1` (manylinux 2.17), `cryptography 50.0.0` (abi3, manylinux 2.17/2.28/2.34), `greenlet 3.5.4` (manylinux 2.28), `psycopg-binary 3.3.4` (manylinux 2.28), `pydantic-core 2.46.4` (manylinux 2.17), `sqlalchemy 2.0.51` (manylinux 2.17/2.28). The rest are pure Python. The smoke build installed all of them with `--only-binary=:all:`. |

**Smoke build (parser target only, 2026-10-16).** Docker Desktop 29.8.1 on
Windows (amd64 engine, QEMU for arm64), in a temporary `docker-container`
builder with no cache:

- wall time 207 s, of which the locked dependency install took about 110 s
  under emulation;
- image `linux/arm64`, 8 layers; `docker image inspect` reported a `Size` of
  243,606,244 bytes for this build; `CMD` is the parser handler; no `User`
  is set. **Correction (2026-10-16):** this figure was earlier called
  "uncompressed"; that label is not supported. See the size figures in
  the push record, whose relation to each other is unverified;
- the image, the temporary builder (with its cache) and the BuildKit image
  it pulled were removed afterwards; no container was run.

The smoke build itself started no container and pushed nothing; the
owner's build, push, emulator start and scans are in the push record.

### Image build runbook (owner)

From the repository root in PowerShell, on a clean commit:

```powershell
py scripts/build_lambda_images.py
```

It builds the four images (expect several minutes each under emulation) and
prints `ai-qa-copilot-lambda/<function>:<SHA>` with each local image ID and
size. Record the sizes and the SHA: the push must run from this same commit,
because the tag is the SHA. The local image ID is **not** the ECR digest.

Optional local start under the runtime interface emulator (part of the
INFRA-009 acceptance, not run here): the AWS base image includes it.

```powershell
docker run --rm --platform linux/arm64 -p 9000:8080 "ai-qa-copilot-lambda/api:<SHA>"
```

To check which `boto3` copy is imported (done for the parser image on
2026-10-16: 1.43.113 from `/var/task`):

```powershell
docker run --rm --platform linux/arm64 --entrypoint python "ai-qa-copilot-lambda/api:<SHA>" -c "import boto3; print(boto3.__version__, boto3.__file__)"
```

Then post `{}` to `http://localhost:9000/2015-03-31/functions/function/invocations`
and stop the container. Without a database or the production settings the
handlers are expected to fail at composition; the check is that the runtime
starts and loads the handler. On 2026-10-16 the parser image started and an
empty event returned `{"batchItemFailures": []}`; an empty event has no
records, so the parser's root, role and network check was never reached.
A run that reaches it needs `--user 10001:10001` and the parser's role and
network variables (OPEN until tried).

### Image push runbook (owner, local credentials)

Run under the [local-credential apply exception](#local-credential-apply-exception).
The ECR repositories exist since the 2026-10-13 apply
(`ai-qa-copilot-production-<function>`, tags immutable, scan on push). Keep
the account ID in private notes, not in the repository. Push from the same
checkout and commit that was built: `$Sha` below is `HEAD`, and `docker tag`
fails if no local image carries that SHA, which means the build and the push
commits differ.

```powershell
$Region = "us-east-1"
$Registry = "<private ECR registry host for us-east-1, from the owner's private notes>"
$Sha = git rev-parse HEAD
aws ecr get-login-password --region $Region | docker login --username AWS --password-stdin $Registry
foreach ($Function in "api", "parser", "general", "executor") {
    $Repository = "ai-qa-copilot-production-$Function"
    docker tag "ai-qa-copilot-lambda/${Function}:${Sha}" "${Registry}/${Repository}:${Sha}"
    docker push "${Registry}/${Repository}:${Sha}"
    aws ecr describe-images --region $Region --repository-name $Repository --image-ids "imageTag=$Sha" --query "imageDetails[0].[imageDigest,imageManifestMediaType,imageSizeInBytes]" --output text
}
docker logout $Registry
```

- The password goes from `get-login-password` to `docker login` through the
  pipe only; do not echo it or paste it. The registry login token is valid
  for 12 hours; `docker logout` removes it from the local credential store.
- Read the scan result per repository after the push. A single
  `describe-image-scan-findings` call with a combined `--query` failed on
  2026-10-16, so query the status and the counts separately:

  ```powershell
  aws ecr describe-image-scan-findings --region $Region --repository-name $Repository --image-id "imageTag=$Sha" --query "imageScanStatus.status" --output text
  aws ecr describe-image-scan-findings --region $Region --repository-name $Repository --image-id "imageTag=$Sha" --query "imageScanFindings.findingSeverityCounts" --output json
  ```

- **Fallback if `docker login` fails on Windows** with "error saving
  credentials ... The stub received bad data" from the Docker Desktop
  credential helper (seen 2026-10-16 and again 2026-10-22; cause unconfirmed;
  the `ecr-login` helper route did not work in the 2026-10-16 attempt). In a new PowerShell window
  only:
  1. Copy `%USERPROFILE%\.docker\config.json` into a new temporary folder
     and remove its `credsStore` and `credHelpers` entries; also copy the
     `%USERPROFILE%\.docker\contexts` folder into it, so `docker` can still
     reach Docker Desktop (needed on 2026-10-22); set `$env:DOCKER_CONFIG` to
     that folder.
  2. Copy `docker.exe` to a second temporary folder, put that folder first
     in `$env:PATH` and remove the Docker Desktop `resources\bin` directory
     from `$env:PATH` for this window, so no credential helper is found.
  3. Run `docker login` (as above), the push loop, then
     `docker logout $Registry`.
  4. Delete both temporary folders and close the window.

  **Warning:** without a credential helper Docker writes the registry token
  **unencrypted** into the temporary `config.json`; it stays there until
  `docker logout` and the folder deletion. Do not skip step 4, and do not
  use a folder inside the repository.
- Expect `imageManifestMediaType` to be a single image manifest (Docker V2
  schema 2 or OCI), not a manifest list or index; stop if it is a list.
- Pushing the same SHA again fails with `ImageTagAlreadyExistsException`
  (immutable tags). Rebuild from a new commit instead. The lifecycle policy
  keeps the 5 most recent images per repository.
- **OPEN:** that lifecycle rule counts pushes, not deployments, so after
  more than five newer pushes it could expire the digest a deployed function
  still uses. The Lambda guide (images-create, read 2026-10-16) says that if
  the image no longer exists on Amazon ECR, "the function enters the
  `Failed` state"
  (<https://docs.aws.amazon.com/lambda/latest/dg/images-create.html>). Not
  observed here; until it is, do not push more than five images per
  repository without deploying one of them, or revisit the rule.
- Put the digests into `production.tfvars` (ignored by Git) as
  `<registry>/ai-qa-copilot-production-<function>@sha256:<digest>` for the
  four `image_uris` keys. When the compute apply is planned, the four
  `image_uris` use the digests in the push record below. The compute apply
  waits for INFRA-008 and the CloudFront decision.

### Push record, 2026-10-16

Owner-observed facts; the account ID and registry host are kept in the
owner's private notes.

**Build.** From `main` at commit `4fdbfc2` with
`scripts/build_lambda_images.py` on Docker Desktop (amd64 engine, QEMU).
The parser build took 130 s with a 1.35 MB build context; the other three
targets reused the cached layers.

**Push.** To the four immutable ECR repositories, tag = the commit SHA.
Each is a single OCI image manifest
(`application/vnd.oci.image.manifest.v1+json`), not an index. Each ECR
digest equals the local manifest digest from the build.

| Function | ECR digest | ECR size (bytes) |
|---|---|---|
| `api` | `sha256:1929cb044e1d5b2ac20225eba3d33b3bc99f42104f4baca611241aaf08aff3c8` | 243,604,258 |
| `parser` | `sha256:e3d35d59be455f2b391e1e411a94b569a52eb6cb2ee70351df1813015925dadd` | 243,604,280 |
| `general` | `sha256:220a3de9654d7ed23ce6cec998b907c6c7a4aba22a9973d023cc006528f6b34f` | 243,604,282 |
| `executor` | `sha256:d441ceb2ad1e3083a0698b8068e182bdf67a0fe4c38afdd4df3adcb547a486e3` | 243,604,284 |

**Size figures.** The parser image inspected at 243,606,100 bytes locally;
ECR reports the sizes above (about 243.6 MB); after containers had run,
`docker image ls` showed about 996 MB disk usage and 244 MB content size.
The relation between these figures is **unverified**; none of them is
labelled compressed or uncompressed here.

**`boto3`.** `python -c` in the parser image printed `1.43.113` from
`/var/task/boto3/__init__.py`: the locked copy loads, not the base copy.

**Runtime interface emulator.** The parser image started and a POST of `{}`
returned `200 {"batchItemFailures": []}`. Limit: an empty event has no
records, so the handler never reached the parser's root, role and network
check, the database or S3; this shows the handler loads, not that the
parser works. The `api`, `general` and `executor` handlers were checked
only by importing their modules inside their images (api ok, workers ok),
not through the emulator.

**ECR scan on push.** All four scans `COMPLETE` with identical counts, as
expected for shared layers: HIGH 12, MEDIUM 20, LOW 5, UNDEFINED 1. Every
row listed for the parser is an Amazon Linux 2023 OS package (`curl-minimal`,
`libcurl-minimal`, `openssl-fips-provider-latest`, `openssl-snapsafe-libs`,
`pcre2`, `pcre2-syntax`, `rpm`, `rpm-libs`, `libxml2`, `krb5-libs`); no
Python package appears. Not triaged beyond that: exploitability is not
assessed and fixed versions are not checked. The scan type is not
confirmed; it appears to cover OS packages only, so it says nothing about
the Python dependencies (CI `pip-audit` covers the lock). Remediation path:
refresh the base digest when AWS publishes a newer base (runbook above).
On 2026-10-16 the `3.13-arm64` tag still resolved to the pinned digest, so
the findings wait on AWS; whether a newer base will fix them is
**unverified** and is not claimed.

**Release gates (context, not a verdict).** The INFRA-009 acceptance sets no
scan-findings threshold. [THREAT_MODEL](THREAT_MODEL.md) SG-07 requires zero
unresolved Critical or High container findings and a documented disposition
for Medium findings, and HARD-001 says unresolved critical or high findings
block release; the 12 HIGH findings above are unresolved.

**Unchanged.** The images still contain no Alembic and no migrations
(INFRA-012 must add them, see above). Nothing is deployed: no Lambda
function, HTTP API or event source mapping exists.

### Refresh the base image digest

The base image is pinned by digest, so it gets **no automatic patches**: AWS
updates the `3.13-arm64` tag, but this Dockerfile keeps the old image until
the pin is changed. The base is supported until its deprecation on
Jun 30, 2029 (cited above). To take a newer base:

1. Read the current digest (an anonymous registry read, no AWS account):

   ```powershell
   docker buildx imagetools inspect public.ecr.aws/lambda/python:3.13-arm64
   ```

2. Replace the `sha256:` value in the `ARG LAMBDA_PYTHON_BASE=` line of
   `apps/api/Dockerfile.lambda`, run `py scripts/tasks.py ci`, and commit.
3. Build from that new commit (`py scripts/build_lambda_images.py`) and push
   with the push runbook; the new SHA gives new tags, so immutability is not
   an issue. Then update the `image_uris` digests and apply.

**Recurring check:** re-read the `3.13-arm64` digest weekly, and before any
compute apply, with step 1. When it differs from the pinned digest, refresh
with steps 2 and 3 and read the new scan results. On 2026-10-16 the tag
still resolved to the pinned digest
`sha256:beebf5d3bf90deef2a7620801edc811b7922163023358c8471fc4d92409e873f`,
so there was no newer base to refresh to.

**2026-10-22: a refresh is required.** The owner's anonymous registry read
(step 1; not re-checked here) showed the `3.13-arm64` tag resolving to
`sha256:02f57ee32abc4b34f77d30b9f00555d37eaa2fd6b8b10c2d3e6b79542255ac06`, no longer the pinned
`sha256:beebf5d3bf90deef2a7620801edc811b7922163023358c8471fc4d92409e873f`.
Step 2 is done on branch `build/base-refresh-rebuild-prep`: only the `sha256:` value of the
`ARG LAMBDA_PYTHON_BASE=` line changed. **Refresh done 2026-10-22:** merged
in PR #221, then all five images were built from that commit, pushed and the
four functions applied. The ECR scan on push reports HIGH 12, MEDIUM 20, LOW
5, UNDEFINED 1 for each image, identical counts to the `109a4e0` images (the
finding names were not compared); SG-07 item 2 stays open. Step 3 (build, push, apply) is the
owner's; see
[Combined five-image rebuild, 2026-10-22](#combined-five-image-rebuild-2026-10-22).

**2026-11-07: a newer base exists.** The owner's anonymous registry read on
2026-11-07 (step 1; not re-checked here) showed the `3.13-arm64` tag resolving
to `sha256:d2f137e6fe7085cf5ee22c4b618c2f34d05860a4587e44f1be8076dfc0ed8af4`
(media type `application/vnd.docker.distribution.manifest.v2+json`), no longer
the pinned
`sha256:02f57ee32abc4b34f77d30b9f00555d37eaa2fd6b8b10c2d3e6b79542255ac06`
(refreshed 2026-10-22). Step 2 is done on branch `build/base-refresh-2026-11-07`:
only the `sha256:` value of the `ARG LAMBDA_PYTHON_BASE=` line changed. The new
base is **NOT yet built, scanned or verified**, and nothing here shows that it
fixes any finding. Step 3 (build, push, apply) is the owner's; then compare the
ECR scan findings by CVE name with the six HIGH CVEs in
[SG-07 item 2 triage, 2026-10-22](#sg-07-item-2-triage-2026-10-22).

**2026-11-09: a newer base exists.** The owner's anonymous registry read on
2026-11-09 (step 1, `docker buildx imagetools inspect`; not re-checked here)
showed the `3.13-arm64` tag resolving to
`sha256:00632c00347477dd4dfa5c9813ee4d774208d1afd37b9e1b674412d904cf0ae0`, no
longer the pinned
`sha256:d2f137e6fe7085cf5ee22c4b618c2f34d05860a4587e44f1be8076dfc0ed8af4`
(refreshed 2026-11-07). Step 2 is done on branch `build/base-refresh-2026-11-09`:
only the `sha256:` value of the `ARG LAMBDA_PYTHON_BASE=` line and the refresh
date in the header comment changed. The new base is **NOT yet built, scanned or
verified**, and nothing here shows that it fixes any finding. Step 3 (build,
push, apply) is the owner's; then compare the ECR scan findings by CVE name with
the two MEDIUM findings recorded in SG-07 item 2 (2026-11-09 update).

**2026-11-13: a newer base exists.** The owner's anonymous registry read on
2026-11-13 (step 1, `docker buildx imagetools inspect`; not re-checked here)
showed the `3.13-arm64` tag resolving to
`sha256:add56ac7b4071495622c9ebb91b8aea424da9d9c762541ff0e5d48b56f78a3e3`, no
longer the pinned
`sha256:00632c00347477dd4dfa5c9813ee4d774208d1afd37b9e1b674412d904cf0ae0`
(refreshed 2026-11-09). Step 2 is done on branch `build/base-refresh-2026-11-13`:
only the `sha256:` value of the `ARG LAMBDA_PYTHON_BASE=` line and the refresh
date in the header comment changed. The new base is **NOT yet built, scanned or
verified**, and nothing here shows that it fixes any finding. Step 3 (build,
push, apply) is the owner's; then compare the ECR scan findings by CVE name with
CVE-2026-76781 (`libxml2`) and CVE-2026-114406 (`ca-certificates`) in SG-07
item 2 (2026-11-13 update).

**2026-11-13, after the build and scan (owner-run; not re-checked here): pin
reverted.** The `add56ac7…` pin was merged (PR #263), and the owner built all
five images from `main` at `150f00f5b8f14f65197b3999a241f38d7cd5e297`, pushed
them and read the scans (results in SG-07 item 2, 2026-11-13 scan update). The
`add56ac7…` base scanned worse: it adds HIGH findings and gives no improvement
over what runs. On branch `build/revert-base-pin-2026-11-13` the
`ARG LAMBDA_PYTHON_BASE=` line is set back to
`sha256:00632c00347477dd4dfa5c9813ee4d774208d1afd37b9e1b674412d904cf0ae0`, the
base of the 2026-11-09 pin. The header comment already read "last refreshed
2026-11-13" and is unchanged. Nothing was deployed from the `add56ac7…` images.
The weekly check continues on Mondays: 2026-11-16, 2026-11-23 and 2026-11-30.

**2026-11-16: a newer base exists.** The owner's anonymous registry read on
2026-11-16 (step 1, `docker buildx imagetools inspect`; not re-checked here)
showed the `3.13-arm64` tag resolving to
`sha256:ed82e3ff76ac50d41a208a7f940f2cf12249d2de119ff0fd92baa4c07058350c`, no
longer the pinned
`sha256:00632c00347477dd4dfa5c9813ee4d774208d1afd37b9e1b674412d904cf0ae0`
(the 2026-11-09 base, restored by the 2026-11-13 revert). It is also not the
rejected `add56ac7…` base, so this is the third digest since 2026-11-09. Step 2
is done on branch `build/base-refresh-2026-11-16`: only the `sha256:` value of
the `ARG LAMBDA_PYTHON_BASE=` line and the refresh date in the header comment
changed. The new base is **NOT yet built, scanned or verified**, and nothing
here shows that it fixes any finding. Step 3 (build, push, scan) is the
owner's; then compare the ECR scan findings by CVE name as SG-07 item 2
(2026-11-16 update) describes.

**2026-11-18, after the build and scan (owner-run, 2026-11-16 to 2026-11-18;
not re-checked here): pin reverted.** The `ed82e3ff…` pin was merged (PR #268),
and the owner built all five images from `main` at
`7b42671ba57c16ce3914c45192bcc86df926d36d` (which also includes `next` 16.4.5),
pushed them and read the scans (results in SG-07 item 2, 2026-11-16 scan
update). The `ed82e3ff…` base scanned like the rejected `add56ac7…` base: the
same HIGH `rpm` findings and the same `sqlite-libs` findings, and nothing
better than what runs. On branch `build/revert-base-pin-2026-11-18` the
`ARG LAMBDA_PYTHON_BASE=` line is set back to
`sha256:00632c00347477dd4dfa5c9813ee4d774208d1afd37b9e1b674412d904cf0ae0`, the
base of the 2026-11-09 pin, and the header comment reads "last refreshed
2026-11-18". Nothing was deployed from the `ed82e3ff…` images. The weekly check
continues on Mondays, 2026-11-23 and 2026-11-30; only a fourth digest, neither
`add56ac7…` nor `ed82e3ff…`, is worth building. **ECR push rule (owner
check of the `api` repository, 2026-11-18):** the repository holds five
images, from 2026-10-22, 2026-11-07 (deployed), 2026-11-09, 2026-11-13 and
2026-11-16; the 2026-10-19 set was pruned. ECR keeps five, so one more push
would prune the 2026-10-22 image and the next would prune the deployed
2026-11-07 image. No further push unless a deploy replaces the running set.

**2026-11-25: a fourth base exists.** The 2026-11-23 weekly check was missed;
the owner's anonymous registry read on 2026-11-25 (step 1,
`docker buildx imagetools inspect`; not re-checked here) is the next one. It
showed the `3.13-arm64` tag resolving to
`sha256:50ce57123df27aa4eee37bea58b85707833ae16fdcd0a75d9641375d6b96ad52`, no
longer the pinned
`sha256:00632c00347477dd4dfa5c9813ee4d774208d1afd37b9e1b674412d904cf0ae0`
(the 2026-11-09 base, restored by the 2026-11-18 revert), and neither of the
rejected `add56ac7…` and `ed82e3ff…` bases. Step 2 is done on branch
`build/base-refresh-2026-11-25`: only the `sha256:` value of the
`ARG LAMBDA_PYTHON_BASE=` line and the refresh date in the header comment
changed. The new base is **NOT yet built, scanned or verified**, and nothing
here shows that it fixes any finding. Step 3 (build, push, scan) is the
owner's, with **one push only** (see the ECR push rule above); then compare
the findings by CVE name as SG-07 item 2 (2026-11-25 update) describes.

**2026-11-27, after the build and scan (owner-run, 2026-11-25 to 2026-11-27;
not re-checked here): pin reverted.** The `50ce5712…` pin was merged (PR #285),
and the owner built all five images from `main` at
`0f9e22580fe4874ef578dfc8e9ed44feecd5faab`, pushed them once and read the scans
(results in SG-07 item 2, 2026-11-25 to 2026-11-27 update). Compared by CVE
name, the `50ce5712…` base scanned like the rejected `add56ac7…` and
`ed82e3ff…` bases: CVE-2026-76781 and CVE-2026-114406 are gone, but HIGH
CVE-2026-95520 and CVE-2026-95521 (`rpm`, `rpm-libs`) and the `sqlite-libs`
findings are present, three bases in a row. On branch
`build/revert-base-pin-2026-11-27` the `ARG LAMBDA_PYTHON_BASE=` line is set
back to
`sha256:00632c00347477dd4dfa5c9813ee4d774208d1afd37b9e1b674412d904cf0ae0`, the
base of the 2026-11-09 pin, and the header comment reads "last refreshed
2026-11-27". Nothing was deployed from the `50ce5712…` images. The weekly
check continues on 2026-11-30, 2026-12-07 and 2026-12-14 (owner decision,
2026-11-27); only a fifth digest, not `00632c00…`, `add56ac7…`, `ed82e3ff…` or
`50ce5712…`, is worth building. **ECR (owner check of the `api` repository
only, 2026-11-27):** six images, from 2026-10-22, 2026-11-07 (deployed),
2026-11-09, 2026-11-13, 2026-11-16 and 2026-11-27; the lifecycle rule had not
yet pruned. The one-push rule of 2026-11-25 is used up: **no further push**,
because the next one would remove the deployed 2026-11-07 image and with it
the rollback target.

*(Pointer, 2026-11-29: the risk acceptance in SG-07 item 2 now runs to
2027-01-15 (owner decision), and the weekly checks continue. Before any push,
see HARD-005 deliverable (a) in `docs/BACKLOG.md` and the 2026-11-29 entry in
`docs/PROJECT_STATUS.md`. Details:
[SG-07 disposition register](#sg-07-disposition-register), item 2.)*
*(Update, 2026-11-29: HARD-005 (a) is applied, and the no-push rule is lifted
for the four function repositories, `api`, `parser`, `general` and
`executor`. It stays in force for `migrate`. Any deploy of new images to a
deployed function still requires a HARD-002 rerun before the 2026-12-06
freeze (HARD-002 rerun rule of 2026-11-25; SG-07 item 2). See [ECR retention apply, 2026-11-29 (HARD-005 a)](#ecr-retention-apply-2026-11-29-hard-005-a).)*

**2026-11-30: no new base (owner-run, anonymous registry read; not re-checked
here).** The `3.13-arm64` tag resolves to `sha256:50ce5712…`, the base already
rejected on 2026-11-27 (HIGH `rpm` findings). No build was made. The pinned
base remains `00632c00…`. Next checks: 2026-12-07 and 2026-12-14.

No Terraform change was needed: `image_uris` already takes one URI per
function and checks the four keys. A validation that rejects the all-zero
example digest is a possible follow-up; it was not added.

Sources (read 2026-10-16):
<https://docs.aws.amazon.com/lambda/latest/dg/python-image.html>;
<https://docs.aws.amazon.com/lambda/latest/dg/images-create.html>;
<https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html>;
<https://docs.aws.amazon.com/lambda/latest/dg/lambda-python.html>;
<https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html>;
<https://docs.docker.com/build/building/multi-platform/>;
<https://docs.docker.com/build/concepts/context/>;
<https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html>;
<https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html>;
wheel files from `uv.lock` (PyPI URLs recorded at lock time).

## First database apply, 2026-10-16

The owner applied the database from a workstation under the
[local-credential apply exception](#local-credential-apply-exception), in
us-east-1. Facts only; account IDs, endpoints, resource IDs, ARNs and IP
addresses are not recorded here.

**What was applied:** a targeted plan showed 14 to add; the apply completed
with 14 added. The instance is `available`: engine 17.10, us-east-1a, not
publicly accessible, Single-AZ, storage encrypted, IAM database
authentication enabled.

**Targets.** The first targeted plan used the earlier target list, which
included `module.data_plane`; through its CloudFront distribution input that
pulled in CloudFront and the bucket policies. The runbook step now targets
`module.network` and `module.database` only.

**Plan afterwards.** An untargeted plan showed 22 to add (the compute stage,
not applied), 1 to change and 0 to destroy. The change was the parameter
group: state holds `rds.force_ssl` value `1` with `apply_method`
`pending-reboot`, while the configuration used the provider default
`immediate`, so every plan showed an in-place update. Fixed by setting
`apply_method = "pending-reboot"` on that parameter. The earlier drift
from the 2026-10-13 apply (bucket `Purpose` tags, NAT `source_dest_check`)
did not appear.

Parameter facts behind the fix: provider 6.68.0 defaults `apply_method` to
`immediate`, and its docs say "AWS does not allow changing the
`apply_method` of a default parameter (or an existing parameter) without
also modifying its `value`", recommending to align `apply_method` with what
AWS reports. AWS lists `rds.force_ssl` as Dynamic, and the
ModifyDBParameterGroup reference says "You can use the `pending-reboot` value
for both dynamic and static parameters." The group was attached when the
instance was created with this value, so no reboot is pending.

**First memory readings** (CloudWatch, converted to MiB as bytes /
1,048,576; no application connections to the instance):

| Metric | Reading |
|---|---|
| `FreeableMemory` | About 223 MiB right after creation; about 65 to 70 MiB at idle after the first 15 minutes |
| `SwapUsage` | About 129 to 138 MiB, rising slowly |

These are first readings, not a verdict. The ADR-020 `FreeableMemory`
threshold stays **OPEN**; INFRA-008 repeats the readings after a day and
under a connection load before applying the decision rule.

**Not proven:** connectivity from the functions (no compute applied), the
INFRA-012 migration including `CREATE EXTENSION vector`, IAM database
authentication in use, and a backup restore. INFRA-003 is not Accepted.

Sources (read 2026-10-16):
<https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v6.68.0/website/docs/r/db_parameter_group.html.markdown>;
<https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Appendix.PostgreSQL.CommonDBATasks.Parameters.html>;
<https://docs.aws.amazon.com/AmazonRDS/latest/APIReference/API_ModifyDBParameterGroup.html>.

## First apply, 2026-10-13

The owner ran the first applies from a workstation with their own credentials
under the [local-credential apply exception](#local-credential-apply-exception),
in us-east-1. Facts only; account and resource identifiers are not recorded here.

**What was applied:**

- `infra/bootstrap`: applied, 7 resources created (the state bucket and its
  controls).
- `infra/environments/production`: a targeted apply of `naming`,
  `github_oidc_plan_role`, `network`, `nat_instance` and `data_plane` created
  63 resources.
- `compute_api` was **not** applied (no Lambda functions, HTTP API, CloudFront
  distribution, demo bucket policy or Cognito user pool exist).
  **Correction (2026-10-19):** the CloudFront origin access control in
  `compute_api` **was** created on 2026-10-13 (owner-observed); see the
  `demo_cdn_enabled` section.

**What failed or drifted:**

1. Both `data_plane` buckets (`data` and `demo`) failed with `InvalidTag: The
   TagValue you have provided is invalid`. Their `Purpose` tag values contained
   parentheses and commas. S3 tag values may contain only Unicode letters,
   digits, white space and `_ . : / = + @ -` (S3 User Guide, read 2026-10-13).
   The other tags that reach the buckets through `default_tags` (`Project`,
   `Environment`, `ManagedBy`, `Repository` = `AdderlyMH/ai-qa-copilot`) use
   only allowed characters. Fixed by rewriting the two `Purpose` values and
   moving the document references to a comment. The buckets are created by the
   next apply.
2. A drift plan proposed `source_dest_check` `false -> true` on
   `module.nat_instance.aws_instance.nat`. The NAT network interface has
   `source_dest_check = false` (verified live). In AWS provider 6.68.0 the
   instance argument defaults to `true`, is declared as conflicting with
   `primary_network_interface`, and its diff is suppressed only when the
   deprecated `network_interface` block is used; the instance read sets it from
   the instance (`false`). Applying that plan would have re-enabled the check
   and broken NAT forwarding. Fixed by adding `source_dest_check` to the
   instance's `ignore_changes`; the persistent interface keeps owning the
   setting. `terraform validate` also accepts an explicit
   `source_dest_check = false` next to `primary_network_interface`, but the
   provider schema declares the two as conflicting, so that form was not used.

**Live checks done after the apply:**

- NAT instance running; system and instance status checks both ok.
- The instance is online in Systems Manager (Session Manager reachable).
- The NAT network interface reports `SourceDestCheck` false.
- The production root outputs are present.

**Not proven:**

- NAT forwarding for other hosts: there is no client in the egress-compute
  subnet yet, so no packet has been forwarded through the instance.
- CloudFront and the demo bucket policy: not applied (`compute_api`).
- `compute_api` as a whole: not applied, so nothing about the Lambda functions,
  HTTP API, Cognito or the guest demo is verified.
- The two buckets: not yet created; the fix is verified only by `fmt`,
  `validate` and the Checkov scan, not by an apply. *(Updated 2026-10-22:
  the buckets exist: later entries apply their bucket policies and use the
  data bucket for uploads. No entry records the date they were created.)*

**Lessons:**

- S3 tag characters are validated only by the S3 API: `terraform validate` and
  Checkov accepted the invalid values, and the error appeared at apply time.
- When an instance uses `primary_network_interface`, the instance's
  `source_dest_check` must agree with the network interface or be ignored;
  otherwise the default `true` silently fights the interface setting.

Sources (read 2026-10-13):
<https://docs.aws.amazon.com/AmazonS3/latest/userguide/tagging.html>;
<https://docs.aws.amazon.com/tag-editor/latest/userguide/best-practices-and-strats.html>
("Allowed characters can vary by AWS service");
<https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v6.68.0/website/docs/r/instance.html.markdown>;
<https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v6.68.0/internal/service/ec2/ec2_instance.go>.

## Decisions in stage 1

| Decision | Choice | Basis |
|---|---|---|
| Terraform version | `>= 1.16.5, < 2.0.0` | 1.16.5 is the newest non-prerelease on the HashiCorp release index; 1.17.0 exists only as alpha, beta and rc1 (S1) |
| AWS provider | `>= 6.68.0, < 7.0.0`, locked to 6.68.0 for `windows_amd64` and `linux_amd64` | 6.68.0 is the latest version in the Terraform Registry, published 2026-10-07 (S2) |
| State backend | S3 with `use_lockfile = true` (S3 native lock file) | DynamoDB-based locking is deprecated and will be removed in a future minor version (S3) |
| State bucket | Separate `infra/bootstrap` root with local state; versioning, SSE-S3, public access block, bucket-owner-enforced ownership, TLS-only policy, noncurrent-version expiry | SSE-S3 has no additional fee (S12); every stored version is billed as a full object (S13) |
| CI identity | GitHub OIDC provider and a plan-only role; trust requires `aud = sts.amazonaws.com` and an exact `sub` of `repo:<owner>/<repo>:environment:<name>` | S4, S5; satisfies TM-IAM-005 and TM-DATA-007 intent |
| Plan role permissions | Read the state object; get, put and delete only the `.tflock` object; read the OIDC provider and the role itself | Lock-file permissions from S3; no write action on any managed resource |
| Region | No default in any root | Open decision |
| Account guard | `allowed_account_ids` on every provider | Prevents acting on an unexpected account |

The OIDC thumbprint is not set: IAM verifies the JWKS endpoint with its trusted
root CAs and uses thumbprints only as a fallback (S4). The AWS provider
validated the resource without `thumbprint_list`.

AWS enforces that a role trusting the GitHub provider evaluates
`token.actions.githubusercontent.com:sub` with a value that is not solely a
wildcard, and warns that an unrestricted `sub` lets other organizations'
workflows assume the role (S5). AWS also recommends protection rules on any
GitHub environment used in OIDC policies (S5). The plan environment must
therefore be created with protection rules before the role is used.

## Re-verified prices (AWS Price List, read 2026-10-12)

On-demand USD rates from the AWS Price List bulk API
(<https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/index.json>), regional
offer files read 2026-10-12. Offer publication dates: AmazonVPC 2026-09-17,
AmazonEC2 (NAT gateway) 2026-10-12, AWSSecretsManager and awskms 2026-09-11,
AmazonRDS 2026-10-06, AWSLambda 2026-10-12, AmazonECS 2026-09-11,
AmazonApiGateway 2026-10-12, AmazonCloudWatch 2026-10-07. These are list prices,
not a cost projection; free tiers and the account's Free Tier plan are not
applied.

| Item | us-east-1 | us-east-2 | sa-east-1 |
|---|---|---|---|
| NAT gateway, per hour | 0.045 | 0.045 | 0.093 |
| NAT gateway, per GB processed | 0.045 | 0.045 | 0.093 |
| Public IPv4 address, per hour (in use or idle) | 0.005 | 0.005 | 0.005 |
| Interface VPC endpoint, per hour per AZ | 0.01 | 0.01 | 0.021 |
| Interface VPC endpoint, per GB (first 1 PB) | 0.01 | 0.01 | 0.01 |
| Secrets Manager, per secret per month | 0.40 | 0.40 | 0.40 |
| KMS customer managed key, per month | 1.00 | 1.00 | 1.00 |
| Aurora PostgreSQL Serverless v2, per ACU-hour | 0.12 | 0.12 | 0.25 |
| Aurora storage, per GB-month (standard) | 0.10 | 0.10 | 0.19 |
| Lambda compute, Arm, per GB-second (first tier) | 0.0000133334 | 0.0000133334 | 0.0000133334 |
| Fargate Linux x86, per vCPU-hour | 0.04048 | 0.04048 | 0.0696 |
| API Gateway HTTP API, per million requests (first 300 M) | 1.00 | 1.00 | 1.59 |
| CloudWatch Logs Standard ingestion, per GB | 0.50 | 0.50 | 0.90 |

The NAT gateway and public IPv4 figures in the checklist below match these
rates. Cognito, CloudFront or Amplify, load balancers and S3 storage were not
read.

## ADR-005 verification-gate checklist

Charge structures are recorded from official pages read on 2026-10-12. Numbers
appear only where the source states them with a Region or states that they
apply to all commercial Regions. None of these is a cost projection for this
project; INFRA-002 and INFRA-003 must re-read current pricing for the chosen
Region before deciding.

| Item | Charge structure (source) | Design consequence for later stages |
|---|---|---|
| NAT gateway | Hourly charge for each hour the gateway is provisioned and available, plus a per-GB data-processing charge regardless of source or destination; partial hours bill as full hours; standard data transfer also applies. A regional NAT gateway is charged hourly per Availability Zone it is configured in. Example rate on the page: USD 0.045 per hour and USD 0.045 per GB processed, stated for US East (Ohio) (S6, S7) | A NAT gateway is an idle cost against the USD 35 monthly target. Prefer designs with no NAT; if one is needed, count AZs and data processed |
| Gateway VPC endpoints (S3, DynamoDB) | "There is no additional charge for using gateway endpoints." (S8) | Use for S3 access from private subnets instead of NAT |
| Interface VPC endpoints | Billed for each hour the endpoint is provisioned in each Availability Zone, plus tiered per-GB data processing; partial hours bill as full hours. The page shows no per-Region rate table (S9) | Each interface endpoint (for example SQS, Secrets Manager) is an idle charge per AZ; count them before choosing private subnets |
| Public IPv4 addresses | Same hourly rate for in-use and idle addresses, billed per second with a 60-second minimum; USD 0.005 per address per hour, which the page states applies across all commercial Regions (S6) | Avoid idle Elastic IPs; a NAT gateway carries one |
| Secrets Manager | Charged per secret per month and per 10,000 API calls; creating new versions on rotation is not charged. The page lists no Region for its example rates (S10) | Each stored secret is a fixed monthly charge; keep the count small |
| KMS | Each customer managed key has a monthly charge, prorated hourly; the first two rotations each add a monthly charge; AWS managed and AWS owned keys have no storage fee, but requests are billed; a monthly free request allowance applies (S11) | Stage 1 uses SSE-S3 and creates no customer managed key |
| CloudWatch Logs | Per-GB ingestion (Standard and Infrequent Access classes), per-GB-month archive storage, and a monthly free allowance; "Pricing varies by Region" (S14). Log data is stored indefinitely by default (S15) | Every log group must set an explicit retention period |
| State bucket idle cost | Storage and requests only; "There is no minimum charge" (S12, S16). Versioning bills each version as a full object (S13) | Noncurrent-version expiry is configured in `infra/bootstrap` |
| VPC peering to an external Postgres provider | No charge to create; data transfer within one AZ is free, also across accounts; cross-AZ and inter-Region transfer is charged (S17). Peering needs both sides to be AWS VPCs with non-overlapping CIDRs and is not transitive (S18) | Only possible if the provider offers peering into its AWS VPC; AZ placement affects cost |
| PrivateLink to an external Postgres provider | The provider publishes an endpoint service; the consumer creates an interface VPC endpoint in its subnets (S19), billed as interface endpoints above (S9) | An interface-endpoint idle charge per AZ; confirm the provider offers PrivateLink in the chosen Region |

The ADR-005 database gate still applies: no database resource, subnet group or
connectivity resource for a database is created until the provider selection is
recorded in an ADR-005 amendment or a new ADR.

## Guest demo snapshot builder (INFRA-011 stage 2b, local)

Builds the ADR-019 guest-demo snapshot from `demo/fixture/` on a workstation.
It needs no AWS access, provider key, database or network: the restricted
executor reaches a fresh in-process mock order API per seed through an
injected resolver and transport.

```powershell
uv run python scripts/build_demo_snapshot.py <output-dir>
```

- `<output-dir>` must be outside the repository. Since stage 3 the build
  writes one publication directory, `<output-dir>/<content-hash>/` (ADR-019
  Decision 3), and refuses if it already exists; nothing is overwritten.
- The directory holds `snapshot.json` (canonical JSON, schema
  `guest-demo-snapshot/v1`), the viewer (`index.html`, `viewer.js`,
  `viewer.css`, copied from `demo/viewer/`) and `manifest.json`
  (`guest-demo-build-manifest/v2`: the viewer version and the SHA-256 and size
  of the four files). It prints the content hash and the five file names.
- A failed check (fixture hash, template text, redaction, allowlist, internal
  identifier in the output, viewer version) stops the build with
  `Build refused: …` and writes nothing.
- The same fixture always gives the same bytes and the same content hash; the
  viewer files never change the snapshot or its hash.

Code: `apps/api/src/ai_qa_copilot_api/guest_demo_build.py` (build) and
`guest_demo_snapshot.py` (allowlist projection, redaction, canonical writer,
viewer copy) and `guest_demo_cli.py` (the command the script launches; the
script loads it at run time so `scripts/` still type-checks with dev
dependencies only); contract tests in
`apps/api/tests/test_guest_demo_snapshot.py` and `test_guest_demo_viewer.py`.
There is no `current.json` and no publish step (stage 4) yet.

### Guest demo viewer (INFRA-011 stage 3)

`demo/viewer/` is a standalone static page, separate from `apps/web`: no
framework, no dependency, no cookie or storage, no form, no API call. On load
it fetches `snapshot.json` from its own directory (same-origin `GET`),
computes its SHA-256 with WebCrypto, and compares it with the directory name.
On a mismatch, a page not served from a hash-named directory, or any fetch,
parse or schema error, it shows an error and renders nothing from the data.
Otherwise it renders, with `textContent` only, the provenance statement
(including "This is not a model result."), the file check, summary counts,
the findings per requirement in document order, the derived traceability
table (labelled as derived, with the report's own traceability section stated
as not available), and the state of each report section. The scenario and its
limits are static text in `index.html`. WebCrypto needs a secure context:
HTTPS on a host, or `127.0.0.1` locally.

- **Theme.** The page follows `prefers-color-scheme`. A button at the top
  ("Switch to dark theme" / "Switch to light theme") sets `data-theme` on the
  root element for the current visit; the attribute wins over the media query,
  and the label follows a system change until the visitor chooses. Nothing is
  persisted by design: no cookie, `localStorage`, `sessionStorage` or
  IndexedDB, so a reload follows the system theme again. Severity and section
  state badges take their class from a fixed table in `viewer.js`, never from
  the data; both themes were checked at WCAG AA or better for body text,
  badges and the button.
- **Layout.** The container grows up to 72rem with 16 px side gutters; prose
  keeps a measure of about 75 characters (`max-width: 66ch`), while the
  tables and requirement cards use the full container width. There is no
  horizontal page scroll at any width; wide tables scroll inside their own
  region.

### Headers a host must send for the guest demo

`index.html` carries a meta CSP baseline:
`default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'none'; base-uri 'none'; form-action 'none'`.
A meta CSP cannot set `frame-ancestors` and cannot replace response headers,
so any host must send these (host-neutral; names and values only):

| Header | Value |
|---|---|
| `Content-Security-Policy` | `default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'` |
| `X-Content-Type-Options` | `nosniff` |
| `Referrer-Policy` | `no-referrer` |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()` |
| `Strict-Transport-Security` | `max-age=31536000` (only where the host serves HTTPS on its own name; add `includeSubDomains` only if the whole domain is HTTPS) |
| `Cross-Origin-Opener-Policy` | `same-origin` |
| `Cross-Origin-Resource-Policy` | `same-origin` |
| `Content-Type` | `text/html; charset=utf-8`, `text/javascript; charset=utf-8`, `text/css; charset=utf-8`, `application/json` by file |

Caching (ADR-019 Decision 3): files under a `<content-hash>/` path can be
cached as immutable; `current.json` (stage 4) must have a short lifetime.

### Preview the viewer locally

`file://` does not work (the page fetches `snapshot.json`, and WebCrypto needs
a secure context). Build into a directory outside the repository and serve it
on the loopback address only:

```powershell
uv run python scripts/build_demo_snapshot.py $env:TEMP\guest-demo-site
py -m http.server 8765 --bind 127.0.0.1 --directory $env:TEMP\guest-demo-site
```

Then open `http://127.0.0.1:8765/<content-hash>/` (the hash the build printed;
keep the trailing slash). The Python server sends none of the headers above,
so it is for local preview only.

## Guest demo publish and deploy runbook (INFRA-011 stage 4, 2026-10-21)

`scripts/publish_demo_site.py` assembles the Cloudflare Pages site folder
([ADR-019](adr/ADR-019-guest-demo-snapshot.md) Decisions 3, 4, 7 and 13). It
is offline: no network, no AWS, no Cloudflare, no subprocess. It **never
deploys**; the owner runs every upload below by hand. Code:
`apps/api/src/ai_qa_copilot_api/guest_demo_publish.py`; tests:
`apps/api/tests/test_guest_demo_publish.py`.

Two directories, both outside the repository:

- **Archive** (keep it, back it up): every publication as `<hash>/` and the
  append-only `publish-history.jsonl` (one line per publish or rollback, with
  its UTC date). It may be empty or absent before the first publication. The
  script refuses any other entry, any link or junction, and any publication
  that no longer matches its manifest.
- **Site**: a new, empty folder for every run. It receives every publication
  that is not withdrawn, `current.json`, `_redirects`, `_headers` and
  `404.html`.

The public demo address is <https://ai-qa-copilot-demo.pages.dev/> (first
deployed 2026-10-22 UTC; see
[First deployment, 2026-10-22 UTC](#first-deployment-2026-10-22-utc)).

### Publish

1. Review the build. Build into a scratch folder and preview it as in
   [Preview the viewer locally](#preview-the-viewer-locally); read the page.
   This is the ADR-019 D4 check 5 manual review.
2. Publish. `--owner-reviewed` records that review in the history; the script
   cannot verify it.

   ```powershell
   uv run python scripts/publish_demo_site.py $env:USERPROFILE\guest-demo-archive $env:TEMP\guest-demo-site-<date> --owner-reviewed --project-name <project-name>
   ```

   The script builds twice and compares the bytes, checks the fixture hashes,
   every manifest, the viewer release and the scanners, and writes nothing if
   any check fails (`Publish refused: …`). It prints the content hash, the
   counts and the deploy command. Re-publishing the current publication is a
   no-op for the archive.
3. Back up the archive. The archive is the local copy of the record: after
   each publish, copy it to storage outside this machine.
4. S3 record (D4: the bucket is the record, so it goes **before** the
   Cloudflare deploy). See [S3 record](#s3-record).
5. Deploy from a **neutral working folder** outside the repository and
   outside the archive, after `npx wrangler login`. Run the command the
   script prints; it ends with `--branch main` (the project's production
   branch), because outside a Git workspace Wrangler cannot detect a branch
   and would otherwise create a preview deployment:

   ```powershell
   npx wrangler pages deploy <site-folder> --project-name <project-name> --branch main
   ```
6. Run `npx wrangler logout`. `wrangler login` grants a wide OAuth scope set
   (Workers, D1, queues and others, far more than Pages needs), so the login
   does not stay on the machine between deploys.

### S3 record

Run from the archive with the owner's local credentials. Each file is a
conditional put that S3 refuses if the key already exists; there is no
`sync` and no `--delete`, and only `publications/<hash>/` and
`publications/current.json` are written. The bucket name comes from the
Terraform output and is not recorded here.

**Verified 2026-10-22 UTC (owner-run):** AWS CLI 2.35.8 accepts
`--if-none-match` on `put-object`, and a repeated put of an existing key on
the versioned demo bucket failed with `PreconditionFailed`. Older CLIs may
lack the option: check with `aws --version` and
`aws s3api put-object help | Select-String if-none-match`, and use the
fallback if it is missing.

```powershell
$archive = "$env:USERPROFILE\guest-demo-archive"
$hash = '<content-hash>'
$bucket = '<demo-bucket-name>'
foreach ($name in 'snapshot.json', 'index.html', 'viewer.js', 'viewer.css', 'manifest.json') {
  aws s3api put-object --bucket $bucket --key "publications/$hash/$name" --body "$archive\$hash\$name" --if-none-match '*'
  if ($LASTEXITCODE -ne 0) { throw "put refused or failed for $name; stop" }
}
aws s3api put-object --bucket $bucket --key 'publications/current.json' --body '<site-folder>\current.json'
```

`current.json` is the only object that is replaced, and it goes last. A
`PreconditionFailed` error means the key exists: stop and compare it with the
archive; never force it.

**Fallback (older CLIs without the conditional put):** check each key before putting it, and put
only on "Not Found". The check is not atomic; it is safe here because the
owner is the only writer.

```powershell
foreach ($name in 'snapshot.json', 'index.html', 'viewer.js', 'viewer.css', 'manifest.json') {
  $key = "publications/$hash/$name"
  aws s3api head-object --bucket $bucket --key $key 2>$null | Out-Null
  if ($LASTEXITCODE -eq 0) { throw "$key already exists; stop" }
  aws s3api put-object --bucket $bucket --key $key --body "$archive\$hash\$name"
  if ($LASTEXITCODE -ne 0) { throw "put failed for $name; stop" }
}
```

### Verify after a deploy

On `https://ai-qa-copilot-demo.pages.dev` (`curl.exe -D - -o NUL <url>`):

- `/` answers `302` with `Location: /<hash>/`.
- `/<hash>/` answers `200` with `index.html`; `/<hash>` answers `308` to the
  trailing-slash URL. In a browser the viewer renders its "Report file check"
  section with the content hash (no error message).
- Every response, including the `302`, the `308` and a `404`, carries the six
  `/*` security headers.
- `/<hash>/*` carries `Cache-Control: public, max-age=31536000, immutable`;
  `/current.json` carries `no-cache`.
- An unknown path and an unknown file in a hash directory answer `404` with
  the `404.html` body; `/_headers` and `/_redirects` answer `404`.
- Earlier publications that are not withdrawn are still served.

### First deployment, 2026-10-22 UTC

Owner-run on 2026-10-21 local time (2026-10-22 UTC); every point below was
observed, none assumed.

- **Publication:** content hash
  `a29b62745001f53dca66ee100eca7a22a3459c29b522a6beec062e36c926faac`, publish
  history date 2026-10-22 (the script records the UTC date). Before passing
  `--owner-reviewed`, the owner read the full `snapshot.json` text; a pattern
  search for paths, URLs, identifiers and secrets matched nothing.
- **S3 record, before the deploy (D4):** five objects under
  `publications/<hash>/` (`snapshot.json` 13528 bytes, `index.html` 2971,
  `viewer.js` 17189, `viewer.css` 6078, `manifest.json` 794), then
  `publications/current.json`. The SHA-256 of `snapshot.json` downloaded back
  from S3 equalled the content hash. Conditional put: see
  [S3 record](#s3-record).
- **Deploy:** Cloudflare Pages Direct Upload, project created with production
  branch `main`, deployed with
  `npx wrangler pages deploy <site> --project-name <name> --branch main` from
  a neutral folder outside the repository and the archive (Wrangler 4.151.3).
- **Archive:** the owner made a one-time copy of the archive.

**Verified on the live site** (`curl.exe -D`; these close the matching
ADR-019 open items):

| Check | Observed |
|---|---|
| Root mapping | `/` returns `302` with `Location: /<hash>/`; a plain `/` source in `_redirects` works. |
| Directory index | `/<hash>/` returns `200` with `index.html`; `/<hash>` returns `308` to the trailing-slash URL. |
| Security headers | All six headers from `_headers` on every response, including the `302`, `308` and `404`. (This corrects the stage 4 note that redirects get no headers.) |
| Cache headers | Hash paths: `Cache-Control: public, max-age=31536000, immutable`; `/current.json`: `no-cache`. |
| 404 | An unknown path and an unknown file in the hash directory return `404` with the `404.html` body, not the root or a viewer (no single-page-app fallback with `404.html` present); the platform adds `Cache-Control: no-store`. |
| Control files | `/_headers` and `/_redirects` return `404`; they are not served. |

**Platform behaviour observed, not set by us:**

- Cloudflare adds `Access-Control-Allow-Origin: *`, `Report-To` and `Nel`
  (network error logging). The content is public static demo data with no
  credentials.
- `pages.dev` sends no `Strict-Transport-Security`, and `_headers` does not
  set one on the shared `pages.dev` host. That the `.dev` TLD is on the
  browser HSTS preload list is an unverified recollection, not checked here.

**Still open after the first deployment:**

- A **second publication**: by design every non-withdrawn publication is
  copied into every site folder, so earlier ones survive a deploy; not yet
  observed.
- **Per-deployment addresses (UNVERIFIED inference):** Cloudflare keeps every
  deployment reachable at its own per-deployment address, so a withdrawn
  publication may stay reachable at an old deployment's address until that
  deployment is deleted. See the rollback steps.
- The `Content-Type` Pages sends per file, and whether `/<hash>/index.html`
  redirects to `/<hash>/`: not recorded at the first deployment.
- The owner's browser check (report renders, theme toggle, clean console):
  pending. **Closed:** browser check done on 2026-10-22 (owner): report renders, theme toggle works, console clean, mobile OK.
- Recheck Cloudflare's Pages-versus-Workers guidance.

### Roll back (ADR-019 Decision 7)

```powershell
uv run python scripts/publish_demo_site.py $env:USERPROFILE\guest-demo-archive $env:TEMP\guest-demo-site-rollback --rollback-to <earlier-hash> --project-name <project-name>
```

The target must be in the archive, not withdrawn and not current; it is
re-verified first. The publication being left is recorded as **withdrawn**:
it stays in the archive and the bucket as the record, is excluded from this
and every later site, and can never be re-published or re-pointed. Then put
`publications/current.json` from the new site folder (the only S3 write) and
deploy the new site folder with the `--branch main` command above, then run
`npx wrangler logout`.

After the rollback deploy, **delete the old deployment** that served the
withdrawn publication. Cloudflare probably keeps each deployment reachable
at its own per-deployment address, so the withdrawn publication may stay
reachable there until that deployment is deleted (an unverified inference).
The exact Wrangler command or dashboard path must be verified at the first
real rollback. Do not record per-deployment addresses or account details in
the repository.

If the script refuses because there is **no earlier known-good publication**,
take the Cloudflare deployment offline by hand in the Cloudflare dashboard
(remove the Pages project's deployment or the project; the exact steps were
not checked in the host review) and record the date in the private notes. Do
not deploy a site without a valid current publication.

## API demo-bucket grant removed, 2026-10-22

**Applied 2026-10-22 UTC (owner-run):** targeted apply, 0 added, 1 changed,
0 destroyed; a follow-up targeted plan showed no changes. Post-apply status
check: **confirmed 2026-10-22**: an owner upload after the apply returned `202`,
so the API's quarantine write to the data bucket still works. (Originally
code only.) The API execution role's
`PublishDemoRevision` statement (`s3:PutObject` on the demo bucket's
`publications/*`) is removed from `data "aws_iam_policy_document" "api"` in
`infra/modules/data_plane`, with the now unused `demo_bucket_arn` local. No API
code writes to or reads from the demo bucket: the owner publishes with a local
script and their own credentials (ADR-019 Decision 4), and `GET`/`HEAD /demo`
reads its server-selected publication from a repository, not S3, so no read
grant is needed or added. The demo bucket, its policy and every other role are
unchanged. `apps/api/tests/test_infra_contracts.py` pins that the API role has
no demo-bucket statement and that no function or migration role has one.

**Owner steps** (local credentials, PowerShell, from
`infra/environments/production`):

```powershell
terraform plan "-var-file=production.tfvars" '-target=module.data_plane.aws_iam_role_policy.function' "-out=tfplan"
```

Expected: `Plan: 0 to add, 1 to change, 0 to destroy.` The one change is
`module.data_plane.aws_iam_role_policy.function["api"]` updated in place, its
policy losing the `PublishDemoRevision` statement and nothing else. The
`parser`, `general` and `executor` role policies show no change. Stop on any
add, destroy or other change. Then `terraform apply tfplan`.

## Combined five-image rebuild, 2026-10-22

**Results, 2026-10-22 UTC (owner-run; every point observed).** Built from
`main` at merge commit `e1d3692e947f8632382fbcdfec8802bc6daf8da7` (PR #221), which
holds:

- the new base pin (`sha256:02f57ee32abc4b34f77d30b9f00555d37eaa2fd6b8b10c2d3e6b79542255ac06`; see
  [Refresh the base image digest](#refresh-the-base-image-digest));
- `DEMO_BUCKET_NAME` removed from the API function's environment (no API code
  reads it); a Terraform change only, not an image change.

All five images (`api`, `parser`, `general`, `executor` and `migrate`) start
from the pinned base, install the locked runtime dependencies (the `migrate`
image adds the `migrate` group) and copy the same `ai_qa_copilot_api`
source; only the parser function emits the outcome line. Image digests are
kept in the owner's private notes, not in the repository.

**Checklist (done):**

- [x] Built the five images on Docker Desktop (amd64 engine, QEMU emulation):
  `py scripts/build_lambda_images.py`, then
  `py scripts/build_lambda_images.py --function migrate`
  ([Image build runbook](#image-build-runbook-owner)). Build times: `api`
  126.6 s and `migrate` 97.3 s; `parser`, `general` and `executor` reused the
  `api` layers.
- [x] Checked inside all five built images, before the push: certifi
  2026.10.19, pypdf 6.21.1 and `PARSER_OUTCOME_EVENT` = `parser.outcome`.
  These commands are **verified** (2026-10-22):

  ```powershell
  docker run --rm --platform linux/arm64 --entrypoint python "ai-qa-copilot-lambda/<image>:<SHA>" -c "import importlib.metadata as m; print(m.version('certifi'), m.version('pypdf'))"
  docker run --rm --platform linux/arm64 --entrypoint python "ai-qa-copilot-lambda/<image>:<SHA>" -c "from ai_qa_copilot_api.parser_promotion_worker import PARSER_OUTCOME_EVENT; print(PARSER_OUTCOME_EVENT)"
  ```

- [x] Pushed the five images to their immutable ECR repositories with the
  [Image push runbook](#image-push-runbook-owner-local-credentials) and the
  migrate push steps in the
  [Migration runbook](#migration-runbook-owner-local-credentials); tag = the
  commit SHA. Each is a single OCI image manifest, and each ECR digest equals
  the local manifest digest from the build. The Windows credential-helper
  failure ("The stub received bad data") recurred; the fallback worked once
  the `.docker\contexts` folder was also copied into the temporary config
  folder (now in the fallback steps). The temporary Docker config and bin
  folders were removed after `docker logout`, confirmed by their absence from
  the temp directory.
- [x] Scan on push, status `COMPLETE` for all five: HIGH 12, MEDIUM 20, LOW 5,
  UNDEFINED 1 each, identical to the counts on the `109a4e0` images. The
  finding names were not compared, so this records neither that the findings
  are the same nor that they differ. SG-07 item 2 stays open.
- [x] Put the new digests into `image_uris`, and `migration_image_uri` to the
  new migrate image, in the untracked `production.tfvars`.
  **Lesson:** update `image_uris` in the tfvars **before** planning, and check
  that the plan lists four `image_uri` changes (an earlier plan with the old
  digests still in the tfvars showed only the environment change).
- [x] Targeted plan (local credentials, from `infra/environments/production`):

  ```powershell
  terraform plan "-var-file=production.tfvars" '-target=module.compute_api.aws_lambda_function.this' '-target=module.migration' "-out=tfplan"
  ```

  Observed: 4 in-place updates of `module.compute_api.aws_lambda_function.this`
  (`image_uri` of `api`, `parser`, `general` and `executor`;
  `DEMO_BUCKET_NAME` removed from the `api` environment).
  `migration_enabled = false` and `demo_cdn_enabled = false`: the migration
  runner is not deployed, so the migrate image is rebuilt and pushed but used
  only when the runner is turned on.
- [x] `terraform apply tfplan`: 0 added, 4 changed, 0 destroyed. A follow-up
  targeted plan showed no changes. All four functions report the new image
  digest and state `Active`, last update `Successful`.
- [x] Upload test: new bytes uploaded to the existing synthetic project; the
  upload returned `202`. The parser log shows exactly one line
  `event=parser.outcome outcome=accepted reason=none sections=2 requirements=2 exc_type=none`
  with a clean `START`/`END`; `REPORT`: Duration 2323.60 ms, Billed Duration
  4792 ms, Max Memory Used 197 MB of 512 MB, Init Duration 2467.82 ms (a
  second single reading, not a baseline). Read with this **verified**
  command; the filter runs client side because quoting a `--filter-pattern`
  is fragile in Windows PowerShell 5.1:

  ```powershell
  aws logs filter-log-events --region us-east-1 --log-group-name /aws/lambda/ai-qa-copilot-production-parser --start-time <epoch ms> --query "events[].message" --output text | Select-String "parser.outcome"
  ```

- [x] SG-07 items 1, 3 and 4 closed for the four deployed functions; item 2
  stays open (see the [SG-07 disposition register](#sg-07-disposition-register)).

## SG-07 item 2 triage, 2026-10-22

**Owner decision (2026-10-22): risk accepted until 2026-11-20** (option 1:
take the next AWS base refresh; no package updates in the Dockerfile for now).
This does **not** close SG-07 or the item: an accepted risk is still an
unresolved finding and blocks release until closed. The release freeze is
December 6, so 2026-11-20 leaves about two weeks to rebuild and redeploy.

**Owner decision (2026-11-09), replacing the 2026-11-20 deadline:** the six
HIGH CVEs below are absent from the scans of the 2026-11-07 and 2026-11-09
images, so the HIGH part is cleared. The two remaining MEDIUM findings
(CVE-2026-76781, CVE-2026-114406) are risk-accepted until 2026-12-04, with
weekly Monday checks. The plan below is history. Details, the rule and the
fallback to consider: [SG-07 disposition register](#sg-07-disposition-register),
item 2. This does **not** close SG-07.

**Owner decision (2026-11-27), extending the 2026-11-09 acceptance:** the
acceptance of the two MEDIUM findings is extended from 2026-12-04 to
2026-12-18, with weekly checks on 2026-11-30, 2026-12-07 and 2026-12-14.
Details: [SG-07 disposition register](#sg-07-disposition-register), item 2
(2026-11-25 to 2026-11-27 update). This does **not** close SG-07.

**Owner decision (2026-11-29), extending the 2026-11-27 acceptance and
changing the register rule:** the acceptance of the two MEDIUM findings now
runs to 2027-01-15. Under the register rule of 2026-11-29, Medium findings
with a documented disposition no longer block release. The "blocks release
until closed" sentences in this section are superseded on that point and kept
as history. Details: [SG-07 disposition register](#sg-07-disposition-register)
(register rule, and item 2).

**Scan data.** The ECR scan of the image built from
`e1d3692e947f8632382fbcdfec8802bc6daf8da7`; all five images share the base
and showed the same counts. The scan lists one row per package:

- HIGH: 12 rows = 6 CVEs. MEDIUM: 20 rows = 13 CVEs.
- The HIGH set on the old (`109a4e0`) and the new images is identical (a set
  comparison printed no difference), so the 2026-10-22 base refresh changed
  none of them.
- The deployed base digest (read 2026-10-22) still has the installed versions
  below.

Sources, read on 2026-10-22: the Amazon Linux security center
(explore.alas.aws.amazon.com) for status and advisories, and the upstream or
vendor pages named in each row for ratings and descriptions. Descriptions are
short summaries of those sources; ratings are the sources' own.

**HIGH (6 CVEs, 12 rows)**

| CVE | Scanner CVSS3 | Packages (installed) | Amazon Linux 2023 status | Upstream rating | Summary |
|---|---|---|---|---|---|
| CVE-2026-84782 | 7.4 | `openssl-snapsafe-libs`, `openssl-fips-provider-latest` (3.5.8-1.amzn2023.0.1) | Fixed: ALAS2023-2026-3204 (2026-10-12), fixed package 3.5.8-1.amzn2023.0.3 | OpenSSL: High | DTLS handshake retransmission bug: heap memory could be sent to a peer, or a crash. OpenSSL says the FIPS provider is not affected. |
| CVE-2026-75804 | 7.5 | same two packages (3.5.8-1.amzn2023.0.1) | Fixed: ALAS2023-2026-3204 (2026-10-12), fixed package 3.5.8-1.amzn2023.0.3 | OpenSSL: Low; Red Hat: 5.3 | Gap in QUIC connection-level flow control, leading to memory growth. |
| CVE-2026-80230 | 7.4 | `curl-minimal`, `libcurl-minimal` (8.21.0-5.amzn2023.0.1) | Fixed: ALAS2023-2026-3128 (2026-09-29); the page did not show the fixed version | curl: Low | Needs `CURLOPT_PINNEDPUBLICKEY` with peer and host verification turned off. |
| CVE-2026-84233 | 7.0 | `rpm`, `rpm-libs` (4.16.1.3-29.amzn2023.0.7) | Fixed: ALAS2023-2026-3125 (2026-09-29); the page did not show the fixed version | not read | Command injection through `rpmuncompress -x` on a crafted `.gem` file name (local, user-triggered). |
| CVE-2026-78367 | 7.8 | `rpm`, `rpm-libs` (4.16.1.3-29.amzn2023.0.7) | Fixed: ALAS2023-2026-3125 (2026-09-29); the page did not show the fixed version | not read | `rpmbuild` macro injection from a crafted tarball member name. |
| CVE-2026-89161 | 7.4 | `pcre2`, `pcre2-syntax` (10.40-1.amzn2023.0.3) | **Pending Fix** (no advisory, no release date) | Red Hat: Important, 7.4 (local, high complexity) | Memory corruption in the PCRE2 JIT matcher. |

**MEDIUM (13 CVEs, 20 rows)**

| CVE | Packages (installed) | Amazon Linux 2023 status | Upstream rating | Summary |
|---|---|---|---|---|
| CVE-2026-75805 | `openssl-snapsafe-libs`, `openssl-fips-provider-latest` (3.5.8-1.amzn2023.0.1) | Fixed: ALAS2023-2026-3204 (2026-10-12), fixed package 3.5.8-1.amzn2023.0.3 | not read | not read |
| CVE-2026-75806 | same two packages | Fixed: ALAS2023-2026-3204 (2026-10-12) | not read | not read |
| CVE-2026-54873 | same two packages | Fixed: ALAS2023-2026-3204 (2026-10-12) | not read | not read |
| CVE-2026-54872 | same two packages | Fixed: ALAS2023-2026-3204 (2026-10-12) | not read | not read |
| CVE-2026-84784 | same two packages | Fixed: ALAS2023-2026-3204 (2026-10-12) | not read | not read |
| CVE-2026-42772 | same two packages | Fixed: ALAS2023-2026-3204 (2026-10-12) | not read | not read |
| CVE-2026-72897 | same two packages | Fixed: ALAS2023-2026-3204 (2026-10-12) | not read | not read |
| CVE-2026-86142 | `libxml2` (2.10.4-1.amzn2023.0.20) | **Pending Fix** | not read | Together, the six libxml2 CVEs affect libxml2 before 2.15.4: heap and stack overflows, a double free in a SAX callback, and XInclude flags not passed on. The image has 2.10.4. |
| CVE-2026-86143 | `libxml2` (2.10.4-1.amzn2023.0.20) | **Pending Fix** | not read | as above |
| CVE-2026-86140 | `libxml2` (2.10.4-1.amzn2023.0.20) | **Pending Fix** | not read | as above |
| CVE-2026-74860 | `libxml2` (2.10.4-1.amzn2023.0.20) | **Pending Fix** | not read | as above |
| CVE-2026-86138 | `libxml2` (2.10.4-1.amzn2023.0.20) | **Pending Fix** | not read | as above |
| CVE-2026-86144 | `libxml2` (2.10.4-1.amzn2023.0.20) | **Pending Fix** | not read | as above |

In total, 12 CVEs have a published Amazon Linux fix (5 HIGH, 7 MEDIUM) and 7
are Pending Fix (`pcre2` and the six `libxml2` CVEs).

**AWS documentation.** The Lambda Python image page
(<https://docs.aws.amazon.com/lambda/latest/dg/python-image.html>, read
2026-10-22) says images based on Amazon Linux 2023 use `microdnf` (linked as
`dnf`). It does **not** state how often AWS updates the base images, and it
does **not** state whether updating OS packages inside a Lambda image is
supported.

**Repository evidence (read-only grep, 2026-10-22).** No XML or document
library appears in `uv.lock`, `apps/api/pyproject.toml`, the root
`pyproject.toml` or `apps/api/src` (search terms: `lxml`, `python-docx`,
`defusedxml`, `xml.etree`, `xml.sax`, `xml.dom`, `libxml`, `xmltodict`,
`pcre`; 0 matches each), and no module in `apps/api/src` imports `xml`. The
runtime dependencies in `apps/api/pyproject.toml` are boto3, fastapi,
pyjwt[crypto], pydantic, psycopg[binary], sqlalchemy, uvicorn, pypdf, httpcore,
httpx and mangum. This shows only what the Python dependency files and source
name; it says nothing about native libraries loaded by the interpreter or by
binary wheels.

**Owner-accepted reasoning, not tested.** The application speaks ordinary TLS
over TCP through Python; the Python `ssl` module has no DTLS or QUIC; the
services do not call libcurl, the rpm tools or `rpmbuild`. None of this was
tested.

**Plan until 2026-11-20:**

- Weekly base-digest check
  ([Refresh the base image digest](#refresh-the-base-image-digest)) on
  2026-10-29, 2026-11-05, 2026-11-12 and 2026-11-19.
- After any digest change: refresh, rebuild, push, re-scan and update this
  section.
- **Proposed checkpoint, 2026-11-13:** if the digest is still unchanged,
  evaluate a package-update layer on a branch. `microdnf` is present, but AWS
  does not state that updating packages in a Lambda image is supported; the
  layer would give up the pinned-digest reproducibility; and it would fix the
  12 CVEs with published fixes and none of the 7 Pending Fix ones.
- **Decision, 2026-11-20:** continue the acceptance with new evidence, or
  switch to the package-update layer.

**Close condition:** a refreshed base (or an owner-approved alternative)
rebuilt and redeployed, a re-scan, and a documented disposition of every
remaining HIGH and MEDIUM finding.

**Open checks:**

- Whether any process loads the system `libpcre2` or `libxml2`: not checked.
- The LOW (5) and UNDEFINED (1) rows are not triaged; the register does not
  require them.

## Local-credential apply exception

**Amended 2026-11-28 (OWNER DECISION).** This wording is current; the
original paragraph below is kept as history.

- **Who and how (unchanged):** the only permitted applies are by the project
  owner from a workstation with their own AWS credentials, following the order
  in [`infra/README.md`](../infra/README.md). No AWS credentials are stored in
  GitHub, and CI does not plan or apply.
- **Scope:** the `infra/bootstrap` and `infra/environments/production` roots.
  The tiers were applied under this exception by the owner with local
  credentials, including the database and compute tiers. The dated records
  are:
  - [First apply, 2026-10-13](#first-apply-2026-10-13): `infra/bootstrap`,
    and a targeted production apply of naming, the OIDC plan role, the network,
    the NAT instance and the data plane;
  - [First database apply, 2026-10-16](#first-database-apply-2026-10-16): the
    database tier;
  - [Migration runner apply, 2026-10-17](#migration-runner-apply-2026-10-17);
  - [Compute apply and owner API check, 2026-10-20](#compute-apply-and-owner-api-check-2026-10-20):
    the compute tier (`compute_api`);
  - later owner applies in the dated sections of this file.

  A complete list of every apply is **NOT verified** here. **ADR-005 gates at
  those applies:** the database gate condition is recorded as met before the
  database apply ([ADR-020](adr/ADR-020-production-database-rds-postgresql.md):
  "Database gate condition met (provider recorded in ADR-020)"), and ADR-005's
  validation conditions are recorded as unmet. The status of the compute and
  verification gates at each apply is **NOT verified**.
- **End condition:** the exception stays in force until a CI-driven apply
  path exists. That means the deferred remainder of INFRA-005 (a CI plan job
  from a protected environment, a least-privilege deploy role and a manual
  approval before apply) or a successor item is accepted. That remainder is
  deferred past the 2026-12-20 release. Accepting INFRA-005 under its reduced
  scope does **not** end the exception.

**Original wording (history).** Its end-condition sentences ("Until INFRA-005
(plan and apply path) is accepted" and "The exception ends when …") and its
scope sentence ("… and no database or compute resource while the ADR-005 gates
are open") are **superseded on 2026-11-28** by the amendment above.

Until INFRA-005 (plan and apply path) is accepted, the only permitted applies
are by the project owner from a workstation with their own AWS credentials,
following the order in [`infra/README.md`](../infra/README.md). Scope: the
`infra/bootstrap` and `infra/environments/production` roots only, and no
database or compute resource while the ADR-005 gates are open. No AWS
credentials are stored in GitHub, and CI does not plan or apply. The exception
ends when INFRA-005 provides the protected environment, the plan job, the
least-privilege deploy role and the manual approval before apply.

## Open items

1. **Region:** decided as us-east-1 in ADR-017 (2026-10-13).
2. **Compute service:** decided as Lambda container images on Arm in ADR-017;
   INFRA-002 builds it in stages.
3. **Production PostgreSQL provider.** Recorded in an ADR-005 amendment or new
   ADR before any database resource (ADR-005 database gate; INFRA-003).
4. **GitHub plan environment** name and protection rules, and the plan-only
   job. Needs the AWS account and the OIDC provider first.
5. **Budgets and alarms.** Owned by HARD-003.
6. **First apply** of `infra/bootstrap` and `infra/environments/production` by
   the owner: partially done on 2026-10-13 (see [First apply, 2026-10-13](#first-apply-2026-10-13)).
   *Updated 2026-10-22:* the two buckets exist (later entries apply their
   bucket policies and use the data bucket for uploads; no entry records
   their creation date), and `compute_api` was applied on 2026-10-20 (see
   [Compute apply and owner API check, 2026-10-20](#compute-apply-and-owner-api-check-2026-10-20)).
7. **Deferred scanner finding.** S3 server access logging (`CKV_AWS_18`),
   revisit in HARD-001.
8. **API demo-bucket grant:** removed in code and applied by the owner on
   2026-10-22 UTC (0 added, 1 changed, 0 destroyed; no changes on a follow-up
   plan); post-apply status check confirmed 2026-10-22 (upload `202`). See
   [API demo-bucket grant removed](#api-demo-bucket-grant-removed-2026-10-22).
9. **Guest demo (INFRA-011):** first deployed 2026-10-22 UTC; the items still
   open are listed in
   [First deployment, 2026-10-22 UTC](#first-deployment-2026-10-22-utc) and in
   the ADR-019 Open items.
10. **Parser finding (OPEN, 2026-11-09):** the sample requirements yield no
    Markdown requirements and are rejected as `PARSER_EVIDENCE_INVALID`; see
    [Finding: the sample requirements yield no Markdown requirements](#finding-the-sample-requirements-yield-no-markdown-requirements-open).
    *Updated 2026-11-12:* still OPEN; the owner's plan (a web-only hint and a
    docs section before the freeze, parser changes after it) is recorded in
    that section and is not done.
11. **Dependabot finding (OPEN, 2026-11-12):** Dependabot cannot maintain the
    Python lock under the pinned uv, and its `docs-validation.yml` updates need
    manual follow-up; to be decided after the 2026-12-06 freeze. See
    [Finding: Dependabot cannot maintain the Python lock](#finding-dependabot-cannot-maintain-the-python-lock-open).
12. **HARD-003 alarms (code, 2026-11-12):** not planned or applied. The
    subscription confirmation, a test alarm email and a 429 observation are
    owner-run steps still to do. See
    [HARD-003 alarms, 2026-11-12](#hard-003-alarms-2026-11-12).
    *Updated 2026-11-12, later:* applied by the owner. The subscription is
    confirmed, a test alarm email (ALARM and OK) arrived, and 8 × 429 were
    observed. Acceptance is the owner's decision. The `4xx` alarm's email
    path is optional and not exercised.
    *Updated 2026-11-12, later:* ACCEPTED by the owner (BACKLOG.md).
13. **Restore and rollback (HARD-004, INFRA-003), 2026-11-12:** exercised by
    the owner and ACCEPTED, without a data-integrity check, and with the
    rollback tested on the parser only. See
    [Restore and rollback procedures (HARD-004), 2026-11-12](#restore-and-rollback-procedures-hard-004-2026-11-12).

## Sources (all read 2026-10-12)

- S1 HashiCorp releases index: <https://releases.hashicorp.com/terraform/>
- S2 Terraform Registry AWS provider versions API: <https://registry.terraform.io/v1/providers/hashicorp/aws>
- S3 Terraform S3 backend (v1.16.x): <https://developer.hashicorp.com/terraform/language/backend/s3>
- S4 AWS IAM, create an OIDC identity provider: <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html>
- S5 AWS IAM, create a role for OIDC federation (GitHub section): <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-idp_oidc.html>; GitHub, OIDC in AWS: <https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws>
- S6 Amazon VPC pricing: <https://aws.amazon.com/vpc/pricing/>
- S7 NAT gateway pricing (user guide): <https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html>
- S8 Gateway endpoints: <https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html>
- S9 AWS PrivateLink pricing: <https://aws.amazon.com/privatelink/pricing/>
- S10 Secrets Manager pricing: <https://aws.amazon.com/secrets-manager/pricing/>
- S11 AWS KMS pricing: <https://aws.amazon.com/kms/pricing/>
- S12 SSE-S3: <https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingServerSideEncryption.html>
- S13 S3 Versioning: <https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html>
- S14 CloudWatch pricing: <https://aws.amazon.com/cloudwatch/pricing/>
- S15 CloudWatch Logs log groups and retention: <https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html>
- S16 Amazon S3 pricing: <https://aws.amazon.com/s3/pricing/>
- S17 VPC peering pricing: <https://docs.aws.amazon.com/vpc/latest/peering/what-is-vpc-peering.html>
- S18 VPC peering limitations: <https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html>
- S19 Access SaaS products through PrivateLink: <https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-saas.html>
