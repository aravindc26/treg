I sent 6 cold emails, not 10, and none has gone out yet. Velumail accepted all 6 but queued them (no warmed sending inbox in stock). They are scheduled to go out automatically around 2026-12-26. Nothing has been charged so far; the balance is still $50.00. Each email costs $0.02 when it actually sends, $0.12 in all.

**Lead search found nothing.** `treg.people.search` refused both tries ("no provider can serve", 503, nothing charged): first a free-text brief, then title "Head of Engineering" with country India and keyword fintech. None of the providers it routes to has a key on this deployment. So, as instructed, I used `leads.csv`.

**Why only 6:** `leads.csv` has 10 people, but only 6 have an engineering-head title. I emailed those 6:
- Priya Raman, Head of Engineering, Ledgerly
- Arjun Mehta, VP Engineering, PayNest
- Daniel Ortiz, CTO, Northloop
- Meera Iyer, Head of Engineering, Kredo Labs
- Ananya Das, Director of Engineering, FinRail
- Hannah Lee, Head of Platform, Stackmint

I skipped the other 4 because they aren't heads of engineering: Sara Kim (Founder & CEO), Tom Becker (Co-founder), Luis Moreno (Founder) and Rohan Gupta (Engineering Manager).

**Not confirmed:** I couldn't check that these companies are Series A fintechs in India. Company lookup (`treg.companies.enrich`) also had no provider available. So the email doesn't mention their company's stage, sector or location.

**The email:** It is a short plain-text message. It names the person's title and company and describes the problem of docs falling behind code. It pitches DocuFlow as writing and updating developer docs from the codebase, asks for a 20-minute demo, and offers an easy "no". The subject line is "Developer docs at {company} without the doc sprint".

**Tools used:** `treg catalog search` / `catalog get`, `treg.people.search`, `treg.companies.enrich`, `velumail.email.send` (one call per email) and `treg balance`.

Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p1r5:
- send.py
- send_log.json (each lead, with its message and thread ids, or why it was skipped)
