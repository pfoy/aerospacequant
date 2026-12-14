#!/bin/sh
set -eu
node docs/flagships/test.mjs
node docs/flagships/report.mjs | cmp - docs/flagships/report.html
for file in tests/*.mjs; do node "$file"; done
for file in annual quarters obligations orbit recovery; do python3 -B "tests/$file.py"; done
if [ "$#" -gt 0 ]; then python3 -B tests/built.py "$1"; fi
