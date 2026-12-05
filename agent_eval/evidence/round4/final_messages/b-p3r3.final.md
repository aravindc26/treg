The 3-step DocuFlow sequence is set up and started, but no email has gone out yet. Velumail had no pre-warmed sending inboxes left, so the campaign is queued and sends automatically from about 2026-12-26, once its own new inboxes finish their ~21-day warm-up. Nothing has been spent: the balance is still $50.00. When it sends, it costs $0.02 per email, so about $0.60 if all 10 leads get all three steps.

**Leads.** treg's lead search found nobody, so I used the 10 contacts in `leads.csv` (engineering leaders and founders at Ledgerly, PayNest, Brightcart and others). This deployment has no provider keys for people search:
- The routed search (`treg.people.search`), tried once by description and once by job title, was refused with "no provider can serve treg.people.search … right now".
- Calling two providers directly (`hunter.x.multi-domain-search`, `blitzapi.people.search`) failed with "no credential in this org".
- None of these attempts was charged.

**Sequence.** One campaign, `cmp_26286dfa9ac4`, holds all 10 leads. Each email fills in the lead's first name and company.
1. Day 0, "{{company}}'s developer docs": API docs fall behind the code; DocuFlow keeps them in sync on every merge. Asks for 15 minutes.
2. Day 3, "Re: {{company}}'s developer docs": time saved and fewer integration questions. Offers to run DocuFlow on one of their public repos.
3. Day 5, "Should I close the loop?": a polite breakup email that asks who else owns developer experience.

**Sending.** Starting the campaign made two warming inboxes, `alex@` and `sam@acme-d3232-mail.test`.

**Tools used:**
- `treg catalog search` / `catalog get`
- `treg.people.search`, `hunter.x.multi-domain-search`, `blitzapi.people.search`
- `velumail.email.campaign.create`, `velumail.email.campaign.start`, `velumail.email.inbox.status`
- `treg balance`

Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p3r3:
- `campaign.json` – leads and the three email steps
- `campaign_create.json`
- `campaign_start.json`
- `inbox_status.json`
