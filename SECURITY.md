# Security

This is a portfolio project on invented data; it holds no personal or customer data.

## Reporting a problem

Please report a vulnerability privately through GitHub's
[security advisory form](https://github.com/AshokReddy010/data-validation-framework/security/advisories/new) rather than in a public
issue. I aim to reply within a week.

## What is in place

- **Supply chain:** `pip-audit` on every pull request and every week ([security.yml](.github/workflows/security.yml)),
  CodeQL static analysis, and weekly Dependabot updates that must pass the full test suite before merging.
- **Secrets:** none in the repository. Workflows get only the permissions they need, declared per workflow.
- **Known, accepted:** Pillow 13.0.0 has CVE-2026-137940 with no fixed release yet. Pillow comes in only through
  matplotlib, which draws the README chart from this project's own simulated data; no untrusted image is ever
  opened. The audit skips this one ID and will be re-checked when a fix ships.
