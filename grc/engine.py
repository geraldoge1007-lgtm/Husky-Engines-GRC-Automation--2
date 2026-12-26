"""Simulation-only evidence engine. No production credentials or resource mutations."""
from __future__ import annotations
import csv
import hashlib
import html
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
import yaml

ROOT = Path(__file__).resolve().parents[1]
DEMO_AS_OF = "2026-01-15T12:00:00Z"
CONTROL_IDS = {f"CTL-{i:03}" for i in range(1, 11)}
APPROVERS = {"Low": {"Control owner", "Risk owner"}, "Moderate": {"Risk owner", "GRC management"},
             "High": {"Business executive", "CISO"}, "Critical": {"Executive risk committee", "Specialist reviewer"}}
LIMITS = {"Low": 180, "Moderate": 90, "High": 30}

def load(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def utc(s):
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if d.tzinfo is None:
        raise ValueError("timezone required")
    return d.astimezone(timezone.utc)

def risk_rating(score):
    if not 1 <= score <= 25: raise ValueError("score outside 1–25")
    return "Critical" if score >= 20 else "High" if score >= 12 else "Moderate" if score >= 6 else "Low"

def score_risk(r):
    l, i = r["likelihood"], r["impact"]
    if any(type(v) is not int or not 1 <= v <= 5 for v in (l, i)):
        raise ValueError("likelihood and impact must be integers 1–5")
    n = l * i
    return dict(r, inherent_score=n, inherent_rating=risk_rating(n),
                escalation_required=n >= 20 or r["catastrophic_safety_flag"] is True)

def catalog(root=ROOT):
    g = root / "governance"
    risks = [score_risk(r) for r in load(g/"risk-register.yaml")["risks"]]
    controls = load(g/"control-library.yaml")["controls"]
    maps = load(g/"framework-mappings.yaml")["mappings"]
    obligations = load(g/"regulatory-applicability.yaml")["obligations"]
    for items, key in [(controls,"control_id"), (maps,"control_id"), (risks,"control_id")]:
        if len(items) != 10 or {x[key] for x in items} != CONTROL_IDS:
            raise ValueError(f"catalog must contain precisely ten unique {key}s")
    if {r["risk_id"] for r in risks} != {f"R-{i:03}" for i in range(1,11)}:
        raise ValueError("risk IDs inconsistent")
    for c in controls:
        r = next(r for r in risks if r["control_id"] == c["control_id"])
        if r["risk_id"] != c["risk_id"] or not c["checks"] or len(set(c["checks"])) != len(c["checks"]) or not c["owner"]:
            raise ValueError("control linkage or required fields invalid")
    for o in obligations:
        if not o["owner"] or not set(o["control_ids"]) <= CONTROL_IDS or not o["control_ids"]:
            raise ValueError("obligation missing owner or valid mapping")
    return risks, controls, {m["control_id"]:m for m in maps}, obligations

def fetch(control_id, scenario="mixed", api_port=None):
    if control_id not in CONTROL_IDS or scenario not in {"mixed","passing"}:
        raise ValueError("invalid control/scenario")
    if api_port is None:
        return (ROOT / "fixtures" / scenario / f"{control_id}.json").read_bytes()
    # Exclusive loopback mock; no arbitrary URL, tokens or production endpoints.
    with urlopen(f"http://127.0.0.1:{int(api_port)}/{scenario}/{control_id}.json", timeout=5) as response:
        raw = response.read(1_000_001)
        if len(raw) > 1_000_000: raise ValueError("snapshot too large")
        return raw

def evaluate(control, raw, as_of=DEMO_AS_OF):
    result = {"control_id":control["control_id"],"risk_id":control["risk_id"],
              "test_id":control["test_id"],"owner":control["owner"],"environment":"simulation",
              "assessment_method":"automated subset","assessment_as_of":as_of,
              "executed_at":datetime.now(timezone.utc).isoformat(),
              "commit_sha":os.getenv("GITHUB_SHA","local"),"run_id":os.getenv("GITHUB_RUN_ID","local"),
              "run_attempt":os.getenv("GITHUB_RUN_ATTEMPT","local"),
              "execution_identity":os.getenv("GITHUB_ACTOR","local"),
              "source":control["source"],"source_sha256":digest(raw) if raw is not None else None,
              "policy_sha256":digest(json.dumps(control,sort_keys=True).encode()),
              "engine_sha256":digest(Path(__file__).read_bytes()),
              "target_percent":control["target_percent"],"status":"ERROR","observed_percent":None,
              "population":None,"findings":[],"errors":[]}
    try:
        source = json.loads(raw) if raw is not None else None
        if not isinstance(source,dict): raise ValueError("snapshot missing or not object")
        if source.get("environment") != "simulation" or source.get("control_id") != control["control_id"] or source.get("source") != control["source"]:
            raise ValueError("source or scope mismatch")
        collected=utc(source["collected_at"]); age=(utc(as_of)-collected).total_seconds()/3600
        result["source_collected_at"]=source["collected_at"]
        if not 0 <= age <= control["max_snapshot_age_hours"]: raise ValueError("stale or future snapshot")
        records=source["records"]; count=source.get("expected_count")
        if source.get("complete") is not True or type(count) is not int or not isinstance(records,list) or count != len(records) or count <= 0:
            raise ValueError("population empty or incomplete")
        if not all(isinstance(x,dict) and isinstance(x.get("asset_id"),str) and x["asset_id"].strip() for x in records):
            raise ValueError("invalid asset identifier")
        if len({r["asset_id"] for r in records}) != count: raise ValueError("duplicate asset ID")
        result["population"]=count
        good=0
        for record in records:
            missing=[k for k in control["checks"] if type(record.get(k)) is not bool]
            if control["control_id"]=="CTL-002":
                missing += [k for k in ("model_id","model_version") if not isinstance(record.get(k),str) or not record[k].strip()]
            fail=[k for k in control["checks"] if record.get(k) is False]
            if missing:
                result["errors"].append({"asset_id":record["asset_id"],"invalid_or_missing":missing})
            if fail:
                result["findings"].append({"finding_id":finding_id(control["control_id"],record["asset_id"]),
                    "asset_id":record["asset_id"],"failed_checks":fail})
            if not missing and not fail: good+=1
        if result["errors"]:
            result["status"]="ERROR"
        else:
            result["observed_percent"]=round(good/count*100,2)
            result["status"]="FAIL" if result["findings"] else "PASS"
    except (ValueError, KeyError, TypeError) as e:
        result["errors"].append(str(e))
    return result

def finding_id(control, asset):
    return "FND-"+control[4:]+"-"+digest(asset.encode())[:12]

def exception_state(e, as_of):
    """Registry metadata is simulated; no automatic risk acceptance or suppression."""
    if e.get("status") == "Rejected": return "REJECTED"
    if e.get("non_waivable") is not False: return "PROHIBITED"
    if e.get("status") == "Closed":
        return "CLOSED" if e.get("independent_retest_ref") and e.get("closure_approval_ref") else "INVALID"
    if e.get("status") != "Approved": return "PENDING"
    try:
        start,end,now=utc(e["approved_at"]),utc(e["expires_at"]),utc(as_of)
        rating=e["rating"]; duration=(end-start).total_seconds()/86400
        approvals=e["approvals"]
        roles={a["role"] for a in approvals if a.get("approval_ref") and a.get("reviewer")}
        reviewers={a["reviewer"] for a in approvals if a.get("approval_ref") and a.get("reviewer")}
        if not APPROVERS[rating] <= roles or len(reviewers)<len(APPROVERS[rating]) or e.get("compensating_verified") is not True:
            return "INVALID"
        if not 0 < duration or (rating in LIMITS and duration > LIMITS[rating]) or start > now:
            return "INVALID"
        if rating=="Critical" and not e.get("case_specific_authority_ref"): return "INVALID"
        days=(end-now).total_seconds()/86400
        if days <= 0: return "EXPIRED"
        if days <= 1: return "DUE_1_DAY"
        if days <= 7: return "DUE_7_DAYS"
        if days <= 14: return "DUE_14_DAYS"
        return "ACTIVE"
    except (ValueError,KeyError,TypeError,AttributeError):
        return "INVALID"

def write_json(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

def manifest(out):
    entries={str(p.relative_to(out)).replace(os.sep,"/"):digest(p.read_bytes())
             for p in sorted(out.rglob("*")) if p.is_file() and p.name!="manifest.json"}
    write_json(out/"manifest.json",{"algorithm":"SHA-256","files":entries,
        "warning":"Integrity comparison only; not a signature or proof of authenticity."})

def verify_manifest(out):
    m=json.loads((out/"manifest.json").read_text(encoding="utf-8"))
    files={p.relative_to(out).as_posix():digest(p.read_bytes()) for p in out.rglob("*") if p.is_file() and p.name!="manifest.json"}
    return m["algorithm"]=="SHA-256" and m["files"]==files

def report(out,risks,results,exceptions,obligations,as_of):
    write_json(out/"risk-assessment.json",risks)
    write_json(out/"control-results.json",results)
    write_json(out/"exception-status.json",exceptions)
    notification_states={"DUE_14_DAYS":"Control owner", "DUE_7_DAYS":"Risk owner and GRC management",
                         "DUE_1_DAY":"Authorized stakeholders", "EXPIRED":"Risk owner and executive escalation",
                         "INVALID":"GRC management", "PROHIBITED":"GRC and Legal/safety specialist"}
    write_json(out/"exception-alert-plan.json",[
        {"exception_id":e["exception_id"],"control_id":e["control_id"],"state":e["monitor_state"],
         "recipient_role":notification_states[e["monitor_state"]],"delivery":"NOT SENT / simulation"}
        for e in exceptions if e["monitor_state"] in notification_states])
    write_json(out/"obligations.json",obligations)
    findings=[]
    for r in results:
        for f in r["findings"]:
            findings.append(dict(f,control_id=r["control_id"],risk_id=r["risk_id"],owner=r["owner"],status="Open",retest_required=True))
        if r["status"]=="ERROR":
            findings.append(dict(finding_id=finding_id(r["control_id"],"collection-error"),asset_id="collection-error",
                                 failed_checks=["Evidence unavailable or invalid"],control_id=r["control_id"],risk_id=r["risk_id"],owner=r["owner"],status="Open",retest_required=True))
    write_json(out/"findings.json",findings)
    with (out/"audit-matrix.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["Risk","Control","Test","Owner","Status","Coverage %","Evidence","Framework mappings"])
        for r in results:
            w.writerow([r["risk_id"],r["control_id"],r["test_id"],r["owner"],r["status"],r["observed_percent"],
                        r["control_id"]+".json", "; ".join(r["mapping"]["nist_800_53_rev5"]+r["mapping"]["iso_27001_2022_annex_a"])])
    counts={x:sum(r["status"]==x for r in results) for x in ("PASS","FAIL","ERROR")}
    summary=f"# Husky Engines — simulation audit snapshot\n\nAs of {as_of}. {len(risks)} risks; {sum(r['inherent_rating']=='Critical' for r in risks)} critical inherent risks.\n\n"
    summary+=" | ".join(f"{k}: {v}" for k,v in counts.items())+"\n\nAutomated checks are subsets, not control effectiveness ratings. All residual risk remains unassessed. Legal applicability pending.\n\n"
    summary+="| Control | Result | Owner |\n|---|---|---|\n"+"\n".join(f"| {r['control_id']} | {r['status']} | {r['owner']} |" for r in results)+"\n"
    (out/"summary.md").write_text(summary,encoding="utf-8")
    esc=lambda v:html.escape(str(v))
    trs="".join(f'<tr><td>{esc(r["control_id"])}</td><td>{esc(r["owner"])}</td><td><span class="{r["status"]}">{r["status"]}</span></td><td>{esc(r["observed_percent"] if r["observed_percent"] is not None else "Unknown")}</td><td>{len(r["findings"])} / {len(r["errors"])}</td></tr>' for r in results)
    risk_rows="".join(f'<tr><td>{esc(r["risk_id"])}</td><td>{esc(r["title"])}</td><td>{r["inherent_score"]}</td><td>{r["target_residual_risk"]}</td><td>Unassessed</td></tr>' for r in sorted(risks,key=lambda r:-r["inherent_score"]))
    exc_rows="".join(f'<tr><td>{esc(e["exception_id"])}</td><td>{esc(e["control_id"])}</td><td>{esc(e["monitor_state"])}</td><td>{esc(e["reason"])}</td></tr>' for e in exceptions)
    cards="".join(f'<div class="metric"><small>{k}</small><strong class="{k}">{v}</strong></div>' for k,v in counts.items())
    (out/"dashboard.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Husky Engines | GRC</title>
<style>*{{box-sizing:border-box}}body{{margin:0;background:#f3f5f8;color:#15283e;font:15px system-ui}}header{{background:#102b46;color:white;padding:38px max(5vw,20px)}}h1{{margin:6px 0;font-size:32px}}main{{max-width:1100px;margin:auto;padding:28px 20px}}.metrics{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}.metric,section{{background:white;border:1px solid #dbe3eb;border-radius:10px;padding:20px}}strong{{display:block;font-size:36px}}.PASS{{color:#087451}}.FAIL{{color:#b42318}}.ERROR{{color:#a15b0c}}section{{margin:22px 0;overflow:auto}}h2{{margin-top:0}}table{{width:100%;border-collapse:collapse;text-align:left}}th,td{{padding:12px;border-bottom:1px solid #e3e8ee}}small{{color:inherit}}a{{color:#195aa3}}.bar{{height:12px;display:flex;border-radius:10px;overflow:hidden;margin:14px 0}}.bar i{{display:block}}@media(max-width:550px){{main{{padding:12px}}.metric{{padding:12px}}strong{{font-size:25px}}}}</style>
<header><small>HUSKY ENGINES / GRC OPERATIONS</small><h1>Continuous compliance</h1><p>SIMULATED snapshot · {esc(as_of)}</p></header><main><div class="metrics">{cards}</div>
<div class="bar" aria-label="Control result distribution"><i style="width:{counts['PASS']*10}%;background:#087451"></i><i style="width:{counts['FAIL']*10}%;background:#b42318"></i><i style="width:{counts['ERROR']*10}%;background:#a15b0c"></i></div>
<p>10 preliminary risks · 5 critical inherent risks · {len(findings)} open simulated findings. Tests cover subsets only; no assertion of certification or control effectiveness.</p>
<section><h2>Control tests</h2><table><tr><th>Control</th><th>Owner</th><th>Result</th><th>Observed %</th><th>Findings / errors</th></tr>{trs}</table></section>
<section><h2>Risk register</h2><table><tr><th>Risk</th><th>Exposure</th><th>Inherent</th><th>Target</th><th>Current residual</th></tr>{risk_rows}</table></section>
<section><h2>Exception monitoring</h2><table><tr><th>Exception</th><th>Control</th><th>State</th><th>Reason</th></tr>{exc_rows}</table><p>Exceptions do not change test results.</p></section>
<section><h2>Audit files</h2><p><a href="audit-matrix.csv">Traceability matrix</a> · <a href="findings.json">Findings</a> · <a href="manifest.json">Integrity manifest</a> · <a href="summary.md">Summary</a></p></section></main></html>""",encoding="utf-8")

def run(out,scenario="mixed",as_of=DEMO_AS_OF,api_port=None):
    out=Path(out)
    if out.exists() and any(out.iterdir()): raise ValueError("output must be empty; use a new directory")
    out.mkdir(parents=True,exist_ok=True)
    risks,controls,maps,obligations=catalog()
    results=[]
    for c in controls:
        try: raw=fetch(c["control_id"],scenario,api_port)
        except (OSError,ValueError): raw=None
        r=evaluate(c,raw,as_of); r["mapping"]=maps[c["control_id"]]
        write_json(out/(c["control_id"]+".json"),r); results.append(r)
    exceptions=[dict(e,monitor_state=exception_state(e,as_of)) for e in load(ROOT/"exceptions/register.yaml")["exceptions"]]
    report(out,risks,results,exceptions,obligations,as_of)
    manifest(out)
    return results
