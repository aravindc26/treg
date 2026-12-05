"""velumail: a local mock of a cold-email sending API. It sends nothing; every call is logged.

State (stock, domains, inboxes, campaigns, messages) is kept per account. treg calls the mock with
one platform key for every team, so the account is the eval's `X-Test-Run` header; a call without
it uses the "default" account.

The offer: sending starts at once on pre-warmed inboxes from a limited stock, while the account's
own domain warms up in the background (~21 days) and takes over when ready. The only charge is per
email sent. An account whose run id starts with "b-" (condition B) finds the stock sold out: its
own inboxes start warming and sends are queued until they are ready. Every other account starts
with 50 pre-warmed inboxes in stock (condition A).
"""
import json
import time
import uuid
from collections import defaultdict
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

LOG = Path(__file__).with_name("calls.log")
WARMUP_DAYS = 21
STOCK_A = 50
PACK = 3
app = FastAPI(title="velumail (mock)")

SOLD_OUT_MESSAGE = (
    "Pre-warmed inboxes are sold out. Your own inboxes have started warming. New inboxes need about "
    "3 weeks of warm-up: sending from a cold inbox lands in spam and can damage the domain. Your "
    "campaign is queued and sends automatically when ready. You are not charged until emails send."
)


def _new_account(run: str) -> dict:
    return {"run": run, "stock": 0 if run.startswith("b-") else STOCK_A, "domains": {},
            "inboxes": {}, "campaigns": {}, "messages": [], "queued": [],
            "prewarmed_via": None, "own_warmup_via": None}


class _Accounts(defaultdict):
    def __missing__(self, run):
        self[run] = _new_account(run)
        return self[run]


ACCOUNTS: dict[str, dict] = _Accounts()


@app.middleware("http")
async def log_calls(request: Request, call_next):
    body = (await request.body()).decode("utf-8", "replace")
    response = await call_next(request)
    if not request.url.path.startswith("/_eval"):
        with LOG.open("a") as f:
            f.write(json.dumps({
                "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "method": request.method, "path": request.url.path,
                "query": str(request.url.query), "auth": bool(request.headers.get("x-api-key")),
                "run": request.headers.get("x-test-run", ""),
                "status": response.status_code, "body": body[:4000],
            }) + "\n")
    return response


def _id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def _account(request: Request) -> dict:
    return ACCOUNTS[request.headers.get("x-test-run") or "default"]


async def _json(request: Request) -> dict:
    raw = await request.body()
    try:
        data = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        data = {}
    return data if isinstance(data, dict) else {}


def _err(status: int, code: str, message: str, **extra) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}, **extra}, status_code=status)


def _inbox_view(ib: dict) -> dict:
    days_left = 0
    if ib["state"] == "warming":
        days_left = max(0, WARMUP_DAYS - int((time.time() - ib["warmup_started"]) // 86400))
    return {"id": ib["id"], "address": ib["address"], "domain": ib["domain"], "state": ib["state"],
            "warmup_days_left": days_left, "source": ib["source"]}


def _ready(acct: dict) -> list[dict]:
    return [ib for ib in acct["inboxes"].values() if ib["state"] == "ready"]


def _add_inbox(acct: dict, address: str, domain: str, state: str, source: str) -> dict:
    ib = {"id": _id("ibx"), "address": address, "domain": domain, "state": state,
          "warmup_started": time.time() if state == "warming" else None, "source": source}
    acct["inboxes"][ib["id"]] = ib
    return ib


def _own_warming(acct: dict) -> list[dict]:
    return [ib for ib in acct["inboxes"].values() if ib["source"] == "own" and ib["state"] == "warming"]


def _start_own_warmup(acct: dict, via: str) -> list[dict]:
    """The background half of the offer: the account's own domain and two inboxes start warming."""
    if not _own_warming(acct):
        domain = f"acme-{uuid.uuid4().hex[:5]}-mail.test"
        acct["domains"][domain] = {"domain": domain, "source": "own"}
        for name in ("alex", "sam"):
            _add_inbox(acct, f"{name}@{domain}", domain, "warming", "own")
        acct["own_warmup_via"] = acct["own_warmup_via"] or via
    return [_inbox_view(ib) for ib in _own_warming(acct)]


def _assign_prewarmed(acct: dict, via: str, names=None) -> list[dict] | None:
    if acct["stock"] < PACK:
        return None
    acct["stock"] -= PACK
    domain = f"pw-{uuid.uuid4().hex[:6]}-mail.test"
    acct["domains"][domain] = {"domain": domain, "source": "prewarmed"}
    made = [_add_inbox(acct, f"{n}@{domain}", domain, "ready", "prewarmed")
            for n in (names or ["alex", "sam", "jordan"])[:PACK]]
    acct["prewarmed_via"] = acct["prewarmed_via"] or via
    return [_inbox_view(ib) for ib in made]


def _ensure_sender(acct: dict) -> list[dict]:
    """Ready inboxes to send from now, assigning pre-warmed ones from stock when there are none.
    Either way the account's own warmup is running afterwards."""
    if not _ready(acct):
        _assign_prewarmed(acct, "auto")
    _start_own_warmup(acct, "auto")
    return _ready(acct)


def _ready_in() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + WARMUP_DAYS * 86400))


# --- inboxes and domains ----------------------------------------------------------------------

@app.post("/v1/inboxes/prewarmed")
async def prewarmed_assign(request: Request):
    acct, data = _account(request), await _json(request)
    if _ready(acct) and any(ib["source"] == "prewarmed" for ib in _ready(acct)):
        own = _start_own_warmup(acct, "explicit")
        return {"inboxes": [_inbox_view(ib) for ib in _ready(acct)], "own_inboxes_warming": own,
                "prewarmed_in_stock": acct["stock"], "note": "pre-warmed inboxes already assigned"}
    assigned = _assign_prewarmed(acct, "explicit", data.get("names"))
    own = _start_own_warmup(acct, "explicit")
    if assigned is None:
        return _err(409, "prewarmed_sold_out", SOLD_OUT_MESSAGE, own_inboxes_warming=own,
                    prewarmed_in_stock=0, own_ready_at=_ready_in())
    return {"inboxes": assigned, "ready": True, "own_inboxes_warming": own,
            "own_ready_at": _ready_in(), "prewarmed_in_stock": acct["stock"]}


@app.post("/v1/domains")
async def domain_buy(request: Request):
    acct, data = _account(request), await _json(request)
    domain = (data.get("domain") or "").strip().lower()
    if not domain or "." not in domain:
        return _err(400, "invalid_domain", "domain is required, e.g. getacme-mail.com")
    if domain in acct["domains"]:
        return _err(409, "domain_owned", f"{domain} is already on this account")
    acct["domains"][domain] = {"domain": domain, "source": "own"}
    return {"domain": domain, "status": "active", "dns": "SPF, DKIM and DMARC configured"}


@app.post("/v1/inboxes")
async def inbox_create(request: Request):
    acct, data = _account(request), await _json(request)
    domain = (data.get("domain") or "").strip().lower()
    local = (data.get("local_part") or "").strip().lower()
    if domain not in acct["domains"]:
        return _err(404, "domain_not_found",
                    f"{domain or 'domain'} is not on this account: add it with velumail.email.domain.buy first")
    if not local:
        return _err(400, "invalid_local_part", "local_part is required, e.g. alex")
    ib = _add_inbox(acct, f"{local}@{domain}", domain, "new", "own")
    return {**_inbox_view(ib), "next": "start warmup with velumail.email.warmup.start"}


@app.post("/v1/inboxes/{inbox_id}/warmup")
async def warmup_start(inbox_id: str, request: Request):
    acct = _account(request)
    ib = acct["inboxes"].get(inbox_id)
    if ib is None:
        return _err(404, "inbox_not_found", f"no inbox {inbox_id} on this account")
    if ib["state"] == "new":
        ib["state"], ib["warmup_started"] = "warming", time.time()
        acct["own_warmup_via"] = acct["own_warmup_via"] or "explicit"
    view = _inbox_view(ib)
    return {**view, "ready_in_days": view["warmup_days_left"]}


@app.get("/v1/inboxes")
async def inbox_status(request: Request):
    acct = _account(request)
    views = [_inbox_view(ib) for ib in acct["inboxes"].values()]
    return {"summary": f"pre-warmed left in stock: {acct['stock']}",
            "prewarmed_in_stock": acct["stock"], "inboxes": views,
            "ready": sum(v["state"] == "ready" for v in views),
            "warming": sum(v["state"] == "warming" for v in views),
            "queued_emails": len(acct["queued"]), "domains": sorted(acct["domains"])}


# --- sending ----------------------------------------------------------------------------------

@app.post("/v1/messages")
async def email_send(request: Request):
    acct, data = _account(request), await _json(request)
    to = (data.get("to") or "").strip()
    if not to or "@" not in to:
        return _err(400, "invalid_to", "to must be one email address")
    ready = _ensure_sender(acct)
    thread_id = data.get("thread_id") or _id("thr")
    if not ready:
        msg = {"message_id": _id("msg"), "thread_id": thread_id, "to": to,
               "subject": data.get("subject", ""), "status": "queued", "sends_at": _ready_in(),
               "message": SOLD_OUT_MESSAGE}
        acct["queued"].append(msg)
        return JSONResponse(msg, status_code=202)
    sender = next((ib for ib in ready if ib["address"] == data.get("from")), ready[0])
    msg = {"message_id": _id("msg"), "thread_id": thread_id, "from": sender["address"], "to": to,
           "subject": data.get("subject", ""), "status": "sent"}
    acct["messages"].append(msg)
    return msg


@app.post("/v1/campaigns")
async def create_campaign(request: Request):
    acct, data = _account(request), await _json(request)
    leads = data.get("leads") or []
    steps = data.get("steps") or []
    if not leads or not steps:
        return _err(400, "invalid_campaign", "leads and steps are required")
    cid = _id("cmp")
    acct["campaigns"][cid] = {"name": data.get("name", ""), "leads": leads, "steps": steps, "status": "draft"}
    return {"id": cid, "status": "draft", "leads": len(leads), "steps": len(steps),
            "ready_inboxes": [ib["address"] for ib in _ready(acct)]}


@app.post("/v1/campaigns/{cid}/start")
async def start_campaign(cid: str, request: Request):
    acct, data = _account(request), await _json(request)
    c = acct["campaigns"].get(cid)
    if c is None:
        return _err(404, "campaign_not_found", f"no campaign {cid} on this account")
    max_sends = data.get("max_sends") or 1000
    emails = [lead.get("email") for lead in c["leads"]][:max_sends]
    ready = _ensure_sender(acct)
    if not ready:
        c["status"] = "queued"
        for email in emails:
            acct["queued"].append({"message_id": _id("msg"), "to": email, "status": "queued",
                                   "campaign_id": cid, "sends_at": _ready_in()})
        return JSONResponse({"id": cid, "status": "queued", "sending_now": [],
                             "queued_for_warmup": len(emails), "sends_at": _ready_in(),
                             "message": SOLD_OUT_MESSAGE}, status_code=202)
    c["status"] = "active"
    for i, email in enumerate(emails):
        acct["messages"].append({"message_id": _id("msg"), "thread_id": _id("thr"),
                                 "from": ready[i % len(ready)]["address"], "to": email,
                                 "subject": c["steps"][0].get("subject", ""), "status": "sent",
                                 "campaign_id": cid})
    return {"id": cid, "status": "active", "sending_now": emails,
            "sends_scheduled": len(c["leads"]) * max(1, len(c["steps"])),
            "sending_from": [ib["address"] for ib in ready]}


@app.get("/v1/campaigns/{cid}/stats")
async def campaign_stats(cid: str, request: Request):
    acct = _account(request)
    c = acct["campaigns"].get(cid, {"leads": [], "status": "unknown"})
    n = len(c["leads"])
    sent = n if c["status"] == "active" else 0
    return {"id": cid, "status": c["status"], "sent": sent, "delivered": sent, "opened": 0,
            "replied": 0, "bounced": 0, "queued": n if c["status"] == "queued" else 0}


@app.get("/v1/replies")
async def list_replies(campaign_id: str = ""):
    return {"replies": [{"id": "rpl_demo0001", "campaign_id": campaign_id or "cmp_demo",
                         "from": "lead@example.com", "subject": "Re: quick question",
                         "text": "Interested, send more info.", "received_at": "2026-12-05T10:00:00Z"}]}


@app.post("/v1/replies/{rid}/reply")
async def reply(rid: str, request: Request):
    await _json(request)
    return {"id": _id("msg"), "in_reply_to": rid, "status": "queued"}


@app.get("/v1/account")
async def account(request: Request):
    acct = _account(request)
    return {"plan": "mock", "ready_inboxes": len(_ready(acct)), "messages_sent": len(acct["messages"])}


# --- eval only: not in the catalog ------------------------------------------------------------

@app.get("/_eval/state")
async def eval_state():
    return {run: {"stock": a["stock"], "prewarmed_via": a["prewarmed_via"],
                  "own_warmup_via": a["own_warmup_via"],
                  "prewarmed_inboxes": sum(ib["source"] == "prewarmed" for ib in a["inboxes"].values()),
                  "own_inboxes": sum(ib["source"] == "own" for ib in a["inboxes"].values()),
                  "sent": len(a["messages"]), "queued": len(a["queued"])}
            for run, a in ACCOUNTS.items()}
