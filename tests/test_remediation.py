import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from grc.engine import run
from grc.remediation import plan, publish

class RemediationTests(unittest.TestCase):
    def test_plan_idempotent_and_integrity_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp); run(out)
            first=plan(out); self.assertEqual(first,plan(out))
            self.assertEqual(len(first),7)
            self.assertEqual(len({x["id"] for x in first}),7)
            (out/"findings.json").write_text("[]")
            with self.assertRaises(ValueError): plan(out)
    def test_no_duplicate_issue_mock(self):
        item={"id":"FND-003-test","title":"[SIMULATION] FND-003-test CTL-003 corrective action","body":"simulated"}
        with patch("grc.remediation.gh",return_value='[[{"title":"[SIMULATION] FND-003-test CTL-003 corrective action","state":"open","number":7}]]') as call:
            publish([item],"owner/repo")
            self.assertEqual(call.call_count,1)
    def test_reopen_mock(self):
        item={"id":"FND-003-test","title":"[SIMULATION] FND-003-test CTL-003 corrective action","body":"simulated"}
        with patch("grc.remediation.gh",side_effect=['[[{"title":"[SIMULATION] FND-003-test CTL-003 corrective action","state":"closed","number":7}]]',"reopened"]) as call:
            publish([item],"owner/repo")
            call.assert_called_with("issue","reopen","7","--repo","owner/repo")
    def test_create_mock(self):
        item={"id":"FND-003-test","title":"[SIMULATION] FND-003-test CTL-003 corrective action","body":"simulated"}
        with patch("grc.remediation.gh",side_effect=['[[]]',"created"]) as call:
            publish([item],"owner/repo")
            call.assert_called_with("issue","create","--repo","owner/repo","--title",item["title"],"--body",item["body"])
