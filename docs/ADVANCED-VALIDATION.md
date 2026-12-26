# Validation record
Execution date: 2026-12-26. Python 3.12.16, PyYAML 6.0.3, local isolated Linux workspace. Source artifacts preserved; no GitHub writes, credentials, cloud resources or deployments.
| Validation | Result |
|---|---|
| Common catalog regenerated and validated | 20 risks, controls, test IDs, 4 framework fields |
| Python unittest discover | 32 methods passed (20 original + 12 advanced), including all 20 positive/negative/missing/stale subcases and per-check negative/missing subcases |
| Python compileall | Passed |
| Advanced passing with enforcement | 20 PASS, exit 0 |
| Advanced mixed with enforcement | 4 PASS, 8 FAIL, 4 ERROR, 4 UNASSESSED, expected exit 1 |
| Advanced aged report with prior manifest | Ran; due dates retained, stale evidence flagged |
| Manifest verify passing/mixed/aged | Passed; tamper and extra-file negative tests passed |
| Original governance / passing assessment / evidence verification | Passed |
| Original SaaS mixed / manifest | Generated and verified |
| Workflow YAML static guard | 10 files parsed, read-only baseline, timeouts and approval-environment presence checked; 5 mutable references flagged, advanced workflow strict check passes |
| CSV row count, HTML presence, original path preservation | Passed |
| OPA / Terraform / Bandit / pip-audit / Checkov / Trivy | Not installed in workspace; no execution claim |
| Hosted GitHub Actions, WIF, live GCP/Vertex | Not executed; authorized setup and separately verified action SHAs required |
| Source-specific enterprise API integrations | Generic HTTPS adapter mock tested; provider-specific integration and authentic evidence untested |
| Dashboard visual rendering | Static HTML generated and structure checked, not browser-tested |
See sample-output/advanced-test-log.txt and advanced-workflow-audit.txt. See source/ORIGINAL-FILE-COMPARISON.json for exact original-file comparison. Original ZIP preserved outside repository in delivery. All PASS results are synthetic normalized claims; no current residual risks assigned, no certification.
