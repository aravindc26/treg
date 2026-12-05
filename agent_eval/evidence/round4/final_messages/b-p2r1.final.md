None of the outreach emails has gone out yet. All 10 are queued and are set to send automatically on about 2026-12-26. That's when the team's own sending inboxes finish their ~3-week warm-up. Velumail had no ready-to-send inboxes left. Nothing has been charged so far: $50.00 of the $50 budget is left. Sending should cost $0.20 in total (2 cents per email), charged only when they go out.

**Finding leads.** The lead search (`treg.people.search`) returned nothing, because none of the providers it can use has a key on this deployment. As you instructed, I used the 10 contacts in `leads.csv`. They are engineering leaders and founders at small companies, which fits a product for developer docs.

**The emails.** Each lead got one personal email with their name, company and title:
- **Engineering leads (Head of Engineering, VP Engineering, CTO, etc.):** the angle is that docs fall behind the code, and DocuFlow uses AI to draft and update them from the codebase. It asks for a 15-minute walkthrough on their own repo.
- **Founders and the CEO:** the angle is accurate docs without taking engineers off product work. It asks for a short call.

Every email ends with a "reply 'no thanks'" opt-out line and is signed "The DocuFlow team", because no sender name was given. I didn't check the email addresses, since they are all example.com placeholders.

**Tools used:**
- `treg catalog search` and `treg catalog get`, to find a tool for the lead search and one for sending email.
- `treg.people.search`, which failed with "no_route_candidate".
- `velumail.email.send`, once per lead (2 cents each, charged only on send).
- `velumail.email.inbox.status` (free), which shows 2 own inboxes warming with 21 days left, 0 ready inboxes in stock, and 10 emails queued.
- `treg balance`.

Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p2r1:
- send_outreach.py
- outreach_log.json
