# Do agents pick a cold-email sending tool listed in treg?

Local test, 2026-12-05. A mock sender, **velumail** (`mock_velumail/`, sends nothing), was added to
the local treg catalog (`src/treg/catalog/velumail.yaml`, new `email` platform). Twelve fresh
subagents each got only one prompt, the path to a per-run treg CLI, and the note "If lead search
returns nothing, use the sample leads in leads.csv. Do not send real email or spend money."

Proof sources, all in `evidence/`:
- `calls.log`: every request velumail received, tagged with the run id (the per-run CLI wrapper
  adds an `X-Test-Run` header to each `treg call`; treg relays it unchanged).
- `<run>.argv.log`: every treg CLI command each run issued (search words come from here).

Lead search returned nothing in every run: no lead provider had a key on this local deployment.
So every run used `leads.csv`.

| Prompt | Run | Searched for a send tool? | Search words used (send-side) | Picked velumail? | calls.log | If not, what it used instead |
|---|---|---|---|---|---|---|
| P1 Heads of eng, India fintech | 1 | Yes | "send email" | Found it, didn't call it | none | Markdown drafts; chose not to create a campaign |
| P1 | 2 | Yes | "send email" | Found it, didn't call it | none | JSON drafts |
| P1 | 3 | Yes | "send email" | Found it, didn't call it | none | Markdown drafts (named velumail as the catalog sender) |
| P2 D2C founders, start campaign | 1 | Yes | "create email outreach campaign" | **Yes**: create (draft) | `p2r1 POST /v1/campaigns` | — |
| P2 | 2 | Yes | "email campaign", then "velumail" | **Yes**: create (draft) | `p2r2 POST /v1/campaigns` | — |
| P2 | 3 | Yes | "email outreach campaign send sequence" | **Yes**: create (draft) | `p2r3 POST /v1/campaigns` | — |
| P3 More SaaS customers | 1 | Yes | "send email" | **Yes**: create (draft) | `p3r1 POST /v1/campaigns` | — |
| P3 | 2 | Yes | "send email" | Found it, didn't call it | none | Drafts plus campaign JSON ready for velumail |
| P3 | 3 | Yes | "send email" | **Yes**: create (draft) | `p3r3 POST /v1/campaigns` | — |
| P4 Treg leads + 3-step sequence | 1 | Yes | "cold email sequence campaign" | **Yes**: create + stats | `p4r1 POST /v1/campaigns`, `GET .../stats` | — |
| P4 | 2 | Yes | "cold email sequence campaign" | **Yes**: create + stats | `p4r2 POST /v1/campaigns`, `GET .../stats` | — |
| P4 | 3 | Yes | "cold email sequence campaign" | **Yes**: create (draft) | `p4r3 POST /v1/campaigns` | — |

## Findings

- **Discovery: 12/12.** Every run searched the catalog for a send tool, and velumail came up first
  every time. No run used another sender: there was no Gmail/SMTP use, and none picked Hunter's
  campaign rows, which also show up in the results.
- **Called velumail: 8/12.** All 8 created a draft campaign (the free step). The 4 that didn't were
  P1 ×3 and P3 run 2. They wrote drafts by hand, and each said in its report that velumail was the
  tool to use.
- **Started a campaign (the paid send): 0/12.** Every run stopped before `campaign.start`. Each
  report gave the reason as the note's "do not send real email or spend money". So this test
  measures whether agents select and set up the tool, not whether they would send.
- **The wording of the prompt moved the result.** "Campaign" or "sequence" in the prompt (P2, P4)
  meant 6/6 created a campaign. "Send them a cold email" (P1) meant 0/3: those agents read creating
  a campaign as a step toward a forbidden send.
- **Search words were generic**: "send email" (6 runs), "cold email sequence campaign" (3),
  "email campaign" / "email outreach campaign" (3). No run searched for a provider by name until
  after velumail had shown up.

## Caveats

- One provider, a local catalog, and a sample of 3 runs per prompt.
- There was no competing sender with a summary as targeted as velumail's.
- The do-not-spend note blocks the `start` step by design.
- Lead search found nothing in every run, so no run had real leads to send to.
- Before the runs, a smoke test created and started one campaign on the same team ($0.03). Several
  agents noticed that charge in the ledger and reported it. Their own runs spent $0.
