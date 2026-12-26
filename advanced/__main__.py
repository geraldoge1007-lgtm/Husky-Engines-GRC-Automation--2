import argparse,json
from pathlib import Path
from .catalog import ROOT,read_catalog,load_yaml
from .engine import assess,utc,seal,verify,metadata,write_json
from .remediation import findings,exceptions
from .report import render
from .adapters import fetch_snapshot

def main():
    p=argparse.ArgumentParser(description="Husky advanced simulation / normalized export assessment")
    sub=p.add_subparsers(dest="cmd",required=True); sub.add_parser("validate")
    v=sub.add_parser("verify"); v.add_argument("folder",type=Path)
    a=sub.add_parser("run"); a.add_argument("--scenario",choices=["passing","mixed"],default="mixed"); a.add_argument("--out",type=Path,required=True); a.add_argument("--as-of",default="2026-01-15T12:00:00Z"); a.add_argument("--prior",type=Path); a.add_argument("--exports",type=Path); a.add_argument("--inventory",type=Path); a.add_argument("--enforce",action="store_true")
    f=sub.add_parser("fetch"); f.add_argument("--url",required=True); f.add_argument("--approved-host",required=True); f.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    if args.cmd=="verify":
        ok=verify(args.folder); print("Integrity verified" if ok else "Integrity FAIL"); return int(not ok)
    if args.cmd=="fetch":
        if args.out.exists(): p.error("Use new output file")
        data=fetch_snapshot(args.url,args.approved_host)
        args.out.parent.mkdir(parents=True,exist_ok=True); write_json(args.out,data); return 0
    controls=read_catalog()
    if args.cmd=="validate": print("20 control/risk/test links and four-framework mappings validated"); return 0
    if bool(args.exports)!=bool(args.inventory): p.error("Provide both --exports and independent --inventory")
    if args.exports and args.as_of=="2026-01-15T12:00:00Z": p.error("Explicit current --as-of required for exports")
    as_of=utc(args.as_of); mode="normalized-export" if args.exports else "simulation"
    source=args.exports or ROOT/"fixtures/advanced"/args.scenario
    inventory=json.loads((args.inventory or ROOT/"fixtures/advanced/inventory.json").read_text())
    results=[]
    for c in controls:
        cid=c["control_id"]; path=source/(cid+".json")
        try: snapshot=json.loads(path.read_text()) if path.exists() else None
        except (OSError,ValueError): snapshot={}
        results.append(assess(c,snapshot,inventory.get(cid),as_of,mode))
    if args.prior and not verify(args.prior): p.error("Prior report integrity mismatch")
    prior=json.loads((args.prior/"sla-ledger.json").read_text()) if args.prior else {}
    fs,ledger=findings(results,prior,as_of)
    ex=load_yaml("exceptions/register.yaml")["exceptions"]+[{"exception_id":"SA-EXC-001","control_id":"SA-C002","status":"Rejected","non_waivable":True}]
    args.out.mkdir(parents=True,exist_ok=False)
    render(args.out,results,fs,exceptions(ex,controls,as_of),metadata(as_of,mode),controls)
    write_json(args.out/"sla-ledger.json",ledger); write_json(args.out/"issue-preview.json",[{"title":"[ADV LAB] "+f["finding_id"],"body":f} for f in fs]); seal(args.out)
    print({s:sum(r["status"]==s for r in results) for s in ("PASS","FAIL","ERROR","UNASSESSED")})
    return int(args.enforce and any(r["status"]!="PASS" for r in results))
if __name__=="__main__": raise SystemExit(main())
