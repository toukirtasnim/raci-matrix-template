#!/usr/bin/env python3
"""Validate a RACI matrix CSV: exactly one Accountable, at least one
Responsible, valid letters, no duplicate tasks, overload warnings.

Usage:
    python3 raci_check.py raci-matrix.csv [--json] [--report report.md]
                          [--strict]

CSV format: first column header is `task`, remaining headers are role or
person names. Each cell is blank or one of R, A, C, I, A/R (case-insensitive).
Exit codes: 0 = READY, 1 = NOT READY (or warnings with --strict),
2 = bad input.
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

VALID = {"R", "A", "C", "I", "A/R"}
MAX_CONSULTED = 3        # more than this on one task usually stalls it
MAX_ACCOUNTABLE = 5      # one person accountable for more tasks than this


def parse(text):
    """Return (roles, rows) or raise ValueError with a plain message."""
    rows = [r for r in csv.reader(text.lstrip("\ufeff").splitlines())
            if any(c.strip() for c in r)]
    if not rows:
        raise ValueError("file is empty — expected a header row plus tasks")
    header = [c.strip() for c in rows[0]]
    if not header or header[0].lower() != "task":
        raise ValueError("first header cell must be 'task'")
    roles = header[1:]
    if len(roles) < 2:
        raise ValueError("need at least two role columns after 'task'")
    if any(not r for r in roles):
        raise ValueError("a role column header is blank")
    dupes = [r for r, n in Counter(roles).items() if n > 1]
    if dupes:
        raise ValueError(f"duplicate role column(s): {', '.join(dupes)}")
    tasks = []
    for i, raw in enumerate(rows[1:], start=2):
        cells = [c.strip() for c in raw] + [""] * (len(header) - len(raw))
        if len(raw) > len(header):
            raise ValueError(
                f"row {i} has {len(raw)} cells, header has {len(header)}")
        tasks.append((cells[0], [c.upper() for c in cells[1:]]))
    if not tasks:
        raise ValueError("no task rows — a header alone is not a matrix")
    return roles, tasks


def check(roles, tasks):
    errors, warnings = [], []
    seen = Counter(t.lower() for t, _ in tasks if t)
    accountable_load = Counter()
    for task, cells in tasks:
        if not task:
            errors.append("a task row has a blank task name")
            continue
        if seen[task.lower()] > 1:
            errors.append(f"'{task}' appears {seen[task.lower()]} times — "
                          "one row per task")
            seen[task.lower()] = 0  # report once
        bad = [(roles[i], c) for i, c in enumerate(cells)
               if c and c not in VALID]
        for role, cell in bad:
            errors.append(f"'{task}': {role} has '{cell}' — "
                          "use R, A, C, I or A/R")
        a_roles = [roles[i] for i, c in enumerate(cells) if c in ("A", "A/R")]
        r_roles = [roles[i] for i, c in enumerate(cells) if c in ("R", "A/R")]
        c_roles = [roles[i] for i, c in enumerate(cells) if c == "C"]
        if not a_roles:
            errors.append(f"'{task}': nobody is Accountable — "
                          "name exactly one A")
        elif len(a_roles) > 1:
            errors.append(f"'{task}': {len(a_roles)} Accountable "
                          f"({', '.join(a_roles)}) — exactly one A per task")
        if not r_roles:
            errors.append(f"'{task}': nobody is Responsible — "
                          "name at least one R")
        if len(c_roles) > MAX_CONSULTED:
            warnings.append(f"'{task}': {len(c_roles)} Consulted — "
                            "more than 3 usually stalls the task")
        if not any(c == "I" for c in cells):
            warnings.append(f"'{task}': nobody is Informed — "
                            "check someone does not need the outcome")
        for role in a_roles:
            accountable_load[role] += 1
    for role, n in accountable_load.items():
        if n > MAX_ACCOUNTABLE:
            warnings.append(f"{role} is Accountable for {n} tasks — "
                            "check the load is real, not a default")
    return errors, warnings


def render(roles, tasks, errors, warnings):
    verdict = "NOT READY" if errors else "READY"
    lines = [f"Verdict: {verdict}",
             f"Tasks: {len(tasks)} · Roles: {len(roles)}"]
    if errors:
        lines.append(f"\nErrors ({len(errors)}):")
        lines += [f"  - {e}" for e in errors]
    if warnings:
        lines.append(f"\nWarnings ({len(warnings)}):")
        lines += [f"  - {w}" for w in warnings]
    if not errors and not warnings:
        lines.append("Every task has exactly one Accountable and at least "
                     "one Responsible. No overload warnings.")
    elif not errors:
        lines.append("\nNo errors. Warnings are judgement calls — "
                     "fix or accept them on purpose.")
    return "\n".join(lines)


def report_md(roles, tasks, errors, warnings):
    verdict = "NOT READY" if errors else "READY"
    out = ["# RACI check report", "",
           f"**Verdict: {verdict}** — {len(tasks)} tasks, "
           f"{len(roles)} roles ({', '.join(roles)}).", ""]
    out.append("## Errors" if errors else "## Errors\n\nNone.")
    out += [f"- {e}" for e in errors]
    out.append("\n## Warnings" if warnings else "\n## Warnings\n\nNone.")
    out += [f"- {w}" for w in warnings]
    out.append("\nRule: exactly one Accountable and at least one "
               "Responsible per task.")
    return "\n".join(out) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Validate a RACI matrix CSV (one A, at least one R).")
    p.add_argument("csv_file", help="path to the RACI matrix CSV")
    p.add_argument("--json", action="store_true",
                   help="machine-readable output")
    p.add_argument("--report", metavar="PATH",
                   help="also write a Markdown report to PATH")
    p.add_argument("--strict", action="store_true",
                   help="warnings also exit 1")
    args = p.parse_args(argv)
    path = Path(args.csv_file)
    if not path.is_file():
        print(f"error: no such file: {args.csv_file}", file=sys.stderr)
        return 2
    try:
        roles, tasks = parse(path.read_text(encoding="utf-8-sig"))
    except (ValueError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    errors, warnings = check(roles, tasks)
    if args.report:
        try:
            Path(args.report).write_text(
                report_md(roles, tasks, errors, warnings), encoding="utf-8")
        except OSError as exc:
            print(f"error: cannot write report: {exc}", file=sys.stderr)
            return 2
    if args.json:
        print(json.dumps({
            "verdict": "NOT READY" if errors else "READY",
            "tasks": len(tasks), "roles": roles,
            "errors": errors, "warnings": warnings}, indent=2))
    else:
        print(render(roles, tasks, errors, warnings))
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
