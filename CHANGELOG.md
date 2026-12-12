# Changelog

## 1.0.0 — 2026-12-11
- Automated Excel workbook (`raci-matrix-template.xlsx`): Dashboard with KPI
  tiles, load-per-role table and charts, R/A/C/I/A/R dropdowns, conditional
  formatting (multiple A / no R red, overload amber), Instructions sheet.
- RACI matrix template (CSV + Markdown) with worked and broken fictional examples.
- Validator: exactly-one-Accountable, at-least-one-Responsible, invalid letters,
  duplicate tasks/roles, consulted/informed/overload warnings.
- `--json`, `--report`, `--strict`; exit codes 0/1/2. 32 tests, stdlib only.
