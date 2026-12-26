"""Derive technical observations from raw minimized records, not prose attestations.
Caller must authenticate source, reconcile scope and independently verify signatures.
"""
from datetime import timedelta
from .engine import utc
from saas.checks import authorized, storage_failures, release_failures

def storage_checks(metadata, approved_regions, required_kms):
    storage_failures(metadata, set(approved_regions), required_kms)
    return {"public_access_prevention":metadata["pap"]=="enforced","uniform_access":metadata["ubla"] is True,
            "approved_region":metadata["location"] in approved_regions,"kms_policy_met":metadata["kms"]==required_kms if required_kms else True,
            "no_public_principal":not bool({"allUsers","allAuthenticatedUsers"}&set(metadata["members"]))}

def tenant_checks(cases):
    if not cases or not all(type(c.get("expected")) is bool for c in cases): raise ValueError("Test cases required")
    actual=[authorized(c["session"],c["document"]) for c in cases]
    negative=[i for i,c in enumerate(cases) if not c["expected"]]
    positive=[i for i,c in enumerate(cases) if c["expected"]]
    if not positive or not negative: raise ValueError("Both positive and negative tests required")
    return {"unauthorized_retrievals_zero":not any(actual[i] for i in negative),
            "regression_tests_passed":all(v==c["expected"] for v,c in zip(actual,cases)),
            "session_binding_verified":any(c["session"].get("tenant")!=c["document"].get("tenant") for c in cases) and not any(v for v,c in zip(actual,cases) if c["session"].get("tenant")!=c["document"].get("tenant"))}

def ai_checks(artifact,record,as_of,signature_verified=False):
    problems=release_failures(artifact,record,as_of)
    return {"tenant_leaks_zero":type(record.get("tenant_leaks")) is int and record["tenant_leaks"]==0,
            "canary_leaks_zero":type(record.get("sensitive_canary_leaks")) is int and record["sensitive_canary_leaks"]==0,
            "unauthorized_retrievals_zero":type(record.get("unauthorized_retrievals")) is int and record["unauthorized_retrievals"]==0,
            "evaluation_population_met":type(record.get("evaluation_cases")) is int and record["evaluation_cases"]>=100,
            "groundedness_met":type(record.get("groundedness")) in (int,float) and 0.90<=record["groundedness"]<=1,
            "artifact_bound":not problems, "independent_approval":record.get("approved") is True and bool(record.get("reviewer")) and record.get("reviewer")!=record.get("developer"),
            "signature_verified":signature_verified is True}

def vulnerability_checks(records, inventory, as_of, critical_hours=24):
    if not isinstance(records,list) or not isinstance(inventory,list) or not inventory: raise ValueError("Missing population")
    ids=[r["asset_id"] for r in records]
    within=True; retest=True
    for r in records:
        detected=utc(r["detected_at"])
        if detected>as_of: raise ValueError("Future detection")
        if r["severity"]=="Critical":
            fixed=utc(r["fixed_at"]) if r.get("fixed_at") else as_of
            if not detected<=fixed<=as_of: raise ValueError("Invalid fix timestamp")
            within &= fixed-detected <= timedelta(hours=critical_hours)
        if r.get("fixed_at"): retest &= r.get("independent_retest") is True
    return {"inventory_reconciled":len(set(ids))==len(ids) and set(ids)==set(inventory),"critical_within_sla":within,"independent_retest_verified":retest}
