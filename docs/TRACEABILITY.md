# Eight-stage deliverable and audit traceability

| Stage | Implemented portfolio artifacts | Human or live-system work outstanding |
|---|---|---|
| 1 Risk identification and assessment | risk-register.yaml, risk appetite, score_risk, risk-assessment.json | Validate business scope, risk owners, L/I and safety flags |
| 2 Control selection and mapping | 10 controls, explicit R↔CTL↔TST linkage, framework and regulatory catalogs | Validate applicable obligations and scope-specific mapping |
| 3 Control design | Objectives, owners, frequency, source, pass criteria/checks, failure response in control-library.yaml | Approve actual technical baselines, SLAs, safety criteria and controls |
| 4 Technical implementation | Python collector, HTTP mock, OPA policies, CI, Terraform storage example | Real authenticated APIs, release gates and deployment mechanisms |
| 5 Control testing | Python unit/integration tests, Rego tests, results per control | Actual Examine, Interview, Test, operational samples and independent retest |
| 6 Compliance automation | Daily workflow, standardized evidence, manifests, issue preview/optional writer | Dedicated monitoring, signed protected evidence, credentials, alerts |
| 7 Exception management | EXC-001–003 register, state machine, issue template, alerts in state output | Independent authorization, permitted acceptance, compensating evidence and notifications |
| 8 Audit documentation | Audit CSV, dashboard HTML, JSON, Markdown summary, findings, roadmap | Formal assessment report, management response and independent audit |

## Assessment plan

Scope: fictional vehicle, AI, IAM, privacy, logistics, supplier, development and monitoring domains. Fixed simulated snapshot date 2026-01-15; test all two mock assets per domain. No production systems accessed. Criteria: approved requirements represented by test subset in catalog. Record gaps, do not overstate results.

| Test | Examine | Interview | Test / expected behavior | Evidence |
|---|---|---|---|---|
| TST-001 | PKI, segmentation diagrams, signed update records | Vehicle engineering | Check valid cert/baseline/signature; only in isolated facility | CTL-001.json |
| TST-002 | Registry, lineage, signed safety tests | AI and independent safety | Deny missing/false check; test deployment bypass/outage separately | CTL-002.json, OPA decision |
| TST-003 | IAM roles, authentication enforcement, approvals | IAM | MFA, authorization, least privilege, review; no empty populations | CTL-003.json |
| TST-004 | Sensitive inventory, encryption, privacy review | Privacy | Data protection flags; missing field yields ERROR | CTL-004.json |
| TST-005 | Executed clauses, applicability decisions | Legal, contracts | Validate mapped owner, disposition and current evidence | CTL-005.json |
| TST-006 | Pipeline, SBOM and artifact signature | DevSecOps | Gate on mandatory scan and provenance result | CTL-006.json |
| TST-007 | Complete scan and asset inventory | Security engineering | Validate configuration and approved SLA, retest corrections | CTL-007.json |
| TST-008 | Critical supplier assessments, contracts | Procurement | Validate approved current assessment and treatment | CTL-008.json |
| TST-009 | BIA, backups, restore evidence | Continuity | Validate approved recovery metrics; controlled restore | CTL-009.json |
| TST-010 | Log source inventory, detection and incidents | SOC | Validate telemetry, detection and response; approved synthetic exercise | CTL-010.json |

Python tests cover every boolean field with pass, false, missing, null and wrong type. Extra tests exercise completeness, timestamps, scope, duplicates, unavailable input and identity. Rego tests target CTL-002 and CTL-003; OPA and real deployment tests are separate from Python tests.

## Findings and corrective action

Use each stable finding ID and trace it to risk/control/test, source digest, policy version and workflow/run. Owners evaluate severity with actual impact, set approved SLA, document root cause and corrective action, record compensating controls and retest. A repeated failure reuses the ID; a passing independent test is necessary but not sufficient for authorized closure. No automatic closing or residual risk reduction is implemented. A separate passing fixture is not evidence of remediation.

### Manual independent retest record

- Finding ID / risk / control:
- Prior condition and criteria:
- Remediation commit or change ID:
- Scope and sampling population:
- Independent reviewer identity and conflict-of-interest check:
- Test steps and expected / actual outcomes:
- Evidence hashes, storage URI and timestamp:
- Remaining limitations and residual risk proposal:
- Management disposition and authorized closure:

## Audit interpretation

The mixed run report: 3 PASS, 5 FAIL, 2 ERROR. It measures automated subset checks only. The source PDF's *separate illustrative* 60% effectiveness figure is not copied as an actual result. Mean inherent case score = 17.5; mean target = 6.7; 61.7% projected ordinal reduction, not verified loss reduction. Current residual remains unassessed for all risks. Independent assessor must review completeness, sampling, design and operating effectiveness and management's response before reporting assurance.

## 90-day program and tooling

See governance/implementation-roadmap.yaml for budget and phases. USD 150k allocation from the case, no vendor quotes. Salary separate; one additional GRC Automation Engineer will coordinate and integrate, not substitute for qualified safety engineering, Legal and independent audit. AI development stays active in isolated environments; prohibited production promotion stays blocked.
