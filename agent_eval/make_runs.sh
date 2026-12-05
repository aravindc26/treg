#!/usr/bin/env bash
# Create one directory per eval run under $1 (default ./runs): its own copy of leads.csv and a
# treg wrapper that logs argv to logs/<run>.argv.log and tags calls with X-Test-Run: <run>.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; OUT="${1:-$HERE/runs}"
mkdir -p "$OUT/logs"
for p in 1 2 3 4; do for r in 1 2 3; do id=p${p}r${r}
  mkdir -p "$OUT/$id/bin"; cp "$HERE/leads.csv" "$OUT/$id/"
  sed "s#__RUN_ID__#$id#;s#__RUN_LOG__#$OUT/logs/$id.argv.log#" "$HERE/treg-wrapper.sh" > "$OUT/$id/bin/treg"
  chmod +x "$OUT/$id/bin/treg"
done; done
echo "runs in $OUT"
