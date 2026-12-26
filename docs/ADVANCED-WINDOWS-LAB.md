# Advanced GRC automation engineer: Windows + VS Code + GitHub
**Fictional lab · synthetic data · no cloud deployments.** Work in the inner repository folder only; preserve the sibling original ZIP separately.

## 0. Engineer responsibilities and trust boundaries
Risk owners set appetite and treatment; compliance/legal validate applicable obligations; control owners design and fix; DevSecOps protects pipelines; independent assurance validates scope, evidence and closure. Use synthetic fixtures with untrusted PR jobs; no secrets in PRs. Protected main and approved environments execute optional read-only sandbox jobs. External reports need independent authenticated inventory, signed upstream evidence, timestamps and protected retention. No automated risk acceptance or actual vehicle/model promotion.

## 1. Beginner: local setup
Install Git, Python 3.12, VS Code and optionally GitHub CLI, Terraform, OPA and Google Cloud CLI from official publishers. Extract the outer ZIP, open husky-engines-grc-automation in VS Code (File > Open Folder), then Terminal > New Terminal (PowerShell).

```powershell
git --version
py -3.12 --version
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m advanced validate
& $py -m unittest discover -s tests -v
& $py -m advanced.workflow_guard
```
No activation, admin access or execution policy changes required. A missing PyYAML package means install dependencies in this venv. Workflow checker reports mutable action tags; strict mode intentionally refuses them pending SHA review.

## 2. Intermediate: all 20 controls
```powershell
& $py -m advanced run --scenario passing --out out/advanced-passing --enforce
& $py -m advanced verify out/advanced-passing
& $py -m advanced run --scenario mixed --out out/advanced-mixed --enforce
$LASTEXITCODE # expected 1
& $py -m advanced verify out/advanced-mixed
Start-Process (Resolve-Path out/advanced-mixed/dashboard.html)
Import-Csv out/advanced-mixed/audit-matrix.csv | Format-Table
Get-Content out/advanced-mixed/issue-preview.json
```
Expected: passing 20 PASS, mixed 4 PASS / 8 FAIL / 4 ERROR / 4 UNASSESSED. The expanded fixtures test normalized claims, not live systems. All sample timestamps are fixed at 2026-01-15 for reproducibility. Use fresh output directories. The original commands in WINDOWS-LAB-GUIDE.md remain usable.
Modify a copy of a fixture: flip a Boolean, remove a field, duplicate an asset, change collected_at to stale, delete the file. Predict status, run with separately approved inventory, verify the output. Do not edit the original evidence to make tests pass.
For approved changes to original governance use a feature branch, edit canonical YAML/JSON, run python -m advanced.catalog to regenerate both projections, review git diff and run tests.
### SLA aging and verification
```powershell
& $py -m advanced run --scenario mixed --as-of 2026-01-17T12:00:00Z --prior out/advanced-mixed --out out/advanced-aged
& $py -m advanced verify out/advanced-aged
```
Snapshots age and may become ERROR; the first-seen ledger persists from the prior bundle. Schedule/CI jobs use fresh ledgers; durable scheduled aging requires pulling the last independently retained approved bundle and passing --prior. Do not commit sensitive ledgers. An exception cannot make a failed result pass. Risk/exception severity and SLA timings are proposed.

## 3. GitHub: private repository (manual, only after authorization)
In Chrome, sign into your own GitHub account; create a new private repository called husky-engines-grc-automation, without initial README. If an existing repository exists, inspect it before publishing; never overwrite unrelated branches. An independent owner should review access, source PDF and source report privacy first. Do not copy the sibling source-originals directory into the repository.
Use Git credential manager or gh auth login in a local PowerShell terminal; do not paste tokens in chat or commit them.
```powershell
git init -b main
git status --short
git add .
git diff --cached --stat
git diff --cached --check
git commit -m "Add validated fictional GRC engineering lab"
git remote add origin https://github.com/YOUR-OWNER/husky-engines-grc-automation.git
git push -u origin main
```
Commands are for a *new empty repository* only. Replace YOUR-OWNER with your own account/org. Configure GitHub Actions default read-only permissions; do not allow Actions to approve pull requests. For main configure PR review, CODEOWNERS, stale approval dismissal, no force pushes or bypass, required checks for Portfolio CI and Advanced GRC portfolio / verify-lab, and validated scanner/OPA/IaC jobs. Replace placeholder CODEOWNERS teams with actual authorized owners. Private-repo plan may restrict rulesets/environments; do not rely without verifying. Do not make expected failing scheduled simulation a required PR check.
Actions tab: observe first CI run, review logs, download artifact ZIP, extract and run advanced verify on report subfolder. Expected intentionally failing monitor is not pipeline malfunction. Failure to acquire evidence must never be ignored.
Create protected environments remediation-approval and gcp-sandbox with independent reviewers, main-only deployment branch and restricted bypass. Only after reviewing evidence explicitly dispatch remediation.yml create_issues=true; it only creates/reopens original synthetic findings. Advanced issue previews are read-only and include SLA; no advanced issue publisher or auto-closure.

## 4. Security gates: OPA, scans, Terraform
```powershell
opa test policies/ -v --fail-on-empty
opa eval --fail -d policies/ai_release.rego -i fixtures/release.json "data.husky.ai_release.allow == true"
opa eval --fail -d policies/ai_release.rego -i fixtures/release-denied.json "data.husky.ai_release.allow == true"
$LASTEXITCODE # expected nonzero
terraform -chdir=infrastructure/gcp-storage fmt -check
terraform -chdir=infrastructure/gcp-storage init -backend=false
terraform -chdir=infrastructure/gcp-storage validate
terraform -chdir=infrastructure/gcp-wif fmt -check
terraform -chdir=infrastructure/gcp-wif init -backend=false
terraform -chdir=infrastructure/gcp-wif validate
```
No terraform apply; initialization downloads dependencies. Review provider lockfiles and approve before committing. Existing AWS template is also validation-only.
Optional approved local scanner installation in a separate virtual environment: Bandit, pip-audit, Checkov, Trivy. Run bandit -r grc saas advanced -ll; pip-audit -r requirements.txt; checkov -d infrastructure/gcp-storage --framework terraform; trivy fs --scanners secret --exit-code 1 . Do not upload raw secret matches. Review findings, never disable checks simply to make CI green. Pin scanner versions/transitive hashes and action SHAs before relying on workflows; source action tags remain explicitly flagged. See official GitHub secure use guidance: https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions.

## 5. Advanced: sandbox authentication and GCP/Vertex
Obtain written approval, a dedicated test project and existing bucket, approved CMEK, no real customer data. WIF design under infrastructure/gcp-wif restricts numeric owner and repo IDs, main, manual dispatch, environment and specific workflow; administrator must validate and configure separately. Never create long-lived service account keys. In GitHub Settings > Environments, gcp-sandbox, set GCP_WIF_PROVIDER, GCP_EVIDENCE_SA, GCP_PROJECT, GCP_TEST_BUCKET, GCP_BUCKET_REGION, GCP_VERTEX_REGION, GCP_APPROVED_KMS; set repository variable ENABLE_GCP_SANDBOX=true only after SHA review. The workflow explicitly refuses its mutable auth action tag until replaced by an independently verified full commit SHA. Verify all other action pins and dependency locks. Dispatch only on protected main.
OIDC requests short-lived GitHub identity; GCP validates claims; service account impersonation has scoped metadata permissions. No object contents, inference or writes. Cloud Storage direct bucket IAM is not effective inherited IAM; Vertex registry listing is not model evaluation. An external collector output must not be advertised as full control PASS.
Optional equivalent local sandbox read only (administrator-approved ADC):
```powershell
& $py -m pip install -r saas/requirements-cloud.txt
gcloud auth application-default login
& $py -m saas.cloud_collect --project APPROVED-PROJECT --bucket APPROVED-BUCKET --region US --vertex-region us-central1 --kms APPROVED-CMEK-RESOURCE --out out/gcp/evidence.json
gcloud auth application-default revoke
```
Vertex governance: stage an isolated model artifact, sign artifact and evaluation records via organizational signing infrastructure; verify identities/attestation externally; test tenant-aware retrieval, canaries, leakage, ground truth, safety, approval and rollback for the exact digest. Local policy only accepts simulation, never a live release. Do not deploy vehicle software or models.

## 6. Advanced: API evidence adapters
One generic read-only HTTPS GET adapter is implemented; actual source-specific TLS origin, OAuth scopes, pagination, independent inventory, field normalization and signature validation must be established by each source owner. See ADVANCED-INTEGRATIONS.md. Export format is distinct from the synthetic fixture environment. Use protected secret injection, not command-line tokens or repo files. Run with explicit present UTC timestamp and fresh output path. No arbitrary untrusted endpoint or redirected request.
## 7. Audit readiness
Archive sealed bundle to approved storage with restricted writer/reader roles, retention and independent signing. Verify expected inventory and sample actual evidence; review mapping applicability and test limits. Risk owner approves residual risk only with independent evidence. Review overdue findings weekly, report monthly. For closure record owner fix, same scope retest, independent reviewer, closure date; do not auto-close. Full coverage in the lab does not equal compliance.
