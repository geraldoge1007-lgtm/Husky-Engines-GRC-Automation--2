"""Strict assessment of normalized evidence claims; never certifies control effectiveness."""
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

STATUSES=("PASS","FAIL","ERROR","UNASSESSED")
def utc(value):
    if not isinstance(value,str): raise ValueError("Expected timestamp")
    d=datetime.fromisoformat(value.replace("Z","+00:00"))
    if d.tzinfo is None: raise ValueError("Timestamp must include timezone")
    return d.astimezone(timezone.utc)

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def assess(control, snapshot, inventory, as_of, mode="simulation"):
    result={k:control[k] for k in ("control_id","risk_id","test_id","owner","title","inherent","residual","release_gate")}
    result.update(mode=mode, assurance="normalized claims only; independent assurance pending", status="UNASSESSED", reasons=[], expected_count=None, observed_count=0, source_digest=None, policy_digest=digest(control))
    def stop(status,reason):
        result.update(status=status,reasons=[reason]); return result
    if snapshot is None: return stop("UNASSESSED","No evidence supplied")
    try:
        result["source_digest"]=digest(snapshot)
        if not isinstance(snapshot,dict) or snapshot.get("control_id")!=control["control_id"] or snapshot.get("environment")!=mode: raise ValueError("Control/environment mismatch")
        if not isinstance(snapshot.get("source"),str) or not snapshot["source"].strip(): raise ValueError("Missing source")
        age=(as_of-utc(snapshot["collected_at"])).total_seconds()/3600
        if not 0<=age<=control["max_age_hours"]: raise ValueError("Stale or future evidence")
        if not isinstance(inventory,list) or not inventory or any(not isinstance(x,str) or not x for x in inventory) or len(set(inventory))!=len(inventory): raise ValueError("Missing or invalid independent population")
        result["expected_count"]=len(inventory)
        rows=snapshot["records"]
        if not isinstance(rows,list): raise ValueError("Invalid records")
        ids=[r["asset_id"] for r in rows]
        result["observed_count"]=len(ids)
        if len(set(ids))!=len(ids) or set(ids)!=set(inventory) or snapshot.get("complete") is not True: raise ValueError("Incomplete or duplicate population")
        if type(snapshot.get("expected_count")) is not int or snapshot["expected_count"]!=len(inventory): raise ValueError("Source count mismatch")
        failed=[]
        for r in rows:
            for check in control["checks"]:
                if type(r.get(check)) is not bool: raise ValueError("Missing/non-Boolean check: "+check)
                if not r[check]: failed.append(check)
        result.update(status="FAIL" if failed else "PASS",reasons=sorted(set(failed)))
        return result
    except (KeyError,TypeError,ValueError,AttributeError) as exc:
        # Do not echo raw source values or credentials.
        return stop("ERROR",str(exc) if isinstance(exc,ValueError) and not isinstance(exc,json.JSONDecodeError) else "Malformed evidence")

def write_json(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n",encoding="utf-8")
def seal(folder):
    files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir()) if p.is_file() and p.name!="manifest.json"}
    write_json(folder/"manifest.json",{"algorithm":"SHA-256","files":files,"limitation":"Integrity only; store/sign manifest independently"})
def verify(folder):
    try:
        manifest=json.loads((folder/"manifest.json").read_text())
        files=manifest["files"]
        if not isinstance(files,dict) or not files or manifest["algorithm"]!="SHA-256": return False
        actual={p.name for p in folder.iterdir() if p.name!="manifest.json"}
        return actual==set(files) and all(Path(n).name==n and (folder/n).is_file() and not (folder/n).is_symlink() and hashlib.sha256((folder/n).read_bytes()).hexdigest()==v for n,v in files.items())
    except (OSError,ValueError,KeyError,TypeError): return False

def metadata(as_of,mode):
    return {"mode":mode,"as_of":as_of.isoformat(),"executed_at":datetime.now(timezone.utc).isoformat(),"run_id":os.getenv("GITHUB_RUN_ID","local"),"commit":os.getenv("GITHUB_SHA","local"),"assurance":"No production reliance; source authentication and independent approval not proven"}
