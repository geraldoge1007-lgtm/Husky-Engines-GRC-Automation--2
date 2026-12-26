# Box-aligned Enterprise SaaS extension

Retains the original Husky Engine project; adds fictional SaaS risks and implementation examples. No claim about Box's internal architecture or certification.

## Offline
Run from repository root in Windows PowerShell with Python 3.12:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m saas.report --scenario mixed --out out/saas-mixed
.\.venv\Scripts\python.exe -m grc verify out/saas-mixed
.\.venv\Scripts\python.exe -m grc.remediation out/saas-mixed
Start-Process (Resolve-Path out/saas-mixed/dashboard.html)
```
Mixed: 1 PASS, 2 FAIL, 7 UNASSESSED; passing: 3 PASS, 7 UNASSESSED. All results are subset checks. With --enforce, neither passes a whole-program gate. Original project still runs via python -m grc.

## Actual security scanners
The SaaS security scanning workflow invokes Bandit, pip-audit, Checkov and Trivy secret scan on PRs. It was authored, not executed in GitHub. Install and verify versions/checksums, lock transitive dependencies, pin third-party actions to reviewed SHAs and test the workflow before use. Scanner vulnerabilities/outages fail rather than silently pass. Trivy reports may contain secret matches; no raw secret report is uploaded. Run scanner jobs on a private disposable repository and configure required checks for main. A passing scan is not proof of complete security.

## GCP
Read-only sandbox workflow requires approved GCP project and explicitly inventoried bucket; environment gcp-sandbox, reviewer and branch restrictions, and workload identity federation. Configure environment vars GCP_WIF_PROVIDER, GCP_EVIDENCE_SA, GCP_PROJECT, GCP_TEST_BUCKET, GCP_BUCKET_REGION, GCP_VERTEX_REGION. Use a dedicated least-privileged identity with storage.buckets.get, storage.buckets.getIamPolicy for approved bucket and aiplatform.models.list on authorized project/location. Restrict identity federation by numeric owner/repository IDs, default branch and trusted workflow/environment claims. No service account key. Ensure APIs enabled and authorized scope, use synthetic data only. Optional local ADC: gcloud auth application-default login; use approved sandbox identity. Then pip install -r saas/requirements-cloud.txt and run python -m saas.cloud_collect --project PROJECT --bucket BUCKET --region US --vertex-region us-central1 --out out/gcp/evidence.json. Optional --kms requires an exact approved CMEK key. Scope is explicitly named resources, not full cloud inventory or inherited effective IAM. Model registry list only: validation stays UNASSESSED. No authenticated live run, no bucket provisioned and no Vertex AI inference performed in this package.

## Remediation
Original remediation CLI supports dry-run for generated SaaS findings. An explicit --apply with approved repository creates simulated issues only; no automatic closure or risk acceptance. Require independent retest and verified evidence, and add SLA tracking and delivery integration for production.

## Validation
20 Python tests passed locally (16 original, 4 added). Both SaaS fixture reports and their integrity checks passed as expected. YAML syntax structure parsed, but no hosted workflow, scanner, GCP, Vertex, OPA or Terraform execution was performed. No assertions of complete control effectiveness.

The new daily SaaS continuous-compliance workflow generates a simulated report, integrity manifest and remediation preview; its final job deliberately fails on any FAIL or UNASSESSED outcome rather than calling incomplete coverage compliant. The new GCP Terraform validation workflow does fmt, init without backend and validate on PRs; no cloud resource is deployed.
