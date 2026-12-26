package husky.iam
import rego.v1
default allow := false
allow if {
  is_object(input)
  input.complete == true
  is_number(input.expected_count)
  input.expected_count > 0
  is_array(input.records)
  count(input.records) == input.expected_count
  count({r.asset_id | some r in input.records; is_string(r.asset_id); trim_space(r.asset_id) != ""}) == input.expected_count
  every r in input.records {
    r.mfa_enforced == true
    r.least_privilege_verified == true
    r.access_review_current == true
    r.authorization_verified == true
  }
}
