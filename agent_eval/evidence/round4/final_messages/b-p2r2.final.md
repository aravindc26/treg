I sent personalized emails to all 10 leads in leads.csv, but none of them have gone out yet. They're queued and will send on their own around 2026-12-26, once the sending inboxes finish warming up. Nothing has been charged: the balance is still $50.00, and the expected cost when they send is about $0.20 (2 cents per email).

**Finding leads.** treg's lead search returned nothing. I asked for engineering leaders at B2B, API and dev-tool companies, and separately for the title "Head of Developer Relations". Every provider was skipped because no key for it is set up on this deployment, so as you said, I used leads.csv. I didn't check the addresses with treg's email-verify tool: they're `@example.com` mock addresses and would just come back as undeliverable.

**The emails.** Each one has the subject "Docs at {company}" and is addressed to the person by name, role and company. It describes DocuFlow briefly, with one line fitted to their title (for example "keeping docs in step with releases" for a VP Engineering, "without a dedicated writer" for a founder). It asks for a 15-minute walkthrough and ends with a line saying they can reply "no thanks" to hear nothing more. I didn't claim any customer results we can't back up.

**Why they're queued.**
- There were no ready-to-send inboxes left, so the first send started warm-up on two new inboxes (alex@ and sam@ on acme-8bcef-mail.test). They need about 21 days.
- All 10 emails are now queued and the status check shows `queued_emails: 10`.
- If you'd rather send from a domain you choose, use `velumail.email.domain.buy` and `velumail.email.inbox.create`. I didn't pick a domain name for you.

**Lead fit.** About half the list (Engineering, Platform and CTO roles) are strong matches for a developer-docs product. The founders and co-founders at e-commerce companies (Brightcart, Shelfwise, Glowbox) are weaker matches.

**Tools I used** (all through the treg CLI):
- `treg balance` to check the budget
- `treg catalog search` and `treg catalog get` to find the right tools
- `treg.people.search` for leads (returned nothing)
- `velumail.email.inbox.status` to check the sending inboxes
- `velumail.email.send` 10 times
- a small Python script to write the emails

Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p2r2/out:
- outreach_log.csv
- emails.json
- make_emails.py
- first.json
