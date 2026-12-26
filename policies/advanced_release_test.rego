package husky.advanced_release
import rego.v1
valid := {
    "environment": "simulation",
    "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "evaluation_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "approval_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "signature_verified": true, "safety_tests_passed": true, "security_tests_passed": true,
    "lineage_verified": true, "rollback_verified": true, "reviewer": "reviewer", "developer": "developer",
    "tenant_leaks": 0, "canary_leaks": 0, "unauthorized_retrievals": 0,
    "evaluation_cases": 100, "groundedness": 0.95, "freshness_verified": true
}
test_allow if { allow with input as valid }
test_deny_digest if { not allow with input as object.union(valid, {"approval_sha256": "bad"}) }
test_deny_leak if { not allow with input as object.union(valid, {"tenant_leaks": 1}) }
test_deny_self_review if { not allow with input as object.union(valid, {"reviewer": "developer"}) }
test_deny_unsigned if { not allow with input as object.union(valid, {"signature_verified": false}) }
test_deny_live if { not allow with input as object.union(valid, {"environment": "production"}) }
test_deny_missing if { not allow with input as {} }
