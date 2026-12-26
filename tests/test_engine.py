import copy
import json
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from grc.engine import *
from grc.mock_api import Handler

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.risks, cls.controls, cls.maps, cls.obligations = catalog()
    def test_case_scores(self):
        self.assertEqual([r["inherent_score"] for r in self.risks],[20,20,20,16,15,20,16,12,20,16])
        self.assertEqual(sum(r["target_residual_risk"] for r in self.risks),67)
        self.assertTrue(all(r["current_residual_risk"] is None for r in self.risks))
    def test_boundaries(self):
        for n,rating in [(1,"Low"),(5,"Low"),(6,"Moderate"),(11,"Moderate"),(12,"High"),(19,"High"),(20,"Critical"),(25,"Critical")]:
            self.assertEqual(risk_rating(n),rating)
    def test_invalid_risk(self):
        for x in (0,6,True,"4"):
            with self.subTest(x=x),self.assertRaises(ValueError): score_risk(dict(self.risks[0],likelihood=x))
    def test_safety_escalation(self):
        self.assertTrue(score_risk(dict(self.risks[0],likelihood=1,impact=1))["escalation_required"])
    def test_all_controls_positive_and_each_check_negative(self):
        for c in self.controls:
            with self.subTest(control=c["control_id"]):
                baseline=json.loads(fetch(c["control_id"],"passing"))
                self.assertEqual(evaluate(c,json.dumps(baseline).encode())["status"],"PASS")
                for check in c["checks"]:
                    for val,expected in [(False,"FAIL"),("true","ERROR"),(None,"ERROR")]:
                        x=copy.deepcopy(baseline); x["records"][0][check]=val
                        self.assertEqual(evaluate(c,json.dumps(x).encode())["status"],expected,check)
                    x=copy.deepcopy(baseline); del x["records"][0][check]
                    self.assertEqual(evaluate(c,json.dumps(x).encode())["status"],"ERROR")
    def test_missing_source(self):
        self.assertEqual(evaluate(self.controls[0],None)["status"],"ERROR")
        self.assertEqual(evaluate(self.controls[0],b"not JSON")["status"],"ERROR")
    def test_scope_and_population(self):
        c=self.controls[0]; valid=json.loads(fetch(c["control_id"],"passing"))
        for change in [{"complete":False},{"expected_count":3},{"records":[]},{"collected_at":"2026-01-01T00:00:00Z"},{"collected_at":"2026-01-16T00:00:00Z"},{"control_id":"CTL-002"},{"environment":"production"},{"records":[valid["records"][0]]*2}]:
            with self.subTest(change=change):
                self.assertEqual(evaluate(c,json.dumps(dict(valid,**change)).encode())["status"],"ERROR")
    def test_model_identity(self):
        c=self.controls[1]; x=json.loads(fetch(c["control_id"],"passing")); x["records"][0]["model_version"]=""
        self.assertEqual(evaluate(c,json.dumps(x).encode())["status"],"ERROR")
    def test_iam_rate(self):
        r=evaluate(self.controls[2],fetch("CTL-003"))
        self.assertEqual((r["status"],r["observed_percent"]),("FAIL",50))
    def approved(self):
        return dict(status="Approved",non_waivable=False,rating="High",approved_at="2026-01-01T00:00:00Z",expires_at="2026-01-30T00:00:00Z",compensating_verified=True,
                    approvals=[dict(role="CISO",reviewer="a",approval_ref="a1"),dict(role="Business executive",reviewer="b",approval_ref="b1")])
    def test_exception_states(self):
        e=self.approved()
        for date,expected in [("2026-01-10T00:00:00Z","ACTIVE"),("2026-01-16T00:00:00Z","DUE_14_DAYS"),("2026-01-23T00:00:00Z","DUE_7_DAYS"),("2026-01-29T00:00:00Z","DUE_1_DAY"),("2026-01-30T00:00:00Z","EXPIRED")]:
            self.assertEqual(exception_state(e,date),expected)
        for changes,expected in [({"approvals":[]},"INVALID"),({"compensating_verified":False},"INVALID"),({"non_waivable":True},"PROHIBITED"),({"expires_at":"2026-03-01T00:00:00Z"},"INVALID"),({"status":"Rejected"},"REJECTED"),({"status":"Closed"},"INVALID")]:
            self.assertEqual(exception_state(dict(e,**changes),DEMO_AS_OF),expected)
    def test_manifest_and_dashboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp); records=run(out)
            self.assertEqual([r["status"] for r in records].count("PASS"),3)
            self.assertTrue(verify_manifest(out))
            self.assertTrue((out/"dashboard.html").exists())
            (out/"summary.md").write_text("tampered")
            self.assertFalse(verify_manifest(out))
            with self.assertRaises(ValueError): run(out)
    def test_http_mock(self):
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                records=run(Path(tmp),"passing",api_port=server.server_port)
                self.assertTrue(all(r["status"]=="PASS" for r in records))
        finally:
            server.shutdown(); server.server_close(); t.join()

if __name__=="__main__": unittest.main()
