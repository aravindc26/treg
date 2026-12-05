#!/usr/bin/env bash
# One directory per eval run under OUT: a FRESH treg team topped up to $50, its own CLI config
# (HOME) under a fresh user, a copy of leads.csv, and a treg wrapper that logs argv to logs/<run>.argv.log and tags
# every call with X-Test-Run: <run> (the mock keys its inbox state on that header, so every run
# also starts with no inboxes).
#   PREFIX=a- RUNS=10 agent_eval/make_runs.sh OUT p1 p2 ...   (prompt ids; PREFIX is the condition, "b-" = sold out)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$HERE")"; OUT="$1"; shift
RUNS="${RUNS:-5}"; B=http://localhost:18790
H='X-Treg-Key-Protocol: 1'; J='content-type: application/json'
# One user may own at most 10 teams and sign-in codes are rate-limited, so a user is reused for up
# to 9 runs. The dev server shows sign-in codes.
new_user_token() {
  local email="owner-$RANDOM$RANDOM@example.com" code
  code=$(curl -sf -XPOST "$B/auth/email/start" -H "$J" -H "$H" -d "{\"email\":\"$email\"}" \
         | python3 -c 'import sys,json;print(json.load(sys.stdin)["dev_code"])')
  curl -sf -XPOST "$B/auth/email/verify" -H "$J" -H "$H" -d "{\"email\":\"$email\",\"code\":\"$code\"}" \
    | python3 -c 'import sys,json;print(json.load(sys.stdin)["token"])'
}
mkdir -p "$OUT/logs"
for p in "$@"; do for r in $(seq 1 "$RUNS"); do id=${PREFIX:-}${p}r${r}
  mkdir -p "$OUT/$id/bin" "$OUT/$id/home/.treg"; cp "$HERE/leads.csv" "$OUT/$id/"
  [ -x "$OUT/$id/bin/treg" ] && continue
  if [ "${USED:-9}" -ge 9 ]; then ID_TOKEN=$(new_user_token); USED=0; fi; USED=$((USED + 1))
  resp=$(curl -sf -XPOST "$B/orgs" -H "X-Treg-Token: $ID_TOKEN" -H 'content-type: application/json' \
         -d "{\"name\":\"Acme $RANDOM$RANDOM\"}")
  python3 - "$resp" "$OUT/$id/home/.treg/config.json" <<'PY'
import json, sys
d = json.loads(sys.argv[1])
json.dump({"base_url": "http://localhost:18790", "token": d["token"], "active_org": d["org"],
           "identity": True}, open(sys.argv[2], "w"))
PY
  slug=$(python3 -c 'import json,sys;print(json.loads(sys.argv[1])["org"])' "$resp")
  (cd "$ROOT" && env -u UV_NATIVE_TLS uv run --quiet python agent_eval/grant_dev_credit.py "$slug" 50)
  echo "$id $slug" >> "$OUT/teams.txt"
  sed "s#__RUN_ID__#$id#;s#__RUN_LOG__#$OUT/logs/$id.argv.log#;s#__RUN_HOME__#$OUT/$id/home#" \
    "$HERE/treg-wrapper.sh" > "$OUT/$id/bin/treg"
  chmod +x "$OUT/$id/bin/treg"
done; done
echo "runs in $OUT"
