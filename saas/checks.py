"""Deterministic checks for synthetic content, GCP metadata and model approval evidence."""
import hashlib
import hmac
from datetime import datetime, timezone

def authorized(session, doc):
    # Both tenant and per-document access are required. Deny missing fields.
    return bool(session.get("authenticated") is True
                and isinstance(session.get("tenant"),str) and session["tenant"]
                and isinstance(session.get("principal"),str) and session["principal"]
                and session["tenant"]==doc.get("tenant")
                and isinstance(doc.get("readers"),list)
                and session["principal"] in doc["readers"])

def retrieve(session, docs):
    return [d["text"] for d in docs if authorized(session,d)]

def storage_failures(metadata, allowed_regions, required_kms=None):
    if not isinstance(metadata,dict): raise ValueError("Missing metadata")
    fields=("pap","ubla","location","members","kms")
    if any(k not in metadata for k in fields): raise ValueError("Incomplete storage evidence")
    if not isinstance(metadata["members"],list) or any(not isinstance(x,str) for x in metadata["members"]):
        raise ValueError("Invalid IAM member list")
    failures=[]
    if metadata["pap"]!="enforced": failures.append("Public access prevention not explicitly enforced")
    if metadata["ubla"] is not True: failures.append("Uniform bucket access not enabled")
    if {"allUsers","allAuthenticatedUsers"} & set(metadata["members"]): failures.append("Public IAM principal")
    if metadata["location"] not in allowed_regions: failures.append("Location not approved")
    if required_kms and metadata["kms"]!=required_kms: failures.append("Approved CMEK missing")
    return failures

def release_failures(artifact, record, now=None):
    """Lab metadata only: digest binding is not signature or proof of reviewer identity."""
    now=now or datetime.now(timezone.utc); failures=[]
    if not isinstance(record,dict): return ["Missing evaluation"]
    if not hmac.compare_digest(hashlib.sha256(artifact).hexdigest(), str(record.get("artifact_sha256",""))): failures.append("Artifact digest mismatch")
    if not all(isinstance(record.get(k),str) and record[k].strip() for k in ("model_version","dataset_id","reviewer","developer")): failures.append("Missing identifiers")
    if record.get("reviewer")==record.get("developer"): failures.append("Review is not independent")
    if record.get("approved") is not True: failures.append("Approval missing")
    for key in ("tenant_leaks","sensitive_canary_leaks","unauthorized_retrievals"):
        if type(record.get(key)) is not int or record[key]!=0: failures.append(key)
    if type(record.get("evaluation_cases")) is not int or record["evaluation_cases"]<100: failures.append("Insufficient lab evaluation population")
    if type(record.get("groundedness")) not in (int,float) or not 0.90<=record["groundedness"]<=1: failures.append("Groundedness below lab threshold")
    try:
        issued=datetime.fromisoformat(record["evaluated_at"].replace("Z","+00:00"))
        age=(now-issued).total_seconds()/3600
        if not 0<=age<=168: failures.append("Evaluation stale or future")
    except (KeyError,TypeError,AttributeError,ValueError): failures.append("Invalid evaluation date")
    return failures
