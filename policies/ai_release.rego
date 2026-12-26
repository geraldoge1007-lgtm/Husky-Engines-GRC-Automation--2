package husky.ai_release
import rego.v1

default allow := false

required_checks := {
  "dataset_lineage_verified", "safety_tests_passed", "security_tests_passed",
  "independent_approval", "rollback_plan_verified", "artifact_signature_verified",
}
nonempty_string(x) if {
  is_string(x)
  trim_space(x) != ""
}
deny contains "Input is not an object" if { not is_object(input) }
deny contains msg if {
  is_object(input)
  some check in required_checks
  object.get(input, check, false) != true
  msg := sprintf("Required check failed: %s", [check])
}
deny contains msg if {
  is_object(input)
  some field in {"model_id", "model_version"}
  not nonempty_string(object.get(input, field, null))
  msg := sprintf("Missing or invalid %s", [field])
}
allow if {
  is_object(input)
  count(deny) == 0
}
