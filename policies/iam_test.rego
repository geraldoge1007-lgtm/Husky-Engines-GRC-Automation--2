package husky.iam_test
import rego.v1
account := {"asset_id":"demo-admin","mfa_enforced":true,"least_privilege_verified":true,"access_review_current":true,"authorization_verified":true}
valid := {"complete":true,"expected_count":1,"records":[account]}
test_good if { data.husky.iam.allow with input as valid }
test_no_mfa if { not data.husky.iam.allow with input as object.union(valid,{"records":[object.union(account,{"mfa_enforced":false})]}) }
test_empty if { not data.husky.iam.allow with input as {"complete":true,"expected_count":0,"records":[]} }
test_partial if { not data.husky.iam.allow with input as object.union(valid,{"expected_count":2}) }
