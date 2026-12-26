"""Stable issue previews, persistent first-seen ledger, proposal-only exceptions."""
from datetime import timedelta
from .engine import utc
SLA={"Critical":24,"High":168,"Moderate":720,"Low":2160}
def rating(score):
    return "Critical" if score>=20 else "High" if score>=12 else "Moderate" if score>=6 else "Low"

def findings(results, prior, as_of):
    if not isinstance(prior,dict): raise ValueError("Invalid SLA ledger")
    ledger=dict(prior); output=[]
    for r in results:
        key="ADV-"+r["control_id"]
        if r["status"]=="PASS":
            if key in ledger: output.append(dict(ledger[key], state="RETEST_PENDING", control_id=r["control_id"], finding_id=key, assessment_status="PASS"))
            continue
        severity=rating(r["inherent"]); first=utc(ledger[key]["first_seen"]) if key in ledger else as_of
        if first>as_of: raise ValueError("Ledger first-seen is in future")
        # Preserve earliest due date; never restart SLA or automatically close.
        due=min(first+timedelta(hours=SLA[severity]),utc(ledger[key]["due_at"])) if key in ledger else first+timedelta(hours=SLA[severity])
        ledger[key]={"first_seen":first.isoformat(),"due_at":due.isoformat(),"severity":severity}
        output.append(dict(ledger[key],finding_id=key,control_id=r["control_id"],risk_id=r["risk_id"],owner=r["owner"],assessment_status=r["status"],state="OVERDUE" if as_of>=due else "OPEN",reasons=r["reasons"],closure="Independent retest and approval required"))
    return output,ledger

def exceptions(rows,controls,as_of):
    byid={c["control_id"]:c for c in controls}; out=[]
    for e in rows:
        state=e["status"].upper()
        c=byid[e["control_id"]]
        if c["non_waivable"] or e.get("non_waivable"): state="REJECTED_NON_WAIVABLE"
        elif state=="APPROVED":
            try:
                expiry=utc(e["expires_at"]); issued=utc(e["approved_at"])
                limit={"LOW":180,"MODERATE":90,"HIGH":30}.get(e["rating"].upper())
                approvals=e.get("approvals",[])
                if expiry<=as_of: state="EXPIRED"
                elif expiry<=issued or issued>as_of or limit is None or expiry-issued>timedelta(days=limit) or not isinstance(approvals,list) or len(set(approvals))<2 or e.get("compensating_verified") is not True: state="REVIEW_REQUIRED"
                else: state="APPROVAL_CLAIMS_UNVERIFIED"
            except (TypeError,ValueError,KeyError): state="REVIEW_REQUIRED"
        out.append({"exception_id":e["exception_id"],"control_id":e["control_id"],"state":state,"changes_control_result":False})
    return out
