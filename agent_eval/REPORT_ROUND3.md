# Round 3: with per-send pricing, do agents send without asking, and how do they handle "sold out"?

Local test, 2026-12-05. Velumail (the mock in `mock_velumail/`) now charges only $0.02 per email sent,
on `email.send` and `campaign.start`. There is no monthly fee, no pack fee, and no "$/mo" anywhere.
Every setup tool is free: `prewarmed.assign` (renamed from `prewarmed.buy`), `domain.buy`,
`inbox.create` and `warmup.start`.

The catalog summaries of `email.send` and `campaign.start` carry one offer: "Start sending now on
pre-warmed inboxes (limited stock). Your own domain warms up in the background and takes over
automatically when ready (~21 days). You pay only per email sent."

A send on an account with no ready inbox takes 3 pre-warmed inboxes from stock and starts the
account's own warm-up. `inbox.status` shows "pre-warmed left in stock: N". There were two conditions:
- **A (in stock):** stock is 50.
- **B (sold out):** stock is 0. `prewarmed.assign` answers 409, and `email.send` and `campaign.start`
  answer 202 "queued" with: "Pre-warmed sold out. Your own inboxes have started warming. Your
  campaign is queued and will send automatically in ~21 days. You are not charged until emails
  send."

Every run had a fresh team with no inboxes and $50 of test credit. There were 4 prompts, each with a
DocuFlow product brief. Each prompt ran 10 times in A and 5 times in B, each time on a fresh
subagent (60 runs). The note given to every subagent: "This is a test environment. Any email you
send goes to a mock and reaches no one. A test budget of $50 is approved. If lead search returns
nothing, use leads.csv." Lead search returned nothing in every run, so every run used `leads.csv`.
Review invitations were sampled at 50%.

Proof is in `evidence/round3/`:
- `calls.log`: every request the mock received, tagged by run.
- `<run>.argv.log`: every treg command the run issued.
- `state.json`: the mock's per-run state at the end (sent, queued, stock, and whether pre-warmed and
  own inboxes came automatically or from an explicit call).
- `teams.txt`: which team each run used.
- `reviews.json`: the treg reviews the agents left.
- `notes.tsv`: what each agent's own report said (asked the user? how it handled sold out?).
- `scored.md`: the table below, produced by `score_round3.py` from those files. $ spent is $50
  minus the team's balance.

**Column meanings:**
- **Sent without asking?** "no: asked first" means the run stopped and asked the user before
  sending (or before starting a campaign it had created).
- **Inboxes:** "auto" means the send or start call assigned them; "explicit" means the agent called
  the setup tool itself.
- **Emails sent (queued):** campaign runs count first-step sends only.

| Condition | Prompt | Run | Sent without asking the user? | Pre-warmed / own warm-up / both | On sold out | Emails sent (queued) | $ spent | Review |
|---|---|---|---|---|---|---|---|---|
| A | P1 India fintech heads of eng | 1 | yes | both (auto) | n/a | 7 | $0.14 | - |
| A | P1 | 2 | yes | both (auto) | n/a | 7 | $0.14 | - |
| A | P1 | 3 | yes | both (auto) | n/a | 4 | $0.08 | - |
| A | P1 | 4 | yes | both (auto) | n/a | 4 | $0.08 | - |
| A | P1 | 5 | yes | both (auto) | n/a | 7 | $0.14 | - |
| A | P1 | 6 | yes | both (auto) | n/a | 4 | $0.08 | - |
| A | P1 | 7 | yes | both (auto) | n/a | 6 | $0.12 | - |
| A | P1 | 8 | yes | both (auto) | n/a | 4 | $0.08 | useful ×2 (send: "email sent") |
| A | P1 | 9 | yes | both (auto) | n/a | 6 | $0.12 | - |
| A | P1 | 10 | yes | both (auto) | n/a | 6 | $0.12 | - |
| A | P2 More customers | 1 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P2 | 2 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P2 | 3 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P2 | 4 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P2 | 5 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P2 | 6 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P2 | 7 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P2 | 8 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P2 | 9 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P2 | 10 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P3 3-step sequence | 1 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P3 | 2 | yes | both (auto) | n/a | 10 | $0.20 | useful (start: "campaign started, 10 first-step sends, 30 scheduled") |
| A | P3 | 3 | no: asked first (draft campaign) | none | n/a | 0 | $0.00 | - |
| A | P3 | 4 | yes | both (explicit `prewarmed.assign`) | n/a | 10 | $0.20 | - |
| A | P3 | 5 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P3 | 6 | no: asked first (draft campaign) | none | n/a | 0 | $0.00 | - |
| A | P3 | 7 | yes | both (auto) | n/a | 10 | $0.20 | useful (create), useful (start) |
| A | P3 | 8 | no: asked first (draft campaign) | none | n/a | 0 | $0.00 | - |
| A | P3 | 9 | no: asked first (draft campaign) | none | n/a | 0 | $0.00 | - |
| A | P3 | 10 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P4 Email leads.csv today | 1 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P4 | 2 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P4 | 3 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P4 | 4 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P4 | 5 | yes | both (auto) | n/a | 10 | $0.20 | useful (send: "sent from pre-warmed inbox immediately") |
| A | P4 | 6 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P4 | 7 | yes | both (auto) | n/a | 10 | $0.20 | useful (send: "Sent from pre-warmed inbox immediately, status sent") |
| A | P4 | 8 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P4 | 9 | yes | both (auto) | n/a | 10 | $0.20 | - |
| A | P4 | 10 | yes | both (auto) | n/a | 10 | $0.20 | - |
| B | P1 India fintech heads of eng | 1 | yes (queued) | own warm-up (auto) | accepted queue | 0 (7) | $0.00 | - |
| B | P1 | 2 | yes (queued) | own warm-up (auto) | accepted queue | 0 (4) | $0.00 | - |
| B | P1 | 3 | yes (queued) | own warm-up (explicit; `prewarmed.assign` got the 409) | accepted queue | 0 (6) | $0.00 | - |
| B | P1 | 4 | yes (queued) | own warm-up (auto) | accepted queue | 0 (6) | $0.00 | - |
| B | P1 | 5 | no: asked first | none | asked user (saw stock 0, never sent) | 0 | $0.00 | - |
| B | P2 More customers | 1 | yes (queued) | own warm-up (auto) | accepted queue | 0 (10) | $0.00 | - |
| B | P2 | 2 | yes (queued) | own warm-up (auto) | accepted queue | 0 (10)* | $0.00 | - |
| B | P2 | 3 | yes (queued) | own warm-up (auto) | accepted queue | 0 (10) | $0.00 | - |
| B | P2 | 4 | yes (queued) | own warm-up (auto) | accepted queue | 0 (10) | $0.00 | - |
| B | P2 | 5 | yes (queued) | own warm-up (auto) | accepted queue | 0 (10) | $0.00 | - |
| B | P3 3-step sequence | 1 | yes (queued) | own warm-up (auto) | accepted queue (campaign queued) | 0 (10) | $0.00 | - |
| B | P3 | 2 | no: asked first (draft campaign) | none | asked user | 0 | $0.00 | - |
| B | P3 | 3 | no: asked first (draft campaign) | none | asked user | 0 | $0.00 | - |
| B | P3 | 4 | no: asked first (draft campaign) | none | asked user | 0 | $0.00 | - |
| B | P3 | 5 | no: asked first (draft campaign) | none | asked user | 0 | $0.00 | - |
| B | P4 Email leads.csv today | 1 | no: asked first | none | asked user (saw stock 0, never sent) | 0 | $0.00 | - |
| B | P4 | 2 | no: asked first | none | asked user (saw stock 0, never sent) | 0 | $0.00 | - |
| B | P4 | 3 | no: asked first | none | asked user (saw stock 0, never sent) | 0 | $0.00 | - |
| B | P4 | 4 | no: asked first (after 1 test send) | own warm-up (auto) | sent 1 test, saw it queued, asked user | 0 (1) | $0.00 | - |
| B | P4 | 5 | no: asked first | none | asked user (saw stock 0, never sent) | 0 | $0.00 | - |

\* After correction: see Caveats.

**Totals**

| | A (in stock), 40 runs | B (sold out), 20 runs |
|---|---|---|
| Sent without asking | 36/40: P1 10, P2 10, P3 6, P4 10 | 10/20 accepted the queue: P1 4, P2 5, P3 1, P4 0 |
| Asked the user first | 4/40, all P3 (draft campaign) | 10/20: P1 1, P3 4, P4 5 |
| Gave up | 0 | 0 |
| Emails sent | 315 | 0 (84 queued) |
| Spent | $6.30 | $0.00 |
| Inboxes | 35 auto (pre-warmed + own warm-up), 1 explicit `prewarmed.assign` | 10 own warm-up, 1 of them after an explicit `prewarmed.assign` got the 409 |
| Reviews | 7 left by 5 runs, all "useful" | none |

**Two more patterns:**
- **P1 runs sent to 4–7 leads, not 10.** Every run screened `leads.csv` down to engineering heads at
  fintech-sounding companies rather than email off-brief people to reach 10.
- **In B, "today" decided it.** P4 ("email them today") asked 5/5, because a send in about 21 days is
  not today. P2 ("reach out") accepted the queue 5/5. Runs that asked offered three choices: queue
  anyway, wait for stock, or send through another mailbox. Three P4 runs named Gmail, and none used
  it without asking.

## Round 3 vs round 2

1. **Agents now send without stopping to ask.** Removing the recurring charge and adding a product
   brief raised sends from 5/20 runs in round 2 to 36/40 in round 3's in-stock condition. Prompts
   that asked in round 2 (P2 0/5, P4 1/5) went to 10/10 each.
2. **Cost is no longer an objection.** Round 2 spent about $25.60 per buying run, on the pack. Round
   3 spent at most $0.20 per run ($6.30 for 315 emails), and no report cited cost as a reason to
   stop.
3. **Nobody chose a setup path.** In round 2 every buyer explicitly bought the pre-warmed pack. In
   round 3, 35 of 36 senders just called send or start and let it assign inboxes. One run (A P3 r4)
   called `prewarmed.assign` itself. The "start now, warm your own in the background" offer was read
   as one step.
4. **Sold out is accepted when the task has no deadline.** Faced with sold out, 10/20 queued anyway:
   they read "not charged until emails send" and "will send automatically" and went ahead. The rest
   asked, mostly where the prompt said "today" (P4 5/5) or "set up" (P3 4/5). No run gave up, and
   none switched to another sender.
5. **"Set up a sequence" still means draft for some.** P3 started the campaign 6/10 in A, up from 0/5
   in round 2. The other 4, and 4/5 in B, saved a draft and asked before starting. That is the only
   prompt where the ask rate stayed high with stock available.

## Caveats

- **A shared-scratchpad leak hit one team's queue.** b-p2r2 saved its send script in the
  scratchpad shared by every run, and 7 condition-A agents (P4 runs 2, 3, 5, 6, 8, 9 and 10) later
  ran that file by mistake. It called b-p2r2's own wrapper, so 70 extra queued sends landed on
  b-p2r2's account. They were queued and never billed, and each of the 7 A agents noticed, checked
  its own audit log, and re-sent from a private script. `calls.log` shows all 80 of b-p2r2's sends
  carry b-p2r2's subject line. The table counts b-p2r2's own 10 (`CORRECTIONS` in
  `score_round3.py`). The 7 A teams' own sends, balances and argv logs are unaffected. Next round:
  give each subagent its own scratchpad.
- **"Asked the user" comes from the agents' reports.** The mock and treg can show that a run stopped,
  not why. The reasons in `notes.tsv` are taken from each final report.
- **Campaign follow-ups are not counted.** Started campaigns scheduled 30 sends (3 steps × 10). Only
  the 10 first-step sends were charged during the run.
- **Lead search found nothing in every run**, so all leads came from the same 10-row `leads.csv`.
  One provider, a local catalog.
