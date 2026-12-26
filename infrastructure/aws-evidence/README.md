# Infrastructure as code example — do not apply

Example only for CTL-004, CTL-007 and evidence governance. AWS S3 versioning, blocking public access, default KMS encryption, TLS transport and Object Lock compliance retention. Compliance mode can make objects undeletable for the retention period and generate costs. No cloud resources are created by the portfolio. **Do not run terraform apply.** This is not a complete production design: add scoped IAM writer/reader roles, explicit encryption headers if required, KMS policy, audit logging, backup, data residency and independently approved retention/deletion procedures. Test with a dedicated non-production account after authorization.

Validate locally with `terraform fmt -check`, `terraform init -backend=false`, `terraform validate`. Initialization downloads providers. These commands do not prove live controls. Commit a reviewed provider lockfile after first initialization.
