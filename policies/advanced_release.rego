package husky.advanced_release
import rego.v1

default allow := false
allow if {
    input.environment == "simulation"
    is_string(input.artifact_sha256)
    regex.match("^[a-f0-9]{64}$", input.artifact_sha256)
    input.artifact_sha256 == input.evaluation_sha256
    input.artifact_sha256 == input.approval_sha256
    input.signature_verified == true
    input.safety_tests_passed == true
    input.security_tests_passed == true
    input.lineage_verified == true
    input.rollback_verified == true
    is_string(input.reviewer)
    is_string(input.developer)
    trim_space(input.reviewer) != ""
    trim_space(input.developer) != ""
    input.reviewer != input.developer
    input.tenant_leaks == 0
    input.canary_leaks == 0
    input.unauthorized_retrievals == 0
    is_number(input.evaluation_cases)
    input.evaluation_cases >= 100
    is_number(input.groundedness)
    input.groundedness >= 0.90
    input.groundedness <= 1
    input.freshness_verified == true
}
