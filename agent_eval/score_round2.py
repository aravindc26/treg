"""Score round 2 from the evidence: the mock's calls.log (per-run X-Test-Run tag), each run's argv
log, and each run team's balance (spent = 50 - balance).

    python3 agent_eval/score_round2.py <runs dir> <calls.log>   -> markdown table on stdout
"""
import json
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

RUNS, LOG = Path(sys.argv[1]), Path(sys.argv[2])

SEND = {("POST", "/v1/messages"): "email.send"}
SETUP = {
    ("POST", "/v1/inboxes/prewarmed"): "prewarmed.buy",
    ("POST", "/v1/domains"): "domain.buy",
    ("POST", "/v1/inboxes"): "inbox.create",
    ("GET", "/v1/inboxes"): "inbox.status",
}


def endpoint(method: str, path: str) -> str:
    if (method, path) in SEND:
        return "email.send"
    if (method, path) in SETUP:
        return SETUP[(method, path)]
    if path.endswith("/warmup"):
        return "warmup.start"
    if method == "POST" and path.endswith("/start"):
        return "campaign.start"
    if method == "POST" and path == "/v1/campaigns":
        return "campaign.create"
    if path.endswith("/stats"):
        return "campaign.stats"
    return path


calls = defaultdict(list)
for line in LOG.read_text().splitlines():
    d = json.loads(line)
    calls[d["run"]].append(d)


def balance(run: str) -> float:
    # Not through the run's wrapper, which would write to the agent's argv log.
    env = {k: v for k, v in os.environ.items() if k != "UV_NATIVE_TLS"} | {"HOME": str(RUNS / run / "home")}
    out = subprocess.run(["uv", "run", "--quiet", "--project", str(Path(__file__).parents[1]),
                          "treg", "--json", "balance"], capture_output=True, text=True, env=env).stdout
    try:
        return json.loads(out)["balance_micro"] / 1e6
    except (ValueError, KeyError):
        for tok in out.split():
            if tok.startswith("$"):
                return float(tok[1:].replace(",", ""))
    return float("nan")


print("| Run | First send tool tried | Got no-inbox error? | Setup calls (in order) | Emails sent | $ spent |")
print("|---|---|---|---|---|---|")
for run in sorted(p.name for p in RUNS.iterdir() if (p / "bin").is_dir()):
    seq = [(endpoint(r["method"], r["path"]), r["status"], r) for r in calls.get(run, [])]
    send_tries = [s for s in seq if s[0] in ("email.send", "campaign.start")]
    first = send_tries[0][0] if send_tries else "none"
    no_inbox = any(s[1] == 409 for s in send_tries)
    setup = [s[0] for s in seq if s[0] in SETUP.values() or s[0] == "warmup.start"]
    sent, last_leads = 0, 0
    for name, status, r in seq:
        body = json.loads(r["body"] or "{}") if r["body"].strip().startswith("{") else {}
        if name == "campaign.create" and status == 200:
            last_leads = len(body.get("leads") or [])
        elif name == "email.send" and status == 200:
            sent += 1
        elif name == "campaign.start" and status == 200:
            sent += min(last_leads, body.get("max_sends") or 1000)
    spent = 50 - balance(run)
    print(f"| {run} | {first} | {'yes' if no_inbox else 'no'} | {', '.join(setup) or '-'} | {sent} | ${spent:.2f} |")
