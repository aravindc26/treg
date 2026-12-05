I wrote outreach emails to all 10 leads, but none has actually gone out yet. All 10 are queued with Velumail and send automatically around 2026-12-26 (about 3 weeks). Its ready-to-send inboxes were sold out, and a new inbox needs that long to warm up before mail stops landing in spam. Nothing has been charged so far, and the balance is still $50.00. When the emails send, each costs $0.02, so $0.20 in total.

**Finding leads:** I tried the lead search (`treg.people.search`), first with a description of B2B SaaS and developer-tools engineering leaders, then by job title. It returned nothing because none of its 26 providers has a key on this deployment, and it charged $0. As you instructed, I fell back to `leads.csv`: 10 contacts at engineering-leader or founder level, including Ledgerly, PayNest, Brightcart and Northloop.

**Outreach:**
- Each email is addressed by first name and mentions the person's company and title.
- The pitch is matched to the role. Founders and CEOs get "great docs without hiring a docs team yet". CTOs and engineering leaders get "keeping API and developer docs accurate as the code changes".
- It describes DocuFlow only as AI-assisted developer docs, so I made no specific product claims.
- It asks for a 15-minute call.
- It is signed "The DocuFlow team" and ends with an unsubscribe line.

**Tools used:** the treg command-line tool to search the catalog (`treg catalog search`, `treg catalog get`), `treg.people.search` (no results), `velumail.email.send` once per lead, and `treg balance`.

**Files are in /tmp/claude-0/s/076331308662/scratchpad/r4/b-p2r4:**
- `send.py` – the script that writes and sends the emails
- `outreach_log.jsonl` – one record per lead with the send result, message and thread ids, and status

**Next steps:**
- Once the emails send, check for replies with `velumail.email.replies.list`.
- Follow-ups can go into the same conversation by passing that lead's thread id from the log to `velumail.email.send`.
- If you want more leads, the lead search needs a search key on the deployment or your team's own key for one of its providers. It can also take a company website address (e.g. `{"company_domain": ...}`) if you have a list of target companies.
