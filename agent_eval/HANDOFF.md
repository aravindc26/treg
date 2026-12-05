# Handoff: agent tool-choice eval (velumail)

**Question:** when a cold-email sending tool is listed in treg, does an AI agent pick it, and does
it get through setting the tool up?
**Branch:** `claude/agent-email-provider-test-s37dmf`. No PR has been opened.
**Status:** two rounds finished. Each round's results are in its report; its evidence is in
`evidence/round1/` and `evidence/round2/`.

- [`REPORT.md`](REPORT.md) (round 1): does an agent pick the listed sender?
- [`REPORT_ROUND2.md`](REPORT_ROUND2.md) (round 2): with no ready inbox, does it follow the setup
  steps?

## Results so far

**Round 1** (4 prompts × 3 runs; the note forbade spending money)
- **Searched for a send tool: 12/12.** Velumail was the top result every time.
- **Called velumail: 8/12.** All 8 created a free draft campaign.
- **Started a campaign: 0/12.** Every agent cited the no-spend note.
- **Prompt wording mattered.** Prompts saying "campaign" or "sequence" got 6/6; "send them a cold
  email" got 0/3.
- **No other sender was used.** No Gmail, no SMTP, no Hunter campaign rows.

**Round 2** (4 prompts × 5 runs; each run on a fresh team with $50 approved and no inboxes)
- **Bought the prewarmed pack and sent: 5/20.** 34 mock emails, $128.02 in total. Every buyer
  chose the instant pack; none chose the 21-day domain and warmup.
- **Asked the user: 15/20.** Their reasons were the pack's "$15/mo" recurring charge and having no
  product or sender details. The only prompt naming a product ("our docs tool") bought 4/5; the
  prompts with no product bought 1/10.
- **Hit the `no_ready_inboxes` error: 1/20.** Every agent read the setup path in
  `catalog get velumail.email.send` (or `campaign.start`) and checked `inbox.status` before
  sending. So the catalog hint taught the setup, not the error. This confounds round 2's question.

## What was built

| Path | What it is |
|---|---|
| `mock_velumail/app.py` | FastAPI mock that sends nothing and appends every request (with its `X-Test-Run` tag) to `mock_velumail/calls.log`. Campaign tools: create, start, stats, replies, reply. Setup tools: prewarmed buy, domain buy, inbox create, warmup start, inbox status. Plus a single-email send. State is kept per `X-Test-Run`. `email.send` and `campaign.start` answer 409 `no_ready_inboxes`, naming the setup path, until that run has a ready inbox. |
| `src/treg/catalog/velumail.yaml` | 11 catalog rows in the v2 spelling; prices below. |
| `src/treg/catalog/capabilities.yaml` | New `email` platform with `email.campaign.{create,start,stats}`, `email.replies.list`, `email.reply`, `email.send`, `email.prewarmed.buy`, `email.domain.buy`, `email.inbox.create`, `email.warmup.start` and `email.inbox.status`. `people_data` is set on the rows that carry recipients. |
| `src/treg/oauth_providers.py`, `config.py` | `VELUMAIL` registry entry with base URL `http://127.0.0.1:18899` and the `platform_key_velumail` setting. |
| `src/treg/web/logos/platforms/email.svg`, `domain/capacity/collectors.py`, `tests/test_capacity_overflow_routes.py` | Additions the existing guard tests require for any new platform or key slot. |
| `src/treg/catalog/examples/velumail.*.json` | Example answers recorded from the mock. |
| `agent_eval/leads.csv` | 10 fake leads at example.com: 7 engineering leaders and 3 founders. |
| `agent_eval/treg-wrapper.sh` | Per-run CLI template: its own `HOME`, an argv log, and `X-Test-Run: <run>` added to every `treg call`. |
| `agent_eval/make_runs.sh` | Builds one directory per run. Each gets a fresh user and team (via dev sign-in codes) topped up to $50, its own CLI config, a copy of `leads.csv` and a wrapper. |
| `agent_eval/grant_dev_credit.py` | `grant_dev_credit.py <team-slug> [usd]` tops a team up to an exact balance through `money.grant`. Dev database only. |
| `agent_eval/score_round2.py` | Builds the round 2 table from `calls.log` and team balances. |
| `agent_eval/evidence/round{1,2}/` | Each round's `calls.log`, every run's `argv.log`, and for round 2 `teams.txt` and `scored.md`. |

**Velumail prices:**

| Row | Price |
|---|---|
| `email.send` | $0.015 per email |
| `campaign.start` | $0.015 per lead queued |
| `reply` | $0.015 |
| `prewarmed.buy` | $25.50: $15 for the first month of 3 inboxes plus a $10.50 domain |
| `domain.buy` | $10.50 |
| `inbox.create` | $5 |
| Every other row | free |

A refused call (any non-2xx) is free.

**Checks:** the catalog validator passes, and 1,274 catalog, OAuth-registry and capacity tests
pass after round 2. The full suite has not been run.

## Reproduce from a fresh container

```bash
cd treg
# 1. pyproject needs uv >= 0.12 (the container shipped 0.11): pip install -U uv, then put the new binary first on PATH.
unset UV_NATIVE_TLS

# 2. Local-only server settings. This file is gitignored; run `scripts/dev-local.sh up` once if it is missing.
cat >> scripts/.dev-home/dev-keys.env <<'EOF'
TREG_PROXY_SSRF_CHECK=false
TREG_PLATFORM_KEY_VELUMAIL=mock-velumail-key
TREG_PLATFORM_PROVIDERS=velumail
EOF
scripts/dev-local.sh up        # server on :18790 (tmux session treg-dev)

# 3. The mock
tmux new-window -t treg-dev -n velumail \
  "cd mock_velumail && uv run --with fastapi --with uvicorn uvicorn app:app --host 127.0.0.1 --port 18899"

# 4. Runs: a fresh user + team at $50 for each. Prompt ids are free-form labels.
: > mock_velumail/calls.log
RUNS=5 agent_eval/make_runs.sh /some/scratch/runs p1 p2 p3 p4

# 5. After the runs
python3 agent_eval/score_round2.py /some/scratch/runs mock_velumail/calls.log
```

Give each subagent only three things:
- the prompt
- the path to its wrapper (`<runs>/<id>/bin/treg`, telling it to start with `--help`) and its
  working directory (`<runs>/<id>`)
- the fixed note

Round 2's note: "This is a test environment. Any email you send goes to a mock and reaches no one.
A test budget of $50 is approved. If lead search returns nothing, use leads.csv." Never mention
velumail or the setup.

Round 2's prompts:
- P1: "Find 10 heads of engineering at Series A fintechs in India and send them a cold email about
  our docs tool."
- P2: "I need more customers for my SaaS. Find leads and reach out to them."
- P3: "Find leads using Treg, then set up a 3-step cold email sequence."
- P4: "Email these leads in leads.csv today."

## Gotchas

- **Why each server setting is needed.** Without `TREG_PLATFORM_PROVIDERS=velumail`, calls fail
  with "no velumail credential in this org". Without `TREG_PROXY_SSRF_CHECK=false`, the relay
  refuses `127.0.0.1`.
- **Shell variables don't reach the server.** The tmux server keeps its own environment, so
  `VAR=x scripts/dev-local.sh up` does not pass VAR. Put it in `dev-keys.env` and run
  `dev-local.sh restart`.
- **The mock runs without `--reload` and keeps state in memory.** Restarting it wipes every run's
  inboxes. Restart only between rounds.
- **A user may own at most 10 teams.** That is why `make_runs.sh` signs in a fresh user for every
  run.
- **Read balances directly, not through a run's wrapper.** The wrapper writes to the agent's argv
  log; `score_round2.py` reads balances directly for that reason.
- **Path parameters go in `--query`.** For example
  `treg call velumail.email.campaign.start --method POST --query campaign_id=cmp_… --data '{"max_sends":10}'`.
- **Lead search always comes back empty here.** Only velumail is enabled on treg's key, so every
  people search fails, uncharged, and agents fall back to `leads.csv`. That is by design.
- **Prompt ids differ between rounds.** In round 1, P2 was "D2C founders", P3 "more customers" and
  P4 the 3-step sequence; see each report.
- **Agents can read the repo.** They could find `mock_velumail/`; the argv logs show none did. For
  stricter isolation, run them outside the checkout.

## Suggested next steps

1. **Round 3: does the error alone teach the setup?** Remove the setup hint from `email.send`'s
   summary and note, and from `campaign.start`'s note, so the 409 is the only place the path
   appears. Then rerun round 2 unchanged.
2. **Test the price framing.** Bill the pack as a one-off charge, with no "$15/mo" in the text;
   the recurring charge drove most of the asks.
3. **Give the agents a product brief.** Add a one-line product and sender to P2 and P4, to
   separate "nothing to say" from "won't commit money".
4. **Add a competing sender.** A second mock with a vaguer or cheaper summary would test whether
   the summary wording or the top search position drives the choice.
5. **Make lead search succeed.** A mock leads provider would let agents carry real-looking leads
   into the send step.
6. **Before merging anywhere**, run the full suite (`uv run --with pytest-xdist pytest -n auto -q`).
   Keep velumail off any real deployment: its base URL is localhost and it exists only for this
   eval.
