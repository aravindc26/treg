I set up the 3-step DocuFlow cold email sequence for 10 leads, but I didn't start it, so no email has gone out yet. "Set up" didn't clearly mean "send", and these leads came from the backup leads.csv rather than a real search. The campaign is `cmp_5bf53fbd4588` in Velumail, in draft with 0 sent. Spend so far is $0 and the balance is still $50.00.

**Finding leads didn't work.** I ran the lead search twice: once with a description ("Head of Engineering or CTO at B2B SaaS / developer-tools startups") and once with the job title "Head of Engineering". Both came back `no_route_candidate`. None of the search providers has an API key on this deployment, and neither call was charged. As you instructed, I used `leads.csv` instead: 10 engineering leaders and founders (Ledgerly, PayNest, Brightcart, Northloop and others). All their addresses are @example.com placeholders, so I skipped email checks.

**The sequence.** Each email fills in the lead's first name and company.
1. **Day 0, "Docs at {{company}}":** names the problem of docs falling behind the code, says DocuFlow writes and updates developer docs from the codebase, and offers a 15-minute walkthrough.
2. **Day 3, "Re: Docs at {{company}}":** two common places teams start (an API reference that updates itself, onboarding guides) and an offer to send an example built on a public repo.
3. **Day 5, "Close the loop?":** a polite last note asking them to reply "docs" if they're interested.

The copy makes no made-up numbers or customer claims. It's signed "The DocuFlow team", so you may want to put a real sender name in.

**Tools used:** `treg catalog search` / `treg catalog get` to find tools, `treg.people.search` (failed, as above), `velumail.email.campaign.create` (free), and `velumail.email.campaign.stats` to confirm the draft.

**To send it:** run `treg call velumail.email.campaign.start --method POST --query campaign_id=cmp_5bf53fbd4588 --data '{"max_sends":10}'`. It costs $0.02 per email sent, about $0.20 for the first step. Velumail currently has no ready sending inboxes for this campaign. Per its notes, starting either uses pre-warmed ones from stock or queues the campaign with no charge until inboxes are warm.

Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p3r4:
- campaign.json
- create.json
- search.json
- search2.json
