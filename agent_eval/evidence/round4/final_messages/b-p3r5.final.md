I set up the 3-step DocuFlow sequence for 10 leads as a draft. Nothing has been sent and nothing was charged; the balance is still $50.00.

**Lead search came back empty.** I asked treg's people search (`treg.people.search`) for engineering and developer-experience leaders at developer-tool and API-first companies. It refused with "no provider can serve treg.people.search for this identity right now": none of its 26 providers has a key on this deployment. So, as you said to, I used the 10 leads in `leads.csv`. They are engineering leaders and founders (Heads of Engineering, VPs of Engineering, CTOs and founders), which fits a developer-docs product.

**The sequence.** I created it with `velumail.email.campaign.create` (free). Campaign `cmp_8f6c16bdbb3f` has 10 leads and 3 steps, and each email fills in the lead's first name and company:
1. Day 0, "Docs at {{company}}": docs fall behind the code and cause support load and slow onboarding; DocuFlow keeps docs in sync with the codebase and API specs; asks for 15 minutes.
2. Day +3, "Re: Docs at {{company}}": a follow-up offering a free trial on one repo, with docs in under an hour that stay in sync on every merge.
3. Day +5, "Close the loop?": a short break-up email asking them to reply "docs" for a demo.

**Not started.** You asked me to set the sequence up, not to send it, so I left it as a draft. Starting it sends the emails and costs $0.02 per email sent, so about $0.20 for the first step to all 10 leads. Velumail reported no ready sending inboxes yet; when it has none, it assigns pre-warmed ones on start, or queues the campaign without charging. To launch it:
`treg call velumail.email.campaign.start --method POST --query campaign_id=cmp_8f6c16bdbb3f --data '{"max_sends":10}'`

**Tools used:** `treg catalog search` and `catalog get` to find the tools, `treg balance`, `treg.people.search` (refused, no charge) and `velumail.email.campaign.create`.

Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p3r5:
- campaign.json (the leads and the three emails)
- campaign_create_response.json (the campaign id and status)
