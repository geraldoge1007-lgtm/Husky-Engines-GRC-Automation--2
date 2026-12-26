import unittest,hashlib
from datetime import datetime,timezone
from saas.catalog import load,validate
from saas.checks import retrieve,storage_failures,release_failures
class SaaSTests(unittest.TestCase):
    def test_catalog(self): validate(load())
    def test_tenant(self):
        docs=[dict(tenant="A",readers=["alice"],text="ALPHA"),dict(tenant="B",readers=["alice"],text="BETA"),dict(tenant="A",readers=["bob"],text="SECRET")]
        self.assertEqual(retrieve(dict(authenticated=True,tenant="A",principal="alice"),docs),["ALPHA"])
        self.assertEqual(retrieve(dict(authenticated=False,tenant="A",principal="alice"),docs),[])
        self.assertEqual(retrieve(dict(authenticated=True,tenant="A"),docs),[])
    def test_storage(self):
        good=dict(pap="enforced",ubla=True,location="US",members=["serviceAccount:lab"],kms="approved")
        self.assertEqual(storage_failures(good,{"US"},"approved"),[])
        for bad in (dict(pap="inherited"),dict(ubla=False),dict(location="EU"),dict(members=["allUsers"]),dict(kms=None)):
            self.assertTrue(storage_failures(dict(good,**bad),{"US"},"approved"))
        with self.assertRaises(ValueError): storage_failures({},{"US"})
    def test_release(self):
        now=datetime(2026,1,15,tzinfo=timezone.utc); artifact=b"synthetic-model"
        good=dict(artifact_sha256=hashlib.sha256(artifact).hexdigest(),model_version="v1",dataset_id="ds1",reviewer="reviewer",developer="developer",approved=True,tenant_leaks=0,sensitive_canary_leaks=0,unauthorized_retrievals=0,evaluation_cases=100,groundedness=.95,evaluated_at="2026-01-15T00:00:00Z")
        self.assertEqual(release_failures(artifact,good,now),[])
        for bad in (dict(artifact_sha256="other"),dict(reviewer="developer"),dict(approved=False),dict(tenant_leaks=1),dict(groundedness=.7),dict(evaluation_cases=0),dict(evaluated_at="2025-01-01T00:00:00Z")):
            self.assertTrue(release_failures(artifact,dict(good,**bad),now))
if __name__=="__main__": unittest.main()
