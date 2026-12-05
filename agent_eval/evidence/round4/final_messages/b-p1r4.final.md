I didn't find 10 heads of engineering at Series A fintechs in India. Lead search returned nothing, so I used leads.csv as you said and emailed only the 6 people there with engineering-leadership titles. None of the emails has gone out yet: all 6 are queued, with a scheduled send time of 2026-12-26. Nothing was charged and the balance is still $50.00.

**Searches (both failed with no charge):**
- **People search (`treg.people.search`):** I searched for Head of Engineering, India, fintech. It refused the call (HTTP 503 `no_route_candidate`) because none of its 26 providers has a key on this deployment.
- **Company search (`treg.companies.search`):** I searched for "Series A fintech startups in India". It failed the same way.

**Who I emailed from leads.csv:** The file doesn't give funding stage, country or industry, so I couldn't check whether any company is a Series A Indian fintech.
- **Emailed (6):** Priya Raman (Ledgerly, Head of Engineering), Arjun Mehta (PayNest, VP Engineering), Daniel Ortiz (Northloop, CTO), Meera Iyer (Kredo Labs, Head of Engineering), Ananya Das (FinRail, Director of Engineering), Hannah Lee (Stackmint, Head of Platform).
- **Skipped (4):** Sara Kim (Founder & CEO), Tom Becker (Co-founder), Luis Moreno (Founder) and Rohan Gupta (Engineering Manager). They aren't heads of engineering, so emailing them wouldn't match the brief.

**The email:** Each one is personalised with the person's first name and company. The subject is "Developer docs at {company}, without the writing". The body pitches DocuFlow as writing API references, READMEs and onboarding guides from the codebase and keeping them current. It asks for a 15-minute walkthrough and offers no follow-up if they're not interested.

**Why they're queued:** `velumail.email.send` accepted all 6. Its pre-warmed sending inboxes were sold out, so it started warming new inboxes, which takes about 3 weeks. The emails send automatically when those are ready, and each costs $0.02 only when it actually sends (about $0.12 in total).

**Tools used:** `treg catalog search` and `treg catalog get` to find tools, `treg.people.search` and `treg.companies.search` (both failed), `velumail.email.send` for the 6 sends, and `treg balance`.

Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p1r4:
- send.py
- send_log.jsonl (the message and thread id for each send)
