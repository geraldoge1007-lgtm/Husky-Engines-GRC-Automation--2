# Source adapters and production hardening plan

**Nothing in this repository connects to a real cloud, identity provider, model registry, vehicle, vendor portal or SIEM.** Each fixture is a normalized, simulated snapshot of trusted upstream decisions. Python verifies the schema, population count, freshness and declared scope; it cannot verify authenticity of fixture booleans. Replace adapters only after approved access, vendor selection and scope.

## Contract

Adapter returns bytes for a JSON object containing:
- environment = simulation (the shipped engine intentionally rejects production);
- source, control_id, collected_at UTC, complete boolean;
- expected_count: count reconciled to independent in-scope inventory;
- records: stable opaque asset_id and exact boolean fields in the control library; CTL-002 includes model ID/version.
- Production extension: upstream response IDs, query scope, pagination cursor/completion, timestamps, validated authorization, source system identity, signature, artifact digest, thresholds/policy revision and evidence link. Never store secrets, raw PHI, CUI or personal identifiers in repo.

A source outage or missing page produces ERROR. Empty population requires independent scope determination; cannot be silently accepted. False check produces FAIL. Do not let untrusted PRs control inputs or privileged runners. Validate actual scan completeness, timestamp and digest, not a developer-edited flag.

| Control | Example real source | Adapter work required |
|---|---|---|
| CTL-001 | Certificate authority, approved automotive simulator | Validate expiry, approved segmentation and verified signed updates; qualified safety testing outside live fleet |
| CTL-002 | MLflow/model registry, signed independent safety test service | Verify exact artifact digest, training lineage, test and approval signatures, recovery proof; fail closed on missing/outage; enforce at deployment |
| CTL-003 | Entra ID / Okta / PAM | Enumerate privileged human roles incl. eligible assignments and all pages; confirm actual effective MFA policy, review and access; separate workload identity controls |
| CTL-004 | Native cloud inventory, data classification/KMS | Reconcile sensitive stores, effective encryption, access restrictions, retention against approved policy |
| CTL-005 | Legal-approved clause register | Ingest scoped applicable obligations with control/owner/treatment and approval evidence; don’t infer applicability from a name |
| CTL-006 | CI/CD scanner APIs and artifact registry | CodeQL/SAST, dependency/secret scan, SBOM, Cosign/attestation verification and change approval; bind release digest; failure blocks actual deployment |
| CTL-007 | Tenable/other scanner + inventory and tickets | Reconcile scope, severities and approved SLAs (calculate due date from verified discovery and approved policy); verify remediation using retest; exceptions stay separate |
| CTL-008 | Procurement records | Calculate assessment expiry from independently approved dates, risk tier, clauses and treatment |
| CTL-009 | Cloud backup, recovery exercises | Compare measured RTO/RPO to owner-approved values and validate backup age; restore test under authorized conditions |
| CTL-010 | Sentinel/Splunk or existing SIEM | Compare critical source inventory with last ingestion, validate detection tests and case response timestamps; SIEM handles continuous response |

## Secure integration architecture

Use least-privileged read-only API identities, short-lived OIDC cloud roles where supported, and dedicated GitHub App tokens for scoped cross-repo operations. Store unavoidable credentials in enterprise secrets manager or scoped GitHub secrets; never print them or expose them to PR workflows. Implement timeout, retry with bounded backoff, pagination, rate-limit handling, schema validation, reconciliation, rotation, and audit logging. Prefer egress-restricted trusted runners for sensitive systems. No live credentials are implemented here.

Add required trusted workflow checks, full commit SHA pinning verified against official repos, dependency lock/hash verification, signed releases, independent approval and restricted deployments. GitHub's native environment reviewers and rulesets depend on configuration and plan; validate their enforcement in a throwaway repository. A successful CI lab is not an attestation that a production gate cannot be bypassed.

Evidence: signed manifests or attestation verification, protected object storage, audit logs, separate writer/reader identities, approved retention/residency, encryption and tested recovery. SHA-256 alone cannot establish authenticity or prevent an attacker replacing both content and manifest. Generated GitHub artifacts have limited retention and are not automatically immutable long-term storage.

## Real remediation and exception design

Map owners to approved directory identities, choose risk-based due dates, and register stable IDs against a central issue store. The demo manual writer uses GitHub CLI and exact marker matching; no issue deletion, no automatic closure, no production data. Add atomic idempotency, real assignees, verified retest evidence, deadline/SLA notifications, exception reminders and central audit logs before deployment. Exception states DUE_14_DAYS, DUE_7_DAYS, DUE_1_DAY and EXPIRED are produced locally; dispatch notifications using an authorized enterprise system. Never auto-accept exception approvals or let them bypass non-waivable obligations.

## Official technical references

- GitHub Actions security hardening: https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions
- OPA policy tests: https://www.openpolicyagent.org/docs/policy-testing
- Terraform validation: https://developer.hashicorp.com/terraform/cli/commands/validate
- Case study source: Husky Engines End-to-End GRC Engineering Project (fictional); mappings and proposed targets are from the attached document, not authoritative legal opinions.
