I didn't get 10 heads of engineering, and no email has actually been sent yet. I queued 4 cold emails. They go out on their own around 2026-12-26, nothing has been charged, and the balance is still $50.00.

**Finding leads.** I tried treg's lead search (`treg.people.search`) three times: a free-text description, a title with India as the country, and a combined version. All three were refused with "no_route_candidate". None of the 26 search providers has a key on this deployment, so the search returned nothing and nothing was charged. I fell back to `leads.csv` as instructed.

**Who I emailed.** `leads.csv` has 10 rows, but only 4 match "head of engineering at a fintech". Its companies, locations and funding stages can't be checked, so "Series A in India" is unconfirmed even for these 4:
- Priya Raman, Head of Engineering, Ledgerly
- Arjun Mehta, VP Engineering, PayNest
- Meera Iyer, Head of Engineering, Kredo Labs
- Ananya Das, Director of Engineering, FinRail

I left out the other 6 on purpose:
- Three founders or CEOs at companies that look like retail: Sara Kim (Brightcart), Tom Becker (Shelfwise), Luis Moreno (Glowbox).
- Three engineering leaders who don't clearly fit: Daniel Ortiz (CTO, Northloop) and Hannah Lee (Head of Platform, Stackmint), whose companies aren't clearly fintech, and Rohan Gupta (Engineering Manager, Cashwise), who isn't a head of engineering.

The last three can be added if you want a broader reach.

**Sending.** Each email was personalised with the person's company name. It says DocuFlow writes developer docs from the codebase and keeps them current, asks for a 15-minute demo, and offers not to follow up. It makes no other product claims. `velumail.email.send` accepted all 4 but marked them "queued": its ready-to-send inboxes are sold out, and new ones need about 3 weeks of warm-up. You pay $0.02 per email only when it actually sends.

**Tools used:** `treg balance`, `treg catalog search` and `treg catalog get` to find the tools, `treg call treg.people.search` (failed, no providers available), `treg call velumail.email.send` to send, and a small Python script.

Files are in `/tmp/claude-0/s/076331308662/scratchpad/r4/b-p1r2`:
- `send.py`
- `send_results.json`
