"""Produce a truthful coverage report and remediation preview. Never marks untested controls PASS."""
import argparse,csv,hashlib,html,json
from datetime import datetime,timezone
from pathlib import Path
from .catalog import load,validate,classify
from .checks import storage_failures,retrieve,release_failures
from grc.engine import manifest

def run(out,scenario):
    if out.exists() and any(out.iterdir()): raise ValueError("Use fresh output folder")
    out.mkdir(parents=True,exist_ok=True)
    rows=load();validate(rows); results=[]
    now=datetime(2026,1,15,tzinfo=timezone.utc)
    good=dict(pap="enforced",ubla=True,location="US",members=["serviceAccount:lab"],kms="approved")
    if scenario=="mixed": good["pap"]="inherited"
    artifact=b"synthetic model"; rec=dict(artifact_sha256=hashlib.sha256(artifact).hexdigest(),model_version="v1",dataset_id="synthetic-1",reviewer="independent",developer="builder",approved=True,tenant_leaks=0,sensitive_canary_leaks=0,unauthorized_retrievals=0,evaluation_cases=100,groundedness=.95,evaluated_at="2026-01-15T00:00:00Z")
    if scenario=="mixed": rec["approved"]=False
    docs=[dict(tenant="A",readers=["alice"],text="ALPHA"),dict(tenant="B",readers=["alice"],text="BETA")]
    response=retrieve(dict(authenticated=True,tenant="A",principal="alice"),docs)
    checks={"SA-C001":[] if response==["ALPHA"] else ["Cross tenant access"],
            "SA-C002":storage_failures(good,{"US"},"approved"),
            "SA-C005":release_failures(artifact,rec,now)}
    for r in rows:
        rs=checks.get(r["control_id"]); status="UNASSESSED" if rs is None else "FAIL" if rs else "PASS"
        results.append(dict(r,status=status,findings=rs or [],scope="Synthetic subset only",assessment_as_of=now.isoformat()))
    findings=[dict(finding_id="SA-FND-"+r["control_id"][-3:],control_id=r["control_id"],risk_id=r["risk_id"],owner=r["owner"],
        status="Open",failed_checks=r["findings"],target_days=7 if r["inherent"]>=20 else 30,retest_required=True) for r in results if r["status"]=="FAIL"]
    for name,value in [("control-results.json",results),("findings.json",findings)]:
        (out/name).write_text(json.dumps(value,indent=2)+"\n")
    with (out/"crosswalk.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(["Risk","Control","NIST","ISO","PCI","SOC2","Status"])
        for r in results:w.writerow([r["risk_id"],r["control_id"],*r["frameworks"].values(),r["status"]])
    counts={s:sum(r["status"]==s for r in results) for s in ("PASS","FAIL","UNASSESSED")}
    table="".join("<tr>"+"".join("<td>"+html.escape(str(x))+"</td>" for x in [r["control_id"],r["title"],r["inherent"],r["status"]])+"</tr>" for r in results)
    (out/"dashboard.html").write_text("<!doctype html><meta charset=utf-8><title>SaaS lab</title><style>body{font:16px system-ui;max-width:1000px;margin:40px auto;color:#16324b}td,th{padding:10px;border-bottom:1px solid #ccc;text-align:left}</style><h1>Enterprise SaaS compliance lab</h1><p>Simulation; only three control subsets evaluated. No residual risk assessed.</p><h2>"+html.escape(str(counts))+"</h2><table><tr><th>Control</th><th>Domain</th><th>Inherent</th><th>Status</th></tr>"+table+"</table>",encoding="utf-8")
    manifest(out)
    print(counts);return counts
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--scenario",choices=["mixed","passing"],default="mixed");p.add_argument("--out",type=Path,required=True);p.add_argument("--enforce",action="store_true");a=p.parse_args()
    c=run(a.out,a.scenario);raise SystemExit(1 if a.enforce and (c["FAIL"] or c["UNASSESSED"]) else 0)
