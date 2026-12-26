"""Dry-run remediation plan; explicit --apply creates/updates simulated GitHub Issues.
Requires gh CLI authenticated to the explicitly named repository. Never auto-closes.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path
from .engine import verify_manifest

def plan(out):
    if not verify_manifest(out): raise ValueError("evidence manifest mismatch")
    findings=json.loads((out/"findings.json").read_text(encoding="utf-8"))
    return [{"title":f"[SIMULATION] {f['finding_id']} {f['control_id']} corrective action",
             "body":f"Simulation only.\n\nRisk: {f['risk_id']}\nControl: {f['control_id']}\nOwner: {f['owner']}\nFailed checks: {', '.join(f['failed_checks'])}\n\nReview protected evidence, remediate and obtain independent retest. Do not close automatically.",
             "id":f["finding_id"]} for f in findings]

def gh(*args):
    return subprocess.run(["gh",*args],check=True,text=True,capture_output=True).stdout

def publish(items,repo):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo): raise ValueError("explicit OWNER/REPO required")
    # Paginated all-state listing: exact deterministic marker, not fuzzy search.
    pages=json.loads(gh("api","--paginate","--slurp",f"repos/{repo}/issues?state=all&per_page=100"))
    existing=[x for page in pages for x in page if "pull_request" not in x]
    for item in items:
        marker=f"[SIMULATION] {item['id']} "
        matches=[x for x in existing if x["title"].startswith(marker)]
        if len(matches)>1: raise RuntimeError(f"duplicate existing issues for {item['id']}; review manually")
        if matches:
            issue=matches[0]
            if issue["state"]=="closed":
                print(gh("issue","reopen",str(issue["number"]),"--repo",repo))
            print(f"Existing issue #{issue['number']}: {item['id']} (not duplicated)")
        else:
            print(gh("issue","create","--repo",repo,"--title",item["title"],"--body",item["body"]))

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("out",type=Path); p.add_argument("--repo"); p.add_argument("--apply",action="store_true"); a=p.parse_args()
    items=plan(a.out)
    if a.apply:
        if not a.repo: p.error("--repo required with --apply")
        publish(items,a.repo)
    else: print(json.dumps(items,indent=2))
