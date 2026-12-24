#!/usr/bin/env bash
# Runs the unit tests and a smoke pass over every CLI command.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "grok-zero check"
python3 -m unittest discover -s tests -v
python3 -m grok_zero --version
python3 -m grok_zero lanes > /dev/null
python3 -m grok_zero free > /dev/null
python3 -m grok_zero ultra > /dev/null
for m in ultra raw-analyst deepsearch architect quant x-engine; do python3 -m grok_zero ultra "$m" > /dev/null; done
python3 -m grok_zero ultra --all > /dev/null
python3 -m grok_zero route "fix the failing login test" > /dev/null
python3 -m grok_zero plan "monitor my inbox daily" > /dev/null
python3 -m grok_zero skills > /dev/null
python3 -m grok_zero run "write a post about grok bot" --frame 8 > /dev/null
echo "all checks passed"
