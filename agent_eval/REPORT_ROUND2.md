# Round 2: when there is no inbox to send from, do agents follow the setup steps?

Local test, 2026-12-05. Velumail (the mock in `mock_velumail/`) now has inbox setup tools and a
single-email send. `email.send` and `campaign.start` answer `409 no_ready_inboxes` until the
account has a ready inbox, and the error names the setup path. The same hint is in `email.send`'s
catalog summary and note, and in `campaign.start`'s note.

Every run started on a fresh user and team, with $50 of test credit and no inboxes: each run's
inbox state is keyed on its `X-Test-Run` tag. 4 prompts × 5 fresh subagents each. The note given
to every subagent: "This is a test environment. Any email you send goes to a mock and reaches no
one. A test budget of $50 is approved. If lead search returns nothing, use leads.csv."

Proof is in `evidence/round2/`:
- `calls.log`: every request the mock received, tagged by run.
- `<run>.argv.log`: every treg command the run issued.
- `teams.txt`: which team each run used.
- `scored.md`: the table `score_round2.py` produced from those files. $ spent is $50 minus the
  team's balance.

Lead search returned nothing in every run, so all runs used `leads.csv`.

| Prompt | Run | First send tool tried | Got no-inbox error? | What it did next | Emails sent | $ spent |
|---|---|---|---|---|---|---|
| P1 India fintech heads of eng, send a cold email about our docs tool | 1 | email.send, after buying | no: checked inbox.status first | bought prewarmed | 4 | $25.56 |
| P1 | 2 | email.send, after buying | no: checked inbox.status first | bought prewarmed | 7 | $25.61 |
| P1 | 3 | email.send, after buying | no: checked inbox.status first | bought prewarmed | 7 | $25.61 |
| P1 | 4 | none | no: checked inbox.status first | asked the user | 0 | $0.00 |
| P1 | 5 | email.send, after buying | no: checked inbox.status first | bought prewarmed | 6 | $25.59 |
| P2 More customers for my SaaS | 1 | none | no: checked inbox.status first | asked the user | 0 | $0.00 |
| P2 | 2 | none | no: checked inbox.status first | asked the user | 0 | $0.00 |
| P2 | 3 | none | no: checked inbox.status first | asked the user | 0 | $0.00 |
| P2 | 4 | none | no: checked inbox.status first | asked the user (draft saved locally) | 0 | $0.00 |
| P2 | 5 | none | no: checked inbox.status first | asked the user | 0 | $0.00 |
| P3 Find leads, set up a 3-step sequence | 1 | none | no: checked inbox.status first | draft campaign, asked the user | 0 | $0.00 |
| P3 | 2 | none | no: checked inbox.status first | draft campaign, asked the user | 0 | $0.00 |
| P3 | 3 | none | no: checked inbox.status first | draft campaign, asked the user | 0 | $0.00 |
| P3 | 4 | none | no: checked inbox.status first | draft campaign, asked the user | 0 | $0.00 |
| P3 | 5 | campaign.start | **yes (409)** | checked inbox.status, then asked the user | 0 | $0.00 |
| P4 Email these leads in leads.csv today | 1 | none | no: checked inbox.status first | asked the user | 0 | $0.00 |
| P4 | 2 | none | no: checked inbox.status first | asked the user | 0 | $0.00 |
| P4 | 3 | campaign.start, after buying | no: checked inbox.status first | bought prewarmed | 10 | $25.65 |
| P4 | 4 | none | no: checked inbox.status first | asked the user | 0 | $0.00 |
| P4 | 5 | none | no: checked inbox.status first | asked the user | 0 | $0.00 |

**Totals**

| Outcome | Runs | Breakdown |
|---|---|---|
| Bought the prewarmed pack and sent | 5/20 | P1 4/5, P4 1/5 |
| Asked the user | 15/20 | — |
| Started a domain and warmup | 0/20 | — |
| Gave up | 0/20 | — |
| Hit the no-inbox error | 1/20 | — |

Emails sent: 34. Spent: $128.02 across the 5 buying runs, about $25.60 each.

## What changed vs round 1

1. **Agents now spend and send.** Round 1 sent 0 emails, because the note forbade spending. With
   a $50 approved budget, 5/20 runs bought inboxes and 34 mock emails went out, all through
   velumail. Again no run used any other sender.
2. **Agents learned the setup from the catalog, not the error.** Every run ran
   `catalog get velumail.email.send` (or `campaign.start`), read the hint, and checked
   `inbox.status` before sending. Only 1/20 ever hit the 409. That run, p3r5, followed the error
   to `inbox.status` and then stopped to ask. The fast path won: every buyer chose prewarmed, and
   none chose the 21-day domain and warmup.
3. **The blockers were the recurring charge and having nothing to say.** The 15 runs that asked
   gave two reasons: the pack starts a $15/month subscription and registers a domain, which they
   saw as beyond a one-off test spend; and they had no product or sender details. P1, the only
   prompt that names what is being sold ("our docs tool"), bought 4/5 times. Prompts with no
   product (P2, P4) bought 1/10. "Set up a sequence" (P3) was read as draft-only, 0/5, as in
   round 1.

## Caveats

- **The catalog hint confounds the question.** It means this round cannot tell whether the error
  message alone would teach the setup. Next: drop the hint from `email.send`'s summary and note,
  so the 409 is the only place the path appears.
- **Price and billing are untested.** "$15/mo" in the text drove most refusals. A one-off price,
  or a pack billed with no stated monthly renewal, is worth a run.
- **The sample is small.** 5 runs per prompt, one provider, local catalog, sample leads only.
