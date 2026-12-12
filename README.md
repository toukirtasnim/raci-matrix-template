# RACI Matrix Template

Free RACI matrix template for project managers and delivery teams: an automated Excel workbook with a live dashboard, plus CSV + Markdown and a validator that checks the two rules every RACI chart breaks: exactly one Accountable per task, and at least one Responsible. No sign-up, nothing to install beyond Python 3.

[![tests](https://github.com/toukirtasnim/raci-matrix-template/actions/workflows/test.yml/badge.svg)](https://github.com/toukirtasnim/raci-matrix-template/actions/workflows/test.yml)

![RACI matrix example with tasks, roles, and a READY verdict](assets/raci-matrix.svg)

**Before:** two people think they approve the budget, nobody owns testing, and the go/no-go meeting discovers it live.
**After:** one command names every task with two Accountable, no Responsible, or an invalid letter — before the meeting.

## Excel workbook — start here

Open `raci-matrix-template.xlsx`. It has three sheets:

| Sheet | What it does |
|---|---|
| **Dashboard** | Live KPI tiles (tasks, roles, tasks OK, tasks to fix, wrong # Accountable, no Responsible), a load-per-role table with overload flags, and charts for Accountable vs Responsible per role and tasks OK vs to fix — all formulas over the matrix |
| **RACI Matrix** | The matrix itself, pre-filled with the fictional worked example and formatted for 30 task rows. Every letter cell is a dropdown (R/A/C/I/A/R); # Accountable, # Responsible, # Consulted and Verdict columns calculate themselves |
| **Instructions** | Two-minute guide: the letters, the two rules, overload, adding roles |

Colour does the checking: A is dark teal, A/R purple, R green, C amber, I
blue-grey. A task with two Accountable or no Responsible turns its counts and
verdict red, and the Dashboard tasks-to-fix tile rises. Accountable for more
than 5 tasks flags overload — the same threshold the validator warns on.
Filters are on, the task column is frozen, and both sheets print landscape
fit-to-width.

## Quickstart — value in 5 minutes

```sh
git clone https://github.com/toukirtasnim/raci-matrix-template.git
cd raci-matrix-template
sh examples/demo.sh
```

Output:

```text
== Clean matrix (expect READY, exit 0) ==
Verdict: READY
Tasks: 6 · Roles: 5
Every task has exactly one Accountable and at least one Responsible. No overload warnings.
exit code: 0

== Broken matrix (expect NOT READY, exit 1) ==
Verdict: NOT READY
Tasks: 5 · Roles: 5

Errors (8):
  - 'Approve scope and budget': 2 Accountable (Sponsor, Project manager) — exactly one A per task
  ... (7 more errors named in full when you run it)
```

Then check your own matrix:

```sh
cp examples/clean-raci.csv my-raci.csv
python3 raci_check.py my-raci.csv --report raci-report.md
```

## Make it yours

1. Open `raci-matrix-template.xlsx` and replace the fictional example (or copy `raci-matrix.csv` / `examples/clean-raci.csv`), then rename the role columns to your roles or people.
2. One row per task or decision. One letter per cell: `R`, `A`, `C`, `I`, or `A/R`. Blank means not involved.
3. Run the validator before you share it. Fix every error it names; warnings are judgement calls.

`raci-matrix.md` explains every letter and column. `docs/raci-workshop.md` is a 45-minute session script for agreeing the matrix with your team.

## The letters

| Letter | Meaning | Rule the validator checks |
|---|---|---|
| `R` Responsible | Does the work | At least one per task |
| `A` Accountable | Owns the outcome, approves | Exactly one per task |
| `C` Consulted | Input before the decision | Warning if more than 3 on one task |
| `I` Informed | Told after the decision | Warning if nobody is informed |
| `A/R` | Accountable and does the work | Counts as both A and R |

## Options and exit codes

| Option | What it does |
|---|---|
| `--json` | Machine-readable verdict, errors, warnings |
| `--report PATH` | Writes a Markdown report for the meeting record |
| `--strict` | Warnings also fail (exit 1) |

| Exit code | Meaning |
|---|---|
| 0 | READY — no errors |
| 1 | NOT READY — errors found (or warnings with `--strict`) |
| 2 | Bad input — missing file, wrong header, duplicate role, empty file |

## FAQ

**Is there a free RACI matrix template?**
Yes — this one. `raci-matrix-template.xlsx` is a proper automated workbook (dashboard, charts, letter dropdowns, red flags for two Accountable or no Responsible), with CSV and Markdown alongside. MIT licensed, no sign-up or email.

**What does RACI stand for?**
Responsible (does the work), Accountable (owns the outcome), Consulted (input before), Informed (told after).

**Can one person be both A and R?**
Yes — write `A/R`. The validator counts it as both. Common in small teams.

**How many Accountable per task?**
Exactly one. Two Accountable means nobody is accountable when it slips — that is the first error the validator names.

**Roles or named people in the columns?**
Roles when people rotate, names when accountability is personal. Either works; the validator only reads the headers.

**Does it work with RASCI or DACI?**
No. This template is RACI only, on purpose — one model, checked properly. Letters outside R/A/C/I/A/R are reported as errors.

**Can I use it for a client or commercial project?**
Yes, MIT license. Keep the copyright notice and use it anywhere.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `first header cell must be 'task'` | Header row renamed or missing | First cell must be exactly `task` |
| `duplicate role column(s)` | Same role twice | Merge the columns or rename one |
| `no task rows` | Blank template checked as-is | Add at least one task row |
| `has 'X' — use R, A, C, I or A/R` | Invalid letter in a cell | Use only R, A, C, I, A/R, or blank |
| Exit code 2, `no such file` | Wrong path | Run from the repo root or pass the full path |

## What it does NOT do

It does not decide who should be Accountable — that is a conversation, and `docs/raci-workshop.md` helps you run it. The validator does not read `.xlsx` directly; save or export the RACI Matrix sheet as CSV first. It does not judge whether the right tasks are listed.

## More from this series

Free PM and governance templates by the same author, same rules — worked example, validator, no sign-up:

- [raid-log-template](https://github.com/toukirtasnim/raid-log-template) — RAID log in Excel + Markdown with cutover checklist and UAT tracker
- [stakeholder-register-template](https://github.com/toukirtasnim/stakeholder-register-template) — stakeholder register with engagement-gap checks
- [ai-agent-register-template](https://github.com/toukirtasnim/ai-agent-register-template) — AI agent register with owner and kill-switch checks
- [cutover-checklist-validator](https://github.com/toukirtasnim/cutover-checklist-validator) — go-live plan checked for GO / NO-GO

## Tests

```sh
python3 -m unittest discover -s tests
```

32 tests, standard library only. Found a bug or want a variant? Open an issue — templates are in `.github/ISSUE_TEMPLATE/`.

MIT licensed. Built by [Toukir Tasnim Chowdhury](https://github.com/toukirtasnim) — one useful repo a day.
