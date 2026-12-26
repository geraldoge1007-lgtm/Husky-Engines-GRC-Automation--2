"""Optional authenticated sandbox collector. Read-only; no object contents or model prompts."""
import argparse,json,hashlib,os
from datetime import datetime, timezone
from pathlib import Path
from .checks import storage_failures

def collect(project, names, regions, kms, model_region):
    from google.cloud import storage, aiplatform_v1
    client=storage.Client(project=project)
    rows=[]
    for name in names:
        row={"resource_id":hashlib.sha256(name.encode()).hexdigest()[:16],"control":"SA-C002"}
        try:
            b=client.get_bucket(name,timeout=20)
            policy=b.get_iam_policy(requested_policy_version=3,timeout=20)
            members=sorted({m for x in policy.bindings for m in x["members"]})
            metadata={"pap":b.iam_configuration.public_access_prevention,"ubla":b.iam_configuration.uniform_bucket_level_access_enabled,
                      "location":b.location,"members":members,"kms":b.default_kms_key_name}
            reasons=storage_failures(metadata,regions,kms)
            row.update(status="FAIL" if reasons else "PASS", reasons=reasons,
                       metadata={k:v for k,v in metadata.items() if k not in ("members","kms")},
                       public_principal=bool({"allUsers","allAuthenticatedUsers"}&set(members)),
                       approved_kms=(metadata["kms"]==kms) if kms else None)
        except Exception as exc:
            row.update(status="ERROR",reasons=[type(exc).__name__])
        rows.append(row)
    model_summary={"control":"SA-C005","status":"UNASSESSED","reason":"Registry presence does not establish model validation"}
    if model_region:
        try:
            svc=aiplatform_v1.ModelServiceClient(client_options={"api_endpoint":f"{model_region}-aiplatform.googleapis.com"})
            names_list=[m.name for m in svc.list_models(parent=f"projects/{project}/locations/{model_region}",timeout=30)]
            model_summary.update(registry_count=len(names_list),registry_ids=[hashlib.sha256(x.encode()).hexdigest()[:16] for x in names_list])
        except Exception as exc:
            model_summary.update(status="ERROR",reason=type(exc).__name__)
    result={"environment":"authorized-sandbox","scope":"Explicit approved bucket names only; not full project or effective inherited IAM",
            "project":project,"requested_count":len(names),"observed_count":sum(r["status"]!="ERROR" for r in rows),
            "collected_at":datetime.now(timezone.utc).isoformat(),"run_id":os.getenv("GITHUB_RUN_ID","local"),
            "commit_sha":os.getenv("GITHUB_SHA","local"),"storage":rows,"vertex":model_summary}
    return result

def main():
    p=argparse.ArgumentParser(); p.add_argument("--project",required=True); p.add_argument("--bucket",action="append",required=True)
    p.add_argument("--region",action="append",required=True); p.add_argument("--kms"); p.add_argument("--vertex-region")
    p.add_argument("--out",type=Path,required=True); a=p.parse_args()
    if len(set(a.bucket))!=len(a.bucket): p.error("Duplicate bucket scope")
    if a.out.exists(): p.error("Use fresh evidence path")
    result=collect(a.project,a.bucket,set(a.region),a.kms,a.vertex_region)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    a.out.with_suffix(".sha256").write_text(hashlib.sha256(a.out.read_bytes()).hexdigest()+"\n")
    return int(any(r["status"]!="PASS" for r in result["storage"]) or result["vertex"]["status"]=="ERROR")
if __name__=="__main__": raise SystemExit(main())
