#!/bin/sh
# One-command demo: clean matrix passes, broken matrix is caught.
set -u
cd "$(dirname "$0")/.." || exit 2
echo "== Clean matrix (expect READY, exit 0) =="
python3 raci_check.py examples/clean-raci.csv
echo "exit code: $?"
echo
echo "== Broken matrix (expect NOT READY, exit 1) =="
python3 raci_check.py examples/broken-raci.csv
echo "exit code: $?"
