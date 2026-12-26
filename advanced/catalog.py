"""Derive the common catalog without changing the source governance IDs."""
import json
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
SA_CHECKS = [
    ["unauthorized_retrievals_zero", "regression_tests_passed", "session_binding_verified"],
    ["public_access_prevention", "uniform_access", "approved_region", "kms_policy_met", "no_public_principal"],
    ["privileged_roles_authorized", "independent_review_current", "no_unapproved_keys", "short_lived_identity"],
    ["classification_approved", "sharing_restricted", "residency_met", "retention_met", "deletion_hold_tested"],
    ["tenant_leaks_zero", "canary_leaks_zero", "unauthorized_retrievals_zero", "evaluation_population_met", "groundedness_met", "artifact_bound", "independent_approval", "signature_verified"],
    ["sast_passed", "sca_passed", "secret_scan_passed", "iac_scan_passed", "provenance_verified", "release_approved"],
    ["inventory_reconciled", "critical_within_sla", "independent_retest_verified"],
    ["supplier_review_current", "obligations_mapped", "treatment_documented", "onboarding_approved"],
    ["backup_coverage", "restore_test_current", "failover_test_current", "rto_met", "rpo_met"],
    ["logging_coverage", "telemetry_current", "detection_validated", "response_target_met"]
]
# Proposed supplemental alignment, never a certification or applicability decision.
SOC = ["CC6.1, CC6.6", "CC8.1, CC7.1", "CC6.1, CC6.2, CC6.3", "CC6.1, CC6.7", "CC3.1, CC3.2", "CC8.1, CC7.1", "CC7.1, CC7.2", "CC9.2", "CC7.5; A1.2 if scoped", "CC7.2, CC7.3, CC7.4"]
PCI = ["7, 11 (if scoped)", "6, 11 (if scoped)", "7, 8", "3", "12 (if scoped)", "6, 11", "6, 11", "12", "12 (if scoped)", "10, 12"]
FREQ = ["per change", "daily / IaC", "daily / quarterly review", "daily / lifecycle", "per release", "per build", "daily", "onboarding / annual", "daily / exercises", "daily"]
def load_yaml(path):
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))
def derive():
    risks = {r["risk_id"]:r for r in load_yaml("governance/risk-register.yaml")["risks"]}
    maps = {m["control_id"]:m for m in load_yaml("governance/framework-mappings.yaml")["mappings"]}
    rows = []
    for c in load_yaml("governance/control-library.yaml")["controls"]:
        r = risks[c["risk_id"]]; m = maps[c["control_id"]]; i = int(c["control_id"][-3:])-1
        rows.append(dict(control_id=c["control_id"], risk_id=r["risk_id"], title=c["title"], risk_title=r["title"], owner=c["owner"], risk_owner=r["risk_owner"], likelihood=r["likelihood"], impact=r["impact"], target=r["target_residual_risk"], residual=r["current_residual_risk"], checks=c["checks"], frequency=c["frequency"], source=c["source"], evidence=c["evidence"], scope=c["scope"], requirement=c["statement"], test_id=c["test_id"], max_age_hours=c["max_snapshot_age_hours"], non_waivable=c["control_id"] in {"CTL-001","CTL-002"}, release_gate=c["release_gate"], frameworks={"nist":m["nist_800_53_rev5"],"iso":m["iso_27001_2022_annex_a"],"soc2":SOC[i],"pci":PCI[i],"additional":m["additional_alignment"]}))
    for i,r in enumerate(json.loads((ROOT/"saas/catalog.json").read_text())):
        rows.append(dict(control_id=r["control_id"], risk_id=r["risk_id"], title=r["title"], risk_title=r["title"], owner=r["owner"], risk_owner=r["owner"], likelihood=r["likelihood"], impact=r["impact"], target=r["target"], residual=r["residual"], checks=SA_CHECKS[i], frequency=FREQ[i], source=r["evidence"], evidence=r["evidence"], scope="Approved independent inventory required", requirement=r["requirement"], test_id=f"SA-T{i+1:03d}", max_age_hours=48, non_waivable=i in (0,1,4), release_gate=i in (0,1,4,5), frameworks=r["frameworks"]))
    for row in rows:
        row["inherent"]=row["likelihood"]*row["impact"]
        row["mapping_status"]="Representative / applicability pending"
    return rows

def validate(rows):
    ids={f"CTL-{i:03d}" for i in range(1,11)}|{f"SA-C{i:03d}" for i in range(1,11)}
    risks={f"R-{i:03d}" for i in range(1,11)}|{f"SA-R{i:03d}" for i in range(1,11)}
    if len(rows)!=20 or {r["control_id"] for r in rows}!=ids or {r["risk_id"] for r in rows}!=risks or len({r["test_id"] for r in rows})!=20:
        raise ValueError("Control/risk/test population mismatch")
    for r in rows:
        if not all(r[k] for k in ("owner","risk_owner","requirement","source","checks","frequency")) or len(set(r["checks"]))!=len(r["checks"]): raise ValueError("Invalid catalog")
        if not all(r["frameworks"].get(k) for k in ("nist","iso","soc2","pci")): raise ValueError("Missing mapping")
        if not all(type(r[k]) is int and 1<=r[k]<=5 for k in ("likelihood","impact")) or r["inherent"]!=r["likelihood"]*r["impact"]: raise ValueError("Invalid risk score")
    return rows

def read_catalog():
    rows=json.loads((ROOT/"governance/advanced/common-controls.json").read_text())
    if rows!=derive() or rows!=load_yaml("governance/advanced/common-controls.yaml")["controls"]: raise ValueError("Catalog drift: regenerate and review")
    return validate(rows)

if __name__=="__main__":
    rows=validate(derive())
    (ROOT/"governance/advanced/common-controls.json").write_text(json.dumps(rows,indent=2)+"\n")
    (ROOT/"governance/advanced/common-controls.yaml").write_text(yaml.safe_dump({"controls":rows},sort_keys=False),encoding="utf-8")
