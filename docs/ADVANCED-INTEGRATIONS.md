# API contract and security assurance
## Evidence contract
For every control, independent inventory (JSON object mapping control IDs to arrays of approved stable opaque asset IDs) must precede the assessment. A source endpoint returns ONE normalized JSON document per control, with control_id, environment="normalized-export", source, collected_at timezone-aware timestamp, complete=true, expected_count and records. Records contain asset_id and every Boolean in governance/advanced/common-controls.json. Unknown checks are omitted, triggering ERROR; missing source gives UNASSESSED. Evidence claims are not proof of authenticity. Source owners must map raw provider evidence and test signatures, pagination/reconciliation and scope. Do not treat developer-editable attestations as valid approval.
Example (illustrative only, no actual endpoint):
```json
{"control_id":"CTL-001","environment":"normalized-export","source":"approved PKI/test export","collected_at":"2026-12-26T12:00:00Z","complete":true,"expected_count":1,"records":[{"asset_id":"opaque-001","certificate_valid":true,"segmentation_verified":true,"signed_update_verified":true}]}
```
Place each document in exports/CTL-001.json, etc. Unavailable controls remain UNASSESSED. Keep exports outside Git and protect with encryption/retention.
```powershell
$py = ".\.venv\Scripts\python.exe"
# GRC_EVIDENCE_TOKEN must be injected by an approved short-lived credential mechanism.
& $py -m advanced fetch --url https://approved.example.invalid/v1/CTL-001 --approved-host approved.example.invalid --out evidence/CTL-001.json
& $py -m advanced run --exports evidence --inventory C:\Approved\inventory.json --as-of ([DateTimeOffset]::UtcNow.ToString("o")) --out out/export-run --enforce
& $py -m advanced verify out/export-run
```
Placeholder URL deliberately does not resolve. Fetch forbids redirects/proxies, URL credentials/query strings, non-HTTPS, unexpected host/port, large or non-JSON responses. It has bounded timeout and does not log raw token; caller must set fixed approved endpoint, network egress and least privilege. Authentication failure exits nonzero; missing file is UNASSESSED. Production retries/pagination and provider-specific normalization not implemented. Run on an approved trusted runner only. Mode cannot be called live-assured. Normalize GCP metadata using saas.cloud_collect and advanced.technical.storage_checks; inherited access and whole inventory remain manual until integrated. The original collector emits a distinct schema, not directly accepted by the advanced engine. Technical functions for tenant isolation, raw bucket checks, Vertex release metadata and vulnerability date calculations have local unit tests; remaining controls evaluate declared normalized test claims.

## Per-domain adapter design (all 20)
See governance/advanced/integration-status.yaml for the exact 20 IDs and readiness, common-controls.yaml for owner, checks and evidence criteria. For each source: agree API scope/contract with owner; reconcile stable scope to independent CMDB; collect readonly via approved credential; test success/negative/timeout/pagination; minimize data; verify attestations and timestamp; persist canonical normalized JSON with original evidence hash in protected storage; independently review before relying. No real Box API or internal architecture assumed.
## Evidence integrity
Advanced files use SHA-256 manifests with exact file-set verification and source/policy digests. Manifest integrity does not establish source authenticity; sign and retain externally. Prior SLA state is included in the manifest; protect the ledger against timestamp tampering. Use separate credentials for writers/readers, retention policy and audit logs. No audit sign-off or live claims are produced.
## Production go/no-go
No-go until current tool versions/signatures and dependency/provider locks reviewed; scans and OPA/Terraform runs verified; WIF denial tests for fork, alternate branch/repo/workflow, unapproved environment; full effective IAM coverage; authenticated source integrations; verified release artifacts and independent approvals; legal scope and risk appetite signed; retained evidence and recovery tested. Verify 20/20 control populations plus independent sample. Use actual production deployment identity only through separately approved architecture.
