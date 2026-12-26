# Windows PowerShell + VS Code implementation guide

## Lab 0 — setup (beginner)

Install Git, Python 3.12, and VS Code from their official download pages. Optionally install GitHub CLI, OPA v1 (case-study version 1.0.0), and Terraform 1.10.5. Reopen PowerShell after installing; verify:

```powershell
git --version
py -3.12 --version
code --version
gh --version
opa version
terraform version
```

The last three are optional for Python-only labs. Verify downloads and publisher checksums; version choices are lab examples, not a current security-patch recommendation. Official references: https://git-scm.com/download/win, https://www.python.org/downloads/windows/, https://code.visualstudio.com/, https://cli.github.com/, https://www.openpolicyagent.org/docs, https://developer.hashicorp.com/terraform/install.

Extract via Explorer (Extract All), then open the inner repository folder in VS Code (File > Open Folder). Select Terminal > New Terminal and ensure the shell is PowerShell. Confirm `Get-Location` and `Get-ChildItem -Force` show README and .github. Create the virtual environment:

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m grc validate
```

If Python isn't recognized, reopen VS Code or repair the Python launcher installation. If the pip download is restricted, use an approved package mirror. Avoid global execution-policy changes; invoking the venv executable directly works without activation. Use VS Code's Python extension if desired and select the .venv interpreter.

## Lab 1 — Risk as Code (beginner)

Open governance/risk-register.yaml and risk-appetite.yaml. Risk score = likelihood × highest credible impact. Critical 20–25, High 12–19, Moderate 6–11, Low 1–5. A credible catastrophic safety flag triggers escalation independently. All case-study current residual scores are null until verified; never calculate residual as a percentage of automated checks passed.

```powershell
& $py -m grc run --scenario mixed --out out/lab1
Get-Content out/lab1/risk-assessment.json
```

Inspect R-002; expected 20/25, target 5, current residual null. On a local lab branch, change likelihood from 4 to 3 and rerun to out/lab1-change. Verify score 15 and mandatory safety escalation still true. Restore the original value. Use qualified owner input before changing real risks.

## Lab 2 — Control library and framework mapping (intermediate)

Review control-library.yaml and framework-mappings.yaml. Find CTL-003, TST-003 and R-003. Follow IA-2 and A.8.5 references; the mappings are representative, not evidence of every requirement. Try deleting a mapping record in a temporary copy, run validate, observe a nonzero exit and restore. Review regulatory-applicability.yaml; all legal decisions are pending. Add actual clause ID, jurisdiction, system scope, status, approval and evidence references only after Legal substantiates applicability. The CTL-005 fixture is a simulated approved subset, not the live proposed obligation register.

## Lab 3 — Python and simulated API integration (intermediate)

```powershell
& $py -m grc.mock_api --port 8765
```

Open another PowerShell terminal in the same folder:
```powershell
$py = ".\.venv\Scripts\python.exe"
Invoke-RestMethod http://127.0.0.1:8765/mixed/CTL-003.json
& $py -m grc run --scenario mixed --api-port 8765 --out out/api
Get-Content out/api/CTL-003.json
```

Expected CTL-003 = 50%, one failing asset. This validates transport and normalized schema, not real IAM. Stop the server using Ctrl+C. Repeat in a fresh directory with server stopped to see errors. The source is restricted to loopback, with no credentials.

Experiment with a copied fixture: remove a check, change expected_count, edit collected_at, or introduce a duplicate asset ID. Verify ERROR, not PASS. Restore fixtures. See docs/INTEGRATIONS.md for API adapter requirements.

## Lab 4 — OPA/Rego governance (advanced)

```powershell
opa test policies/ -v --fail-on-empty
opa eval --format=pretty -d policies/ai_release.rego -i fixtures/release.json "data.husky.ai_release.allow"
opa eval --format=pretty -d policies/ai_release.rego -i fixtures/release-denied.json "data.husky.ai_release.deny"
opa eval --fail -d policies/ai_release.rego -i fixtures/release-denied.json "data.husky.ai_release.allow == true"
$LASTEXITCODE
opa eval -d policies/iam.rego -i fixtures/mixed/CTL-003.json "data.husky.iam.allow"
```

Expected: first release allows, second reports failed safety check and exits nonzero; IAM denies mixed snapshot. Unit tests cover present, missing, false, incorrect type, identity and absent data. Rego only evaluates metadata, not source completeness/freshness in the IAM rule; Python validates scope and freshness. Integrate independently signed and artifact-bound data in production, never developer-authored booleans. Gate bypass and service outage require integration tests beyond Rego.

## Lab 5 — Test and audit

```powershell
& $py -m unittest discover -s tests -v
& $py -m grc run --scenario passing --out out/lab5-good --enforce
$LASTEXITCODE
& $py -m grc run --scenario mixed --out out/lab5-bad --enforce
$LASTEXITCODE
& $py -m grc verify out/lab5-bad
Start-Process (Resolve-Path out/lab5-bad/dashboard.html)
Import-Csv out/lab5-bad/audit-matrix.csv | Format-Table
```

Expected good 0, bad 1. Check evidence scope, timestamps, policy and engine hashes, and findings. Edit a copy of summary.md and verify mismatch; SHA-256 manifest is not a signature or trusted timestamp. Do Examine, Interview and Test; collect manual evidence separately and get an independent retest.

## Lab 6 — GitHub repository setup (only when you decide to publish)

This ZIP is not published. The following are user-controlled steps; they create remote resources only if you execute them. Keep it private; never upload sensitive data. Review .gitignore and the git diff first.

```powershell
git init -b main
git add .
git status
git commit -m "Build Husky Engines simulation GRC portfolio"
gh auth login
gh auth status
gh repo create husky-engines-grc-automation --private --source . --remote origin --push
```

If git asks for identity, configure your own name and email (prefer GitHub no-reply email if appropriate). If repository already exists, do not overwrite it: use a different name or carefully configure its remote after review. You can alternatively create an empty private repository in GitHub and use its supplied HTTPS remote.

```powershell
git switch -c lab/control-change
# edit a non-sensitive simulation file
git add governance/
git commit -m "Update simulated control documentation"
git push -u origin lab/control-change
gh pr create --fill
```

Review the pull request and Actions checks. On GitHub, open Actions > Portfolio CI: inspect run logs and simulated-ci-evidence artifact. If workflow not triggered, confirm Actions enabled and files reside under .github/workflows on the intended branch.

## Lab 7 — CI/CD and continuous compliance (advanced)

In Actions, run Continuous compliance (simulation) manually with passing, then mixed. Mixed intentionally ends red after uploading evidence. Scheduled workflow uses the mixed fixed scenario once daily at 06:17 UTC; schedule may run late or be disabled by platform settings. It is a point-in-time simulation, not monitoring real systems. Use dedicated SIEM for continuous detection.

Run AI release policy lab with deny_demo false, then true; deny run should fail. Inspect simulated-ai-gate artifact. Terraform workflow initializes providers and validates without deployment. SHA-pinned common actions and version-tag OPA/Terraform setup actions require independent pin verification before enterprise use; tags in these demos are not production-safe. Review licenses and supported capabilities for your plan.

In repository Settings → Rules → Rulesets (or branch protection), configure main to require pull requests, approved reviews, required CI checks, and no unapproved bypasses. On an organization, activate and adapt CODEOWNERS with real teams, require code-owner review, dismiss stale reviews and restrict policy/workflow edits. Create a production environment with independently enforced reviewer approvals only if plan supports it. This lab has no deploy job; in a real release repository require protected checks at the actual deployment path, tie them to exact artifact digests, block when validation unavailable, and prohibit self-approval. Consult https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions and https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets.

## Lab 8 — Terraform and software supply chain (advanced)

```powershell
Push-Location infrastructure/aws-evidence
terraform fmt -check
terraform init -backend=false
terraform validate
Pop-Location
```

Do NOT apply: object lock affects deletion and costs. No AWS credentials needed for format/validation (provider download needed). A live deployment requires approved account, KMS key, retention, RBAC, logging and change authorization. For real software, integrate SAST, SCA, secret scanning, SBOM and signature validation. CTL-006 fixtures contain normalized simulated results, not actual scans of a vehicle product. See integration plan.

## Lab 9 — Remediation and exceptions (advanced)

```powershell
& $py -m grc.remediation out/lab5-bad
Get-Content out/lab5-bad/exception-status.json
```

Review the preview. After you explicitly decide to allow test issues, select Actions > Remediation lab > Run workflow, create_issues = false for dry-run; true only to create/reopen simulated issues on the default branch. Repeating a run should reuse exact finding markers instead of duplicates; concurrency is scoped to the workflow; external writers need centralized locking. No auto-closure. Open a GitHub Project and add fields Risk, Control, severity, deadline, owner, exception, retest and status. Move through Identified → In progress → Pending retest → Verified closed. Assign real users manually after owner authorization.

EXC-001 and EXC-003 pending, EXC-002 rejected. To practice expiry logic, copy the approved fixture in tests/test_engine.py into a temporary register and use an appropriate as-of date. Required approver roles and unique reviewer refs, verified compensation and maximum duration are evaluated; no simulated approvals authenticate actual humans. Expired exceptions escalate, do not suppress failed controls. Notification delivery is not configured. Use the status output to schedule reminders with an approved enterprise ticket integration.

## Lab 10 — Executive review and portfolio demonstration

Show the case-study risk register, GitHub Action, audit matrix, failing controls, finding dry-run, OPA deny gate and dashboard. Then show the passing scenario, which is a separate simulation, **not** actual remediation. Explain that passing automated subset checks cannot alone prove full operating effectiveness.

Deliver: scope and limitations, assessment plan, results and corrective actions, independent review and approved residual risks, unresolved items, roadmap and budget. Only claim work you performed. Keep generated personal portfolio data simulated.

### Troubleshooting

| Symptom | Resolution |
|---|---|
| Output directory not empty | Choose fresh out/lab-N; do not overwrite evidence |
| Mixed workflow red | Expected negative results; inspect uploaded evidence |
| OPA not found | Install approved OPA v1 binary and add to PATH |
| Terraform init fails | Use approved registry access/mirror; no apply |
| GitHub actions blocked | Review plan/organization policy and action authorization |
| Issues not created | Confirm explicit opt-in, default branch and issues permission; dry-run default |
| API output all errors | Confirm loopback server running and correct port; fail closed |
| Artifact unavailable | Check run upload logs and retention; in production use approved storage |
