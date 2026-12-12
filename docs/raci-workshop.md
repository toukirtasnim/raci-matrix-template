# Run a 45-minute RACI workshop

Goal: leave the room with one agreed Accountable per task — not a filled grid nobody believes.

1. **List tasks (10 min).** Decisions and deliverables only, as actions. If a row has no clear finish, split it.
2. **Name roles (5 min).** Roles if people rotate, names if accountability is personal. Maximum about eight columns; more means the scope is two matrices.
3. **Assign A first (15 min).** For each task, ask "who is answerable if this slips?" Exactly one name. If two people claim it, that argument is the value of the session — settle it here.
4. **Assign R, then C and I (10 min).** At least one R. Consulted means input before; keep it to three or fewer. Informed means told after.
5. **Check and agree (5 min).** Run `python3 raci_check.py your-raci.csv --report raci-report.md`. Fix every error live. Read the warnings aloud and accept or fix each on purpose. Attach the report to the meeting record.

Revisit when scope, sponsor, or team changes — a stale matrix sends updates to the wrong people.
