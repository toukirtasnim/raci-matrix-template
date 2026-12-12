# RACI Matrix — blank template guide

Copy `raci-matrix.csv`, rename the role columns, add one row per task.

| Column | What to write |
|---|---|
| `task` | The task or decision, as an action: "Approve scope and budget", not "Budget" |
| Role columns | One column per role or named person. Rename, add, or remove columns freely |

| Letter | Meaning |
|---|---|
| `R` | Responsible — does the work. At least one per task |
| `A` | Accountable — owns the outcome. Exactly one per task |
| `C` | Consulted — input before the decision |
| `I` | Informed — told after the decision |
| `A/R` | Accountable and Responsible in one person |
| blank | Not involved |

Worked fictional example: `examples/clean-raci.csv` (a checkout change).
Deliberately broken example: `examples/broken-raci.csv`.
Check yours: `python3 raci_check.py my-raci.csv`
