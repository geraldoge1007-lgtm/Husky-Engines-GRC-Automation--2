
<h1 align="center">Gerald Onyekwe</h1>

<h3 align="center">
GRC & Controls Automation Engineer
</h3>

<p align="center">
Cloud Security | DevSecOps | AI Governance
</p>

<p align="center">
CISA | CCSK | CMMC CCP | CMMC CCA | Security+ | PenTest+
</p>

<p align="center">
  <a href="YOUR_LINKEDIN_URL">
    <img src="https://img.shields.io/badge/LinkedIn-Connect-0077B5?style=for-the-badge&logo=linkedin" />
  </a>
  <a href="YOUR_GITHUB_URL">
    <img src="https://img.shields.io/badge/GitHub-Portfolio-181717?style=for-the-badge&logo=github" />
  </a>
</p>

I design, build and automate security and compliance controls through code: Python, PowerShell, cloud security across GCP, AWS and Azure, DevSecOps pipelines, continuous compliance monitoring and AI security governance.

I translate regulatory requirements into scalable, testable engineering controls that support secure software delivery and audit readiness.

I have 6+ years of experience in cybersecurity and controls automation across technology, financial services and healthcare. I hold CISA, CCSK, CMMC Certified Professional (CCP), CMMC Certified Assessor (CCA), Security+ and PenTest+ certifications, alongside a Master's degree in Mechanical Engineering from the University of Hertfordshire.

My portfolio focuses on practical GRC engineering projects that demonstrate how to identify risks, design controls, automate testing, collect audit evidence and continuously monitor control effectiveness.

---

<p align="center">
  <b>Engineering Security. Automating Compliance. Enabling Trust.</b>
</p>





# Husky Engines · Advanced GRC Automation Engineering Portfolio
**Fictional end-to-end enterprise SaaS lab, Aligned by domain, internal systems.** No cloud resources created, no GitHub account modified, no production assurance. All 20 source risk/control IDs retained.

## Husky Engines Case Study

**Difficulty level — Advanced**

Husky Engines is a fictional autonomous vehicle company with global operations. Its vehicles haul freight and medical shipments. It serves government customers and sells autonomous driving systems to fleets overseas. The company needs to know which commitments it can stand behind while keeping the business moving.

### Your assignment

Empire State Assurance Agency has hired you to help Husky Engines understand what it owes its customers, contractors, and other stakeholders and close the gaps you find. Interim CEO Marcus Hale wants to know what you’d fix first and how you’d prove the fix works. You have room for one hire and about $150,000 for tools. AI development must continue while you work.

Start by mapping what Husky does, what data it handles, and what it has agreed to do. Assess which government contract terms, AI governance obligations, and privacy laws may apply, including HIPAA, PIPEDA, CCPA, and POPIA. Distinguish applicable obligations from stakeholder requests and explain your scope decisions.

**Think like an analyst, build like an engineer, and test like an auditor.** Use the CISO’s priorities as a starting point, then compare them with what you find in the systems and evidence. What would you flag? What would you fix first? What evidence supports your priority and would show that the fix works?

### Choose your role

- **Auditor** — Test whether a control works and document the evidence behind your conclusion.
- **GRC engineer** — Turn a policy requirement into an automated control check.
- **Analyst** — Examine the evidence and prioritize the risks that need attention first.
- **Security engineer** — Build and test a fix for a gap you uncover.

Choose what to investigate and what to deliver. Keep the stakes in view. If an unmanned truck carrying a medical shipment failed or behaved unexpectedly on the highway, what would you do, and which controls and evidence would you rely on?

## Start here
1. Extract the outer ZIP. In VS Code open only the inner husky-engines-grc-automation folder.
2. Read [Advanced Windows and GitHub lab](docs/ADVANCED-WINDOWS-LAB.md), [integration contract](docs/ADVANCED-INTEGRATIONS.md), [traceability](docs/ADVANCED-TRACEABILITY.md), [validation](docs/ADVANCED-VALIDATION.md).
3. Review [20-control integration readiness](governance/advanced/integration-status.yaml) and [common catalog](governance/advanced/common-controls.yaml).

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m advanced validate
& $py -m unittest discover -s tests -v
& $py -m advanced run --scenario mixed --out out/advanced-mixed
& $py -m advanced verify out/advanced-mixed
Start-Process (Resolve-Path out/advanced-mixed/dashboard.html)
```

Expected mixed 4 PASS, 8 FAIL, 4 ERROR, 4 UNASSESSED. Passing fixture has 20 PASS (claims only). Open sample-output/advanced-mixed/dashboard.html for a pre-generated example. No production gate is authorized. Review and pin outstanding mutable action refs and dependencies; the GCP WIF job refuses authentication until its action refs are pinned. Do not apply Terraform. Read original README below for preserved labs.

---

# Husky Engines | GRC Automation Engineering Portfolio

A **simulation-only** continuous-compliance project based on *Husky Engines End-to-End GRC Engineering Project*, Empire State Assurance Agency, 53 pages. All 10 risk records, 10 control domains and 8 lifecycle stages are represented. No authorized enterprise systems or production credentials are required. Nothing deploys vehicle software or cloud resources.

## Quick start (Windows PowerShell)

Extract the ZIP, open its inner `husky-engines-grc-automation` folder in VS Code, then open a PowerShell terminal in that folder. Install Python 3.12 first. No activation or execution-policy changes required.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m grc validate
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m grc run --scenario mixed --out out/mixed
.\.venv\Scripts\python.exe -m grc verify out/mixed
Start-Process (Resolve-Path out/mixed/dashboard.html)
```

Expected demo: CTL-002, CTL-005, CTL-006 PASS; CTL-003, CTL-007–010 FAIL; CTL-001 and CTL-004 ERROR. Error means unavailable, stale or incomplete evidence, not a passing control. See `sample-output/mixed/dashboard.html` for the already generated result. Outputs are immutable-by-convention: select a new empty output directory for each run.

```powershell
.\.venv\Scripts\python.exe -m grc run --scenario passing --out out/passing --enforce
.\.venv\Scripts\python.exe -m grc verify out/passing
.\.venv\Scripts\python.exe -m grc.remediation out/mixed
```

The default assessment date is deliberately fixed at **2026-01-15 12:00 UTC** to make fabricated snapshots reproducible. Actual execution timestamp is distinct. To test staleness, change `--as-of`. Do not confuse the illustrative snapshot with today's real status. `--enforce` exits 1 if any test is nonpassing; default reporting exits 0 after generating reports, even when controls fail.

## Repository map

| Path | Purpose |
|---|---|
| governance/ | Risk register, control library, framework mappings, applicability and planning |
| grc/ | Python engine, CLI, loopback API mock, dry-run remediation |
| fixtures/ | Two complete sets of simulated normalized API snapshots and AI release fixtures |
| policies/ | Rego AI release and IAM policies plus tests |
| tests/ | Python automated tests |
| .github/workflows/ | CI, scheduled assessment, OPA, manual issue creation, Terraform validation |
| .github/ISSUE_TEMPLATE/ | Finding and exception templates |
| exceptions/register.yaml | Three case-study exceptions and monitoring states |
| infrastructure/aws-evidence/ | Non-deploying example of secure storage |
| sample-output/ | Locally generated reports and dashboard, integrity manifests and issue preview |
| docs/ | Full implementation guide, eight-stage traceability, integration contract, validation results |

## Architecture

```mermaid
flowchart TD
    A[Case requirements and approved scope] --> B[Risk register and common controls]
    B --> C[GitHub Actions]
    D[Mock API or fixture exports] --> E[Python validation and policy checks]
    C --> E
    F[OPA AI release gate] --> G[Allow next stage or block]
    C --> F
    E --> H[Normalized JSON evidence and SHA-256 manifest]
    H --> I[Dashboard and audit matrix]
    H --> J[Dry-run remediation plan]
    K[Exception register and independent reviews] --> I
    J --> L[Optional manual GitHub Issues]
```

The independent review and actual deployment enforcement mechanisms are **not** built into a live system. Rego checks simulated metadata, not authentic technical safety validation. The mock API does not access IAM, scanners, SIEM, cloud or vehicles. Regulatory applicability and residual risk require qualified human validation. The dashboard counts automated test outcomes, not certified effective controls.

## Start the hands-on labs

Read [Windows lab guide](docs/WINDOWS-LAB-GUIDE.md). See [eight-stage traceability](docs/TRACEABILITY.md), [production integration plan](docs/INTEGRATIONS.md) and [local validation results](docs/VALIDATION.md).

## Scope and permissions

- Run locally without a GitHub account, then optionally push to a **private** repository you create.
- The only workflow that writes issues requires a manual dispatch on the default branch and explicit opt-in. It only writes simulated issues. No auto-close or auto-accept.
- All workflows are training examples. Review dependencies, verify official commit SHAs (some actions use version tags), and replace placeholder CODEOWNERS entries before relying on production governance.
- Never upload sensitive production data to GitHub fixtures or ordinary workflow artifacts. Restrict permissions and use independently managed evidence storage.
- No GitHub account has been changed, and no actual production checks have been run.

Source: attached fictional case study pp. 1–53. Representative mappings (pp. 23–24); risk inputs (pp. 21–22); control design (pp. 25–30); AI governance (pp. 31–37); evidence (pp. 39–43); exceptions (pp. 43–45); reporting and roadmap (pp. 46–51).

## Box-aligned SaaS extension
See [docs/BOX-EXTENSION.md](docs/BOX-EXTENSION.md) for GCP, four-framework crosswalk, tenant isolation, AI validation, actual scanner workflow templates and SaaS reporting.
