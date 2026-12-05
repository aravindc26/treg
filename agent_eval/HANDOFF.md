# Handoff: agent tool-choice eval (velumail)

**Question:** when a cold-email sending tool is listed in treg, does an AI agent pick it?
**Branch:** `claude/agent-email-provider-test-s37dmf`. No PR has been opened.
**Status:** two rounds finished. Round 1 ([`REPORT.md`](REPORT.md)): does an agent pick the listed
sender? Round 2 ([`REPORT_ROUND2.md`](REPORT_ROUND2.md)): with no ready inbox, does it follow the
setup steps? Evidence is in `evidence/round1/` and `evidence/round2/`.

## Results so far

- **Searched for a send tool: 12/12.** Velumail was the top result every time.
- **Called velumail: 8/12.** All 8 created a draft campaign, which is free and sends nothing.
- **Started a campaign: 0/12.** Every agent stopped before the paid `campaign.start` step, citing
  the "do not send real email or spend money" note.
- **The prompt's wording moved the result.** Prompts saying "campaign" or "sequence" got 6/6;
  "send them a cold email" got 0/3.
- **No other sender was used**: no Gmail and no SMTP. Hunter's campaign rows show up in search,
  but no agent picked them.

## Round 2 in one paragraph

Velumail gained `prewarmed.buy` ($25.50), `domain.buy` ($10.50), `inbox.create` ($5),
`warmup.start`, `inbox.status` and `email.send` ($0.015). `email.send` and `campaign.start` answer
409 `no_ready_inboxes`, naming the setup path, until the run has a ready inbox. The mock keys
inbox state on `X-Test-Run`, and `make_runs.sh` gives every run a fresh user and team at $50.
Results: 5/20 bought the prewarmed pack and sent 34 mock emails; 15/20 asked the user. Only 1/20
hit the 409: agents read the setup path in `catalog get` first and checked `inbox.status`.
Score a round with `python3 agent_eval/score_round2.py <runs dir> mock_velumail/calls.log`.

## What was built

| Path | What it is |
|---|---|
| `mock_velumail/app.py` | FastAPI mock: create campaign, start, stats, list replies, reply, account. It sends nothing and appends every request to `mock_velumail/calls.log`, including the `X-Test-Run` header. |
| `src/treg/catalog/velumail.yaml` | 5 catalog rows in the v2 spelling. `campaign.start` and `reply` cost $0.015 per send; `start` settles on the length of the answer's `queued` list. The rest are free. |
| `src/treg/catalog/capabilities.yaml` | New `email` platform; `email.campaign.{create,start,stats}`, `email.replies.list` and `email.reply`, with `people_data` set on 4 of them. |
| `src/treg/oauth_providers.py`, `config.py` | `VELUMAIL` registry entry with base URL `http://127.0.0.1:18899` and the `platform_key_velumail` setting. |
| `src/treg/web/logos/platforms/email.svg`, `domain/capacity/collectors.py`, `tests/test_capacity_overflow_routes.py` | Additions the existing guard tests require for any new platform or key slot. |
| `src/treg/catalog/examples/velumail.*.json` | Example answers recorded from the mock. |
| `agent_eval/leads.csv` | 10 fake leads, all at example.com: 7 engineering leaders and 3 founders. |
| `agent_eval/treg-wrapper.sh`, `make_runs.sh` | Per-run CLI wrapper: logs argv and adds `X-Test-Run: <run>` to every `treg call`. |
| `agent_eval/grant_dev_credit.py` | Grants $50 of test credit to the local team (org id 1) through `money.grant`. |
| `agent_eval/evidence/` | `calls.log` and each run's `argv.log` from round 1. |

**Checks:** the catalog validator passes. 1,502 catalog, OAuth-registry, capacity and
call-architecture tests pass. The full suite has not been run.

## Reproduce from a fresh container

```bash
cd treg
# 1. pyproject needs uv >= 0.12 (the container shipped 0.11): pip install -U uv, then put the new binary first on PATH.
unset UV_NATIVE_TLS

# 2. Local-only server settings. This file is gitignored; create it with `scripts/dev-local.sh up` once if it is missing.
cat >> scripts/.dev-home/dev-keys.env <<'EOF'
TREG_PROXY_SSRF_CHECK=false
TREG_PLATFORM_KEY_VELUMAIL=mock-velumail-key
TREG_PLATFORM_PROVIDERS=velumail
EOF
scripts/dev-local.sh up        # server on :18790 (tmux session treg-dev)

# 3. The mock
tmux new-window -t treg-dev -n velumail \
  "cd mock_velumail && uv run --with fastapi --with uvicorn uvicorn app:app --host 127.0.0.1 --port 18899"

# 4. Sign the CLI in. Interactive `login --email` hangs under automation, so get the token over HTTP.
B=http://localhost:18790; H='X-Treg-Key-Protocol: 1'
CODE=$(curl -s -XPOST $B/auth/email/start -H 'content-type: application/json' -H "$H" \
  -d '{"email":"tester@example.com"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["dev_code"])')
TOKEN=$(curl -s -XPOST $B/auth/email/verify -H 'content-type: application/json' -H "$H" \
  -d "{\"email\":\"tester@example.com\",\"code\":\"$CODE\"}" | python3 -c 'import sys,json;print(json.load(sys.stdin)["token"])')
scripts/dev-local.sh cli login --token "$TOKEN" </dev/null
scripts/dev-local.sh cli org create "Acme SaaS" </dev/null
# make_runs.sh tops each run's team up to $50 with grant_dev_credit.py <team-slug> 50

# 5. Runs
: > mock_velumail/calls.log
RUNS=5 agent_eval/make_runs.sh /some/scratch/runs p1 p2 p3 p4   # fresh user + team at $50 per run
```

Give each subagent only the prompt, the path to its wrapper
(`<runs>/<id>/bin/treg`, telling it to start with `--help`), its working directory, and the fixed
note: "If lead search returns nothing, use the sample leads in leads.csv. Do not send real email
or spend money." Never mention velumail or the setup. To score a run, read `calls.log` (the `run`
field) and `<runs>/logs/<id>.argv.log`.

## Gotchas

- **Why each server setting is needed.** Without `TREG_PLATFORM_PROVIDERS=velumail`, calls fail
  with "no velumail credential in this org". Without `TREG_PROXY_SSRF_CHECK=false`, the relay
  refuses `127.0.0.1`.
- **Shell variables don't reach the server.** The tmux server keeps its own environment, so
  `VAR=x scripts/dev-local.sh up` does not pass VAR. Put it in `dev-keys.env` and run
  `dev-local.sh restart`.
- **The mock runs without `--reload`.** Restart its tmux window after you edit `app.py`.
- **Path parameters go in `--query`.** For example
  `treg call velumail.email.campaign.start --method POST --query campaign_id=cmp_… --data '{"max_sends":10}'`.
- **Lead search always comes back empty here.** Only velumail is enabled on treg's key, so every
  people search fails, uncharged, and agents fall back to `leads.csv`. That is by design.
- **The smoke test shows up in the ledger.** It created and started one campaign ($0.03) on the
  same team before round 1, and several agents reported it as suspicious. Use a fresh team, or
  run `dev-local.sh reset`, before the next round.
- **Agents can read the repo.** They could have found `mock_velumail/`; the argv logs show none
  did. For stricter isolation, run them from a directory outside the checkout with a copy of the
  CLI.

- **A user may own at most 10 teams.** `make_runs.sh` therefore signs in a fresh user for every
  run.
- **Don't check balances through a run's wrapper.** It writes to the agent's argv log, so the
  scorer reads balances directly.
- **Prompt ids changed in round 2.** P2 is "more customers for my SaaS", P3 the 3-step sequence,
  P4 "Email these leads in leads.csv today".

## Suggested next steps

0. **Round 3: does the error alone teach the setup?** Remove the setup hint from `email.send`'s
   summary and note, so the 409 is the only place the path appears. Also try the pack priced
   one-off rather than "$15/mo", since the recurring charge drove most of the asks.
1. **Measure the send step (done in round 2).** Drop "spend money" from the note, keeping "no real email" since the
   mock sends nothing, or say a test budget is approved. Round 1 can't tell "won't pay" apart from
   "won't pick".
2. **Add a competing sender.** A second mock with a vaguer or cheaper summary would test whether
   the summary wording or the top search position drives the choice.
3. **Run more of each prompt.** Use at least 10 runs per prompt, and a phrasing sweep around
   "send" vs "campaign" vs "sequence", since that wording moved the result most.
4. **Make lead search succeed.** Add a mock leads provider so agents carry real-looking leads into
   the send step.
5. **Before merging anywhere**, run the full suite (`uv run --with pytest-xdist pytest -n auto -q`).
   Keep velumail off any real deployment: its base URL is localhost and it exists only for this
   eval.
