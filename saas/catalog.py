import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def load():
    return json.loads((ROOT/"saas"/"catalog.json").read_text(encoding="utf-8"))
def classify(n):
    return "Critical" if n>=20 else "High" if n>=12 else "Moderate" if n>=6 else "Low"
def validate(rows):
    ids=set()
    for r in rows:
        assert r["control_id"] not in ids
        ids.add(r["control_id"])
        assert r["likelihood"] in range(1,6) and r["impact"] in range(1,6)
        assert r["inherent"]==r["likelihood"]*r["impact"]
        assert r["residual"] is None
        assert set(r["frameworks"])=={"nist","iso","pci","soc2"}
    assert len(ids)==10
