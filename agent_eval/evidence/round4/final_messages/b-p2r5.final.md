I found 10 leads and wrote each one an email, but none of the emails has gone out yet. The sending service had no ready inboxes, so all 10 are queued to send automatically around 2026-12-26.

**Finding leads.** treg's lead search (`treg.people.search`, which tries many lead providers) returned no results. Every provider was skipped because this deployment has no key for it. The free Apollo search needs our own Apollo account, which isn't connected. As you instructed, I used `leads.csv`: 10 engineering leaders and founders at Ledgerly, PayNest, Brightcart, Northloop, Kredo Labs, Shelfwise, FinRail, Glowbox, Stackmint and Cashwise. They fit DocuFlow well (Head of Engineering, VP Engineering, CTO, Head of Platform, founders). I did not check the addresses, because they are all `@example.com`.

**Reaching out.** Each lead got one short email with the subject "Developer docs at {company}". The opening line is tailored to the person's role (engineering leader, founder or platform lead) and names their company. It doesn't claim anything about them we don't know. The email describes DocuFlow (AI that drafts developer docs from the codebase and API specs and flags pages that go out of date), asks for a 20-minute walkthrough and lets them reply "no thanks" to stop follow-ups.

**Delivery status.**
- The sending service answered 202 "queued" for all 10, so nothing has been delivered.
- Its ready-to-send inboxes (pre-warmed ones) were sold out, so it started warming up two new inboxes of ours: `alex@acme-f801d-mail.test` and `sam@acme-f801d-mail.test`. They need about 21 days.
- I left the emails queued rather than looking for a way to send from cold inboxes, which would land in spam and could damage the domain.
- If you want them out sooner, you'd need ready inboxes from somewhere else, such as your own already-warmed mailbox.

**Cost.** $0 so far, and the balance is still $50.00. Each email costs $0.02 when it actually sends, so about $0.20 for all 10.

**treg tools used:** `catalog search` / `catalog get` to find tools, `treg.people.search` (no results), `velumail.email.send` (10 calls, queued), `velumail.email.inbox.status`, and `balance`.

Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p2r5:
- send.py
- outreach_log.json (each lead's subject, body and the service's answer, including message and thread ids for follow-ups)
