# Changelog

## 1.1.0 (23 December 2026)

- Tests for the report, the alert (job summary and webhook) and the chart; CI fails below 80% coverage (87% today).
- Lint with ruff in CI; dependency ranges bounded by major version.
- Dependency audits with pip-audit, CodeQL static analysis and weekly Dependabot updates; a security policy that
  records the one accepted Pillow advisory and why it does not apply.
- CI runs on pull requests and on main, with read-only permissions and current GitHub Actions.

## 1.0.0 (October 2026)

First release.

- Three invented systems (transactions, a client file feed, billing) reconciled day by day with dbt on DuckDB:
  counts and amounts per source-day, and the records behind every break with a reason.
- Six planted errors found with the right reason and no false alarms on the clean days.
- A scheduled validation with a job summary and an optional webhook alert, and a live console that injects random
  faults every morning and scores the checks against them.
