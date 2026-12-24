#!/bin/sh
set -eu
node docs/flagships/test.mjs
node docs/flagships/report.mjs | cmp - docs/flagships/report.html
for file in tests/*.mjs; do
  if [ "$file" != tests/interactions.mjs ]; then node "$file"; fi
done
for file in annual quarters obligations vintages orbit recovery product_health schedules launch_budget daily refresh; do python3 -B "tests/$file.py"; done
if [ "$#" -gt 0 ]; then
  python3 -B tests/public_site.py "$1"
  python3 -B tests/built.py "$1"
  node scripts/discovery.mjs "$1" > /dev/null
  python3 -B tests/profiles.py "$1"
  python3 -B tests/editorial.py "$1"
  python3 -B tests/evidence.py "$1"
  python3 -B tests/release.py "$1"
  node tests/measurement.mjs "$1"
  node tests/interactions.mjs "$1"
fi
