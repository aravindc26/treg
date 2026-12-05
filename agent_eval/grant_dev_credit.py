"""Grant the local dev team (org id 1) $50 of test credit through money.grant. Dev database only."""
import asyncio, os
os.environ["TREG_DATABASE_URL"] = "sqlite+aiosqlite:////home/user/treg/treg-dev.db"
for line in open("/home/user/treg/scripts/.dev-home/dev-keys.env"):
    k, _, v = line.strip().partition("=")
    if k: os.environ.setdefault(k, v)
from treg.infra.db import session_maker
from treg.domain import money

async def main():
    async with session_maker() as db:
        await money.grant(db, 1, amount_micro=50_000_000, kind="ops", meta={"note": "local test credit"}, once=False)
        await db.commit()
asyncio.run(main())
