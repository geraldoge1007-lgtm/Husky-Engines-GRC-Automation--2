# Validation record

Executed locally in a Linux environment with Python 3.12.16 and PyYAML 6.0.3 on December 25, 2026. All inputs are simulated; fixed snapshot as-of is 2026-01-15T12:00:00Z.

| Check | Result |
|---|---|
| Catalog linkage validation: 10 risks, controls, mappings | PASS |
| Python unittest discovery | 16 tests passed (including many per-check subcases), see sample-output/local-test-log.txt |
| Ten controls, passing fixture | 10 PASS; enforce exit 0 |
| Mixed fixture | 3 PASS, 5 FAIL, 2 ERROR; enforce exit 1 |
| Actual HTTP GET against localhost mock | PASS (all ten endpoints) |
| Missing, stale, incomplete, malformed evidence and duplicate scope | ERROR as expected |
| Risk thresholds and safety escalation | PASS |
| Exception duration, approval rules, expiry and non-waivable handling | PASS |
| Remediation plan, idempotency and create/reopen operations | PASS with mocked GitHub CLI calls only |
| SHA-256 artifact verification and detected tampering | PASS |
| Both packaged sample manifests | PASS |
| GitHub Actions YAML parsing / top-level and job structure | PASS, not actionlint or hosted execution |
| Python bytecode compile check | PASS |

## Not locally executed

- OPA executable, Terraform executable and Windows PowerShell were unavailable. Rego files and Terraform examples were authored but **not locally compiled or executed**. Their corresponding workflows and guide contain reproducible commands.
- GitHub workflows, actual issue creation, rule enforcement, action pin resolution, permission and deployment review settings were not executed on GitHub. The common action pins need independent verification; OPA and HashiCorp setup actions remain version-tagged.
- No live source API, safety system, scanner, artifact registry, cloud account, credential, or actual audit was used. The fixture booleans represent hypothetical upstream results, not proof of actual control operation.
- No real notification delivery or automated independent closure. Local expiry monitoring emits a dry-run plan; real delivery needs approved integration.
- No Terraform cloud resources created. No GitHub account modified. No real controls or risks certified.

## Reproducing the checks

From repository root:
```sh
python -m pip install -r requirements.txt
python -m grc validate
python -m unittest discover -s tests -v
python -m grc run --scenario passing --out out/passing --enforce
python -m grc run --scenario mixed --out out/mixed --enforce
python -m grc verify out/mixed
```
Intentional failure in mixed must return 1. Use new output directories on repeated runs. The packaged samples include actual local runs; their results are simulations.
