package husky.ai_release_test
import rego.v1
valid := {
  "model_id":"demo", "model_version":"2.4.0", "dataset_lineage_verified":true,
  "safety_tests_passed":true, "security_tests_passed":true, "independent_approval":true,
  "rollback_plan_verified":true, "artifact_signature_verified":true,
}
test_valid if { data.husky.ai_release.allow with input as valid }
test_each_false_denied if {
  every k in data.husky.ai_release.required_checks {
    not data.husky.ai_release.allow with input as object.union(valid,{k:false})
  }
}
test_each_missing_denied if {
  every k in data.husky.ai_release.required_checks {
    not data.husky.ai_release.allow with input as object.remove(valid,{k})
  }
}
test_wrong_type if { not data.husky.ai_release.allow with input as object.union(valid,{"safety_tests_passed":"true"}) }
test_missing_version if { not data.husky.ai_release.allow with input as object.remove(valid,{"model_version"}) }
test_null_id if { not data.husky.ai_release.allow with input as object.union(valid,{"model_id":null}) }
test_whitespace_id if { not data.husky.ai_release.allow with input as object.union(valid,{"model_id":" "}) }
test_no_service_data if { not data.husky.ai_release.allow with input as null }
