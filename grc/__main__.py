import argparse
from pathlib import Path
from .engine import run, verify_manifest, catalog, DEMO_AS_OF
p=argparse.ArgumentParser(description="Husky Engines simulation-only GRC lab")
sub=p.add_subparsers(dest="command",required=True)
r=sub.add_parser("run"); r.add_argument("--scenario",choices=["mixed","passing"],default="mixed"); r.add_argument("--out",type=Path,required=True); r.add_argument("--as-of",default=DEMO_AS_OF); r.add_argument("--api-port",type=int); r.add_argument("--enforce",action="store_true",help="Nonzero unless all subset checks pass")
v=sub.add_parser("verify"); v.add_argument("out",type=Path)
sub.add_parser("validate")
a=p.parse_args()
if a.command=="run":
    rows=run(a.out,a.scenario,a.as_of,a.api_port)
    for x in rows: print(x["control_id"],x["status"],x["observed_percent"])
    raise SystemExit(1 if a.enforce and any(x["status"]!="PASS" for x in rows) else 0)
if a.command=="verify":
    ok=verify_manifest(a.out); print("Manifest:", "OK" if ok else "MISMATCH"); raise SystemExit(0 if ok else 1)
catalog(); print("Catalog valid: 10 risks, 10 controls, 10 mappings")
