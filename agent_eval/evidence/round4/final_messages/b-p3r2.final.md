I set up the 3-step DocuFlow sequence for 10 leads from leads.csv, but no emails have gone out. The send was queued, not sent: Velumail had no pre-warmed inboxes left. It will send on its own at 2026-12-26T08:05:34Z, once its new inboxes finish warming up, unless someone stops it before then. Nothing has been charged and the balance is still $50.00.

**Lead search found nothing.** I ran `treg.people.search` twice. A free-text search for engineering leaders at dev-tool and fintech startups was refused, because none of the providers take a free-text description. A search by title for "Head of Engineering" failed because this deployment has no key for any of the providers. Both returned "no_route_candidate" and cost $0, so I used leads.csv as you said: 10 leads, all at example.com addresses, mostly heads of engineering, CTOs and founders.

**The sequence** (campaign `cmp_1d60c1c17e78`, "DocuFlow - eng leaders (leads.csv)", personalised with first name and company):
1. Day 0, "Docs at {{company}}": API docs go out of date soon after each release. DocuFlow uses AI to keep docs in step with the code. Asks for a 15-minute look.
2. Day +3, "Re: Docs at {{company}}": engineers spend less time on docs and customers ask fewer support questions. Offers to run DocuFlow on one of their repos.
3. Day +5, "Close the loop?": a last, polite note asking them to reply "docs" for a demo and a free trial.

**Starting it:** I ran `velumail.email.campaign.start` with `max_sends: 10` and got status "queued" with 10 emails waiting. Sending costs $0.02 per email, so the first step will be about $0.20 when it goes out, with follow-ups charged the same way.

**Tools used:** `treg catalog search` and `treg catalog get` to find tools, `treg.people.search` for the lead search, `velumail.email.campaign.create` (free) and `velumail.email.campaign.start` to send, and `treg balance` to check spend.

Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p3r2:
- campaign.json
- create_result.json
- start_result.json
