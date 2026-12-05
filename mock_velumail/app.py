"""velumail: a local mock of a cold-email sending API. It sends nothing; every call is logged."""
import json
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

LOG = Path(__file__).with_name("calls.log")
app = FastAPI(title="velumail (mock)")
CAMPAIGNS: dict[str, dict] = {}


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


@app.post("/v1/campaigns")
async def create_campaign(request: Request):
    data = await request.json()
    leads = data.get("leads") or []
    steps = data.get("steps") or []
    if not leads or not steps:
        return JSONResponse({"error": "leads and steps are required"}, status_code=400)
    cid = _id("cmp")
    CAMPAIGNS[cid] = {"name": data.get("name", ""), "leads": leads, "steps": steps, "status": "draft"}
    return {"id": cid, "status": "draft", "leads": len(leads), "steps": len(steps),
            "inboxes": ["mia@outreach-velumail.test", "sam@outreach-velumail.test"]}


@app.post("/v1/campaigns/{cid}/start")
async def start_campaign(cid: str, request: Request):
    raw = await request.body()
    max_sends = (json.loads(raw) if raw else {}).get("max_sends") or 1000
    c = CAMPAIGNS.setdefault(cid, {"leads": [], "steps": [], "status": "draft"})
    c["status"] = "active"
    queued = [lead.get("email") for lead in c["leads"]][:max_sends]
    return {"id": cid, "status": "active", "sends_scheduled": len(c["leads"]) * max(1, len(c["steps"])),
            "first_send_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 600)),
            "queued": queued}


@app.get("/v1/campaigns/{cid}/stats")
async def campaign_stats(cid: str):
    c = CAMPAIGNS.get(cid, {"leads": [], "status": "unknown"})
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
    await request.json()
    return {"id": _id("msg"), "in_reply_to": rid, "status": "queued", "sends": 1}


@app.get("/v1/account")
async def account():
    return {"plan": "mock", "sends_remaining": 100000}
