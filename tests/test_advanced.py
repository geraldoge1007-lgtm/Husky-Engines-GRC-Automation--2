import copy, json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from advanced.catalog import read_catalog
from advanced.engine import assess,utc,seal,verify
from advanced.remediation import findings,exceptions
from advanced.technical import storage_checks,tenant_checks,ai_checks,vulnerability_checks
from advanced.adapters import fetch_snapshot

NOW=utc("2026-01-15T12:00:00Z")
ROOT=Path(__file__).resolve().parents[1]
CAT=read_catalog()
INV=json.loads((ROOT/"fixtures/advanced/inventory.json").read_text())
class AdvancedTests(unittest.TestCase):
    def test_every_control_positive_negative_missing_stale(self):
        for c in CAT:
            with self.subTest(control=c["control_id"]):
                cid=c["control_id"]; s=json.loads((ROOT/"fixtures/advanced/passing"/(cid+".json")).read_text())
                self.assertEqual(assess(c,s,INV[cid],NOW)["status"],"PASS")
                for k in c["checks"]:
                    bad=copy.deepcopy(s); bad["records"][0][k]=False
                    self.assertEqual(assess(c,bad,INV[cid],NOW)["status"],"FAIL")
                    bad["records"][0].pop(k)
                    self.assertEqual(assess(c,bad,INV[cid],NOW)["status"],"ERROR")
                self.assertEqual(assess(c,None,INV[cid],NOW)["status"],"UNASSESSED")
                s["collected_at"]="2020-01-01T00:00:00Z"
                self.assertEqual(assess(c,s,INV[cid],NOW)["status"],"ERROR")
    def test_inventory_duplicate_and_environment(self):
        c=CAT[0]; cid=c["control_id"]; s=json.loads((ROOT/"fixtures/advanced/passing"/(cid+".json")).read_text())
        self.assertEqual(assess(c,s,INV[cid]+INV[cid],NOW)["status"],"ERROR")
        self.assertEqual(assess(c,s,INV[cid],NOW,"normalized-export")["status"],"ERROR")
        s["records"][0]["certificate_valid"]=1
        self.assertEqual(assess(c,s,INV[cid],NOW)["status"],"ERROR")
    def test_manifest_tampering_and_extra_files(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/"a").write_text("test"); seal(p); self.assertTrue(verify(p))
            (p/"unexpected").touch(); self.assertFalse(verify(p))
            (p/"unexpected").unlink(); (p/"a").write_text("tamper"); self.assertFalse(verify(p))
    def test_sla_keeps_first_seen(self):
        r=assess(CAT[0],None,None,NOW)
        a, ledger=findings([r],{},NOW)
        later=utc("2026-01-17T12:00:00Z")
        b,_=findings([r],ledger,later)
        self.assertEqual(a[0]["due_at"],b[0]["due_at"]); self.assertEqual(b[0]["state"],"OVERDUE")
        r["status"]="PASS"; b,_=findings([r],ledger,later); self.assertEqual(b[0]["state"],"RETEST_PENDING")
    def test_nonwaivable_exception(self):
        self.assertEqual(exceptions([{"exception_id":"x","control_id":"CTL-002","status":"Approved"}],CAT,NOW)[0]["state"],"REJECTED_NON_WAIVABLE")
    def test_expired_exception(self):
        e={"exception_id":"x","control_id":"CTL-003","status":"Approved","rating":"High","approved_at":"2025-12-01T00:00:00Z","expires_at":"2025-12-20T00:00:00Z"}
        self.assertEqual(exceptions([e],CAT,NOW)[0]["state"],"EXPIRED")
    def test_storage(self):
        data={"pap":"enforced","ubla":True,"location":"US","members":[],"kms":"key"}
        self.assertTrue(all(storage_checks(data,["US"],"key").values()))
        data["members"]=["allUsers"]; self.assertFalse(storage_checks(data,["US"],"key")["no_public_principal"])
    def test_tenant(self):
        session={"authenticated":True,"tenant":"a","principal":"p"}
        docs=[{"tenant":"a","readers":["p"]},{"tenant":"b","readers":["p"]}]
        cases=[{"session":session,"document":d,"expected":i==0} for i,d in enumerate(docs)]
        self.assertTrue(all(tenant_checks(cases).values()))
        cases[1]["document"]["tenant"]="a"; self.assertFalse(tenant_checks(cases)["regression_tests_passed"])
    def test_ai_signature_fails_closed(self):
        self.assertFalse(ai_checks(b"x",{},NOW)["signature_verified"])
    def test_vulnerability_age(self):
        r={"asset_id":"a","severity":"Critical","detected_at":"2026-01-10T00:00:00Z"}
        self.assertFalse(vulnerability_checks([r],["a"],NOW)["critical_within_sla"])
    def test_api_rejects_bad_origin_and_missing_credentials(self):
        with patch.dict(os.environ,{},clear=True):
            for url in ("http://approved.test/x","https://evil.test/x","https://approved.test/x"):
                with self.assertRaises(ValueError): fetch_snapshot(url,"approved.test")
    def test_api_mock_response(self):
        from email.message import Message
        from unittest.mock import MagicMock
        response=MagicMock(); response.status=200; response.headers=Message(); response.headers["Content-Type"]="application/json"; response.read.return_value=b'{"records":[]}'
        opener=MagicMock(); opener.open.return_value.__enter__.return_value=response
        with patch.dict(os.environ,{"GRC_EVIDENCE_TOKEN":"synthetic"}):
            self.assertEqual(fetch_snapshot("https://approved.test/snapshot","approved.test",opener=opener),{"records":[]})
        self.assertEqual(opener.open.call_args.args[0].get_method(),"GET")
