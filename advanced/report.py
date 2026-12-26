"""Consolidated HTML and CSV, no external browser resources."""
import csv
from collections import Counter
from html import escape
from .engine import write_json
def render(folder,results,findings,exceptions,meta,controls):
    counts=Counter(r["status"] for r in results)
    def table(rows,cols):
        return "<table><thead><tr>"+"".join(f"<th>{escape(k.replace('_',' ').title())}</th>" for k in cols)+"</tr></thead><tbody>"+"".join("<tr>"+"".join(f"<td>{escape(str(r.get(k,'')))}</td>" for k in cols)+"</tr>" for r in rows)+"</tbody></table>"
    summary="".join(f"<div class='metric'><small>{s}</small><strong>{counts[s]}</strong></div>" for s in ("PASS","FAIL","ERROR","UNASSESSED"))
    html=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Husky | GRC assurance lab</title><style>body{{font:15px system-ui;background:#f1f5f9;color:#142b3c;margin:0}}main{{max-width:1300px;padding:32px;margin:auto}}header{{background:#173b52;color:white;padding:24px;border-radius:12px}}h1{{margin:0}}.metrics{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:20px 0}}.metric{{background:white;border-left:5px solid #287e8a;padding:20px;border-radius:8px}}strong{{display:block;font-size:32px}}small{{letter-spacing:1px}}section{{overflow:auto;background:white;padding:16px;border-radius:10px;margin:18px 0}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:9px;border-bottom:1px solid #d9e2e8;vertical-align:top}}th{{background:#e1eaf0}}@media(max-width:700px){{.metrics{{grid-template-columns:repeat(2,1fr)}}main{{padding:12px}}}}</style><main><header><h1>Husky Engines · Enterprise SaaS</h1><p>{escape(meta['mode'].upper())} | {escape(meta['as_of'])} | 20 control domains</p><p>Fictional lab. No certification or production effectiveness claim. Current residual risk remains unassessed.</p></header><div class="metrics">{summary}</div><section><h2>Control assessment</h2>{table(results,['control_id','risk_id','title','owner','inherent','status','expected_count','observed_count','reasons'])}</section><section><h2>Findings and SLA</h2>{table(findings,['finding_id','control_id','assessment_status','severity','state','first_seen','due_at'])}</section><section><h2>Exception decisions</h2>{table(exceptions,['exception_id','control_id','state','changes_control_result'])}</section><section><h2>Framework crosswalk (representative)</h2>{table([dict(control_id=c['control_id'],**c['frameworks']) for c in controls],['control_id','nist','iso','soc2','pci'])}</section></main></html>"""
    (folder/"dashboard.html").write_text(html,encoding="utf-8")
    write_json(folder/"control-results.json",results); write_json(folder/"findings.json",findings); write_json(folder/"exceptions.json",exceptions); write_json(folder/"metadata.json",meta)
    with (folder/"audit-matrix.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f); w.writerow(["risk_id","control_id","test_id","status","owner","nist","iso","soc2","pci","source_digest","policy_digest","assurance"])
        for r,c in zip(results,controls):
            w.writerow([r[k] for k in ("risk_id","control_id","test_id","status","owner")]+[c["frameworks"][k] for k in ("nist","iso","soc2","pci")]+[r["source_digest"],r["policy_digest"],r["assurance"]])
