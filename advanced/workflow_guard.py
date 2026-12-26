"""Static workflow checks; strict mode blocks mutable action refs before sandbox credentials."""
import argparse,re
from pathlib import Path
import yaml

def inspect(path):
    d=yaml.safe_load(path.read_text())
    if d.get("permissions")!={"contents":"read"}: raise ValueError(f"{path.name}: broad baseline permissions")
    triggers=d.get(True,d.get("on",{}))
    if isinstance(triggers,dict) and "pull_request_target" in triggers: raise ValueError("Unsafe PR trigger")
    warnings=[]
    for name,job in d["jobs"].items():
        if not job.get("timeout-minutes"): raise ValueError(f"{path.name}/{name}: no timeout")
        perms=job.get("permissions",{})
        if any(v=="write" for v in perms.values()) and not job.get("environment"): raise ValueError(f"{path.name}/{name}: write permissions lack environment approval")
        for step in job.get("steps",[]):
            action=step.get("uses")
            if action and not re.fullmatch(r"[\w.-]+/[\w./-]+@[a-f0-9]{40}",action):
                warnings.append(f"{path.name}/{name}: review and pin {action}")
            if action and action.startswith("actions/checkout@") and step.get("with",{}).get("persist-credentials") is not False:
                raise ValueError("Checkout must not persist credentials")
    return warnings
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--strict",action="store_true"); p.add_argument("paths",nargs="*",type=Path); a=p.parse_args()
    paths=a.paths or sorted(Path(".github/workflows").glob("*.yml"))
    warnings=[w for path in paths for w in inspect(path)]
    for w in warnings: print(w)
    print(f"{len(paths)} workflow files checked; {len(warnings)} mutable refs")
    raise SystemExit(int(a.strict and bool(warnings)))
