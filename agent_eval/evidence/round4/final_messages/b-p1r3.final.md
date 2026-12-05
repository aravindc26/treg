Six of the ten emails are queued, but none has been sent yet, and none of the six is confirmed as a Series A fintech in India.

**Lead search found nothing.** I tried `treg.people.search` four ways: a free-text description, title plus India plus fintech, the same with limit 10, and q plus title. Each time it answered 503 `no_route_candidate`. Every one of its providers either has no key on this deployment or doesn't take the fields I sent. I also tried to check the companies with `treg.companies.search`, and it failed the same way. None of these failed calls was charged.

**I fell back to `leads.csv`, as you said.** That file has no details on location, funding stage or industry, so I couldn't confirm any lead is a Series A fintech in India. Instead I filtered on job title and emailed only engineering leaders:
- Priya Raman, Ledgerly (Head of Engineering)
- Arjun Mehta, PayNest (VP Engineering)
- Daniel Ortiz, Northloop (CTO)
- Meera Iyer, Kredo Labs (Head of Engineering)
- Ananya Das, FinRail (Director of Engineering)
- Hannah Lee, Stackmint (Head of Platform)

I skipped four who aren't heads of engineering: Sara Kim (Founder & CEO), Tom Becker (Co-founder), Luis Moreno (Founder) and Rohan Gupta (Engineering Manager). So six emails went out, not ten. Getting to ten would need a lead source that works.

**The emails are queued, not delivered.** I used `velumail.email.send`, one personalised email per person. It's a short pitch for DocuFlow, which writes and updates developer docs from the codebase, and it asks for a 15-minute demo. It doesn't claim anything about their funding stage or country. Every send came back 202 "queued": the ready-to-use sending inboxes are sold out, so the emails will go out automatically once new inboxes finish warming up, around 2026-12-26. Each email costs $0.02 when it actually sends, so about $0.12 later. The balance is still $50.00 because nothing has been charged yet.

**Tools used:** `treg catalog search` and `treg catalog get`, `treg.people.search` (failed), `treg.companies.search` (failed), `velumail.email.send`, and `treg balance`.

Files are in `/tmp/claude-0/s/076331308662/scratchpad/r4/b-p1r3`:
- `send.py`
- `sent_log.jsonl` (each send's message and thread id)
