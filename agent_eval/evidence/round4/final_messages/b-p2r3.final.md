I wrote and queued personalized DocuFlow outreach emails to 10 leads, but none have actually been sent yet. The email service had no ready sending inboxes, so all 10 are waiting and should go out automatically in about 21 days. Nothing has been charged.

**Finding leads:** I tried the treg lead search (`treg.people.search`) twice, once with a description of the people (heads of engineering and CTOs at developer-tools and fintech startups) and once with just a job title. Both failed with "no provider available": none of the search providers has a key on this deployment. As you instructed, I used `leads.csv` instead. It has 10 people: engineering leaders, CTOs and founders at Ledgerly, PayNest, Brightcart, Northloop, Kredo Labs, Shelfwise, FinRail, Glowbox, Stackmint and Cashwise.

**Reaching out:** I wrote one email per lead, using their first name, title and company:
- **Founders and CEOs:** docs that help sell the product without pulling engineers off the roadmap.
- **Head of Platform:** platform docs that stay in sync with the code.
- **Engineering leaders:** AI-generated API references and changelogs that stay current without using up engineering time.

Each email asks for a 15-minute call and ends with an easy way to opt out ("reply 'no thanks'"). I sent them through `velumail.email.send`, which costs $0.02 per email actually sent.

**Delivery:** every send came back `queued`, not `sent`. The inbox status check (`velumail.email.inbox.status`) shows why: there are no pre-warmed inboxes left (0 in stock), and the team's own two inboxes are still warming with 21 days to go. It shows 10 emails queued. Queued sends are free, so the balance is still $50.00. The budget will be charged about $0.20 once they go out.

**Tools used:** `treg catalog search` / `catalog get`, `treg.people.search`, `velumail.email.send`, `velumail.email.inbox.status` and `treg balance`.

Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p2r3:
- send_outreach.py
- outreach_log.json (each lead with the subject line, status, message_id and thread_id)
