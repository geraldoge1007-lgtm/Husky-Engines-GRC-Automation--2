# Eight GRC engineering stages
| Stage | Repository implementation | Assurance boundary |
|---|---|---|
| 1 Risk identification and assessment | Original governance/risk-register.yaml + saas/catalog.json; 20 IDs linked in advanced common controls; risk scoring preserved | Inherent estimates preliminary; residual unknown |
| 2 Control selection & mapping | common-controls.yaml and JSON canonical projections; NIST 800-53, ISO 27001, proposed PCI DSS 4.0.1 and SOC 2 mappings | Scope/legal applicability and rationale require approval; original mappings preserved |
| 3 Design | All 20 controls with owner, evidence, source, test, Boolean checks, cadence, release gates | Normalized claims subset; source manual checks preserved |
| 4 Implementation | Python engine, technical helpers, OPA release policies, existing GCP storage/AWS evidence Terraform + new WIF | No deployment; provider integrations and action pin reviews pending |
| 5 Control tests | Original 20 tests plus 12 advanced methods including per-control positive, negative, missing, stale and field-level checks | Local Python unit tests only |
| 6 Monitoring and evidence | Advanced CI/scheduler, optional normalized fetch, GCP sandbox workflow, JSON/CSV/HTML manifest | Hosted runs pending; live adapter not executed |
| 7 Exceptions and remediation | Original exception register and CLI; advanced SLA ledger and dry-run preview, nonwaivable and expiry rules | Independent approval, persistent retention and closure manual |
| 8 Reporting | Consolidated dashboard + audit matrix and evidence manifest; sample bundles | Lab results only; certification not established |
