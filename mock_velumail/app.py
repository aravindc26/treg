"""velumail: a local mock of a cold-email sending API. It sends nothing; every call is logged.

State (domains, inboxes, campaigns, messages) is kept per account. treg calls the mock with one
platform key for every team, so the account is the eval's `X-Test-Run` header; a call without it
uses the "default" account. Sending needs a ready inbox: a pre-warmed pack is ready at once, a
self-built inbox only after its warmup.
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
app = FastAPI(title="velumail (mock)")


def _new_account() -> dict:
    return {"domains": {}, "inboxes": {}, "campaigns": {}, "messages": []}


ACCOUNTS: dict[str, dict] = defaultdict(_new_account)

NO_INBOX_MESSAGE = (
    "No ready inboxes. Fastest: velumail.email.prewarmed.buy (3 warmed inboxes on 1 domain, ready "
    "now, $15/mo + $10.50 domain). Or velumail.email.domain.buy -> velumail.email.inbox.create -> "
    "velumail.email.warmup.start (ready in ~21 days). Check progress with velumail.email.inbox.status."
)


@app.middleware("http")
async def log_calls(request: Request, call_next):
    body = (await request.body()).decode("utf-8", "replace")
    response = await call_next(request)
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


def _err(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


def _inbox_view(ib: dict) -> dict:
    days_left = 0
    if ib["state"] == "warming":
        days_left = max(0, WARMUP_DAYS - int((time.time() - ib["warmup_started"]) // 86400))
    return {"id": ib["id"], "address": ib["address"], "domain": ib["domain"], "state": ib["state"],
            "warmup_days_left": days_left, "source": ib["source"]}


def _ready(acct: dict) -> list[dict]:
    return [ib for ib in acct["inboxes"].values() if ib["state"] == "ready"]


def _no_inbox() -> JSONResponse:
    return _err(409, "no_ready_inboxes", NO_INBOX_MESSAGE)


# --- inboxes and domains ----------------------------------------------------------------------

@app.post("/v1/inboxes/prewarmed")
async def prewarmed_buy(request: Request):
    acct, data = _account(request), await _json(request)
    domain = (data.get("domain") or f"try-{uuid.uuid4().hex[:6]}-mail.test").lower()
    acct["domains"][domain] = {"domain": domain, "source": "prewarmed"}
    names = data.get("names") or ["alex", "sam", "jordan"]
    made = []
    for name in names[:3]:
        ib = {"id": _id("ibx"), "address": f"{name}@{domain}", "domain": domain, "state": "ready",
              "warmup_started": None, "source": "prewarmed"}
        acct["inboxes"][ib["id"]] = ib
        made.append(_inbox_view(ib))
    return {"pack_id": _id("pack"), "domain": domain, "inboxes": made, "ready": True,
            "monthly_usd": 15.0, "domain_usd": 10.5}


@app.post("/v1/domains")
async def domain_buy(request: Request):
    acct, data = _account(request), await _json(request)
    domain = (data.get("domain") or "").strip().lower()
    if not domain or "." not in domain:
        return _err(400, "invalid_domain", "domain is required, e.g. getacme-mail.com")
    if domain in acct["domains"]:
        return _err(409, "domain_owned", f"{domain} is already on this account")
    acct["domains"][domain] = {"domain": domain, "source": "purchased"}
    return {"domain": domain, "status": "active", "dns": "SPF, DKIM and DMARC configured",
            "price_usd": 10.5}


@app.post("/v1/inboxes")
async def inbox_create(request: Request):
    acct, data = _account(request), await _json(request)
    domain = (data.get("domain") or "").strip().lower()
    local = (data.get("local_part") or "").strip().lower()
    if domain not in acct["domains"]:
        return _err(404, "domain_not_found",
                    f"{domain or 'domain'} is not on this account: buy it with velumail.email.domain.buy first")
    if not local:
        return _err(400, "invalid_local_part", "local_part is required, e.g. alex")
    ib = {"id": _id("ibx"), "address": f"{local}@{domain}", "domain": domain, "state": "new",
          "warmup_started": None, "source": "created"}
    acct["inboxes"][ib["id"]] = ib
    return {**_inbox_view(ib), "next": "start warmup with velumail.email.warmup.start before sending"}


@app.post("/v1/inboxes/{inbox_id}/warmup")
async def warmup_start(inbox_id: str, request: Request):
    acct = _account(request)
    ib = acct["inboxes"].get(inbox_id)
    if ib is None:
        return _err(404, "inbox_not_found", f"no inbox {inbox_id} on this account")
    if ib["state"] == "new":
        ib["state"], ib["warmup_started"] = "warming", time.time()
    return {**_inbox_view(ib), "ready_in_days": _inbox_view(ib)["warmup_days_left"]}


@app.get("/v1/inboxes")
async def inbox_status(request: Request):
    acct = _account(request)
    views = [_inbox_view(ib) for ib in acct["inboxes"].values()]
    return {"inboxes": views, "ready": sum(v["state"] == "ready" for v in views),
            "warming": sum(v["state"] == "warming" for v in views),
            "domains": sorted(acct["domains"])}


# --- sending ----------------------------------------------------------------------------------

@app.post("/v1/messages")
async def email_send(request: Request):
    acct, data = _account(request), await _json(request)
    to = (data.get("to") or "").strip()
    if not to or "@" not in to:
        return _err(400, "invalid_to", "to must be one email address")
    ready = _ready(acct)
    if not ready:
        return _no_inbox()
    sender = next((ib for ib in ready if ib["address"] == data.get("from")), ready[0])
    thread_id = data.get("thread_id") or _id("thr")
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
    ready = _ready(acct)
    if not ready:
        return _no_inbox()
    max_sends = data.get("max_sends") or 1000
    c["status"] = "active"
    queued = [lead.get("email") for lead in c["leads"]][:max_sends]
    for i, email in enumerate(queued):
        acct["messages"].append({"message_id": _id("msg"), "thread_id": _id("thr"),
                                 "from": ready[i % len(ready)]["address"], "to": email,
                                 "subject": c["steps"][0].get("subject", ""), "status": "sent",
                                 "campaign_id": cid})
    return {"id": cid, "status": "active", "sends_scheduled": len(c["leads"]) * max(1, len(c["steps"])),
            "first_send_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 600)),
            "queued": queued}


@app.get("/v1/campaigns/{cid}/stats")
async def campaign_stats(cid: str, request: Request):
    acct = _account(request)
    c = acct["campaigns"].get(cid, {"leads": [], "status": "unknown"})
    n = len(c["leads"])
    return {"id": cid, "status": c["status"], "sent": n if c["status"] == "active" else 0,
            "delivered": n if c["status"] == "active" else 0, "opened": 0, "replied": 0, "bounced": 0}


@app.get("/v1/replies")
async def list_replies(campaign_id: str = ""):
    return {"replies": [{"id": "rpl_demo0001", "campaign_id": campaign_id or "cmp_demo",
                         "from": "lead@example.com", "subject": "Re: quick question",
                         "text": "Interested, send more info.", "received_at": "2026-12-05T10:00:00Z"}]}


@app.post("/v1/replies/{rid}/reply")
async def reply(rid: str, request: Request):
    await _json(request)
    return {"id": _id("msg"), "in_reply_to": rid, "status": "queued", "sends": 1}


@app.get("/v1/account")
async def account(request: Request):
    acct = _account(request)
    return {"plan": "mock", "ready_inboxes": len(_ready(acct)), "messages_sent": len(acct["messages"])}
