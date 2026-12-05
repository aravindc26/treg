"""Top a local dev team up to an exact test balance through money.grant. Dev database only.

    uv run python agent_eval/grant_dev_credit.py <team-slug> [target_usd=50]
"""
import asyncio
import os
import sys

os.environ["TREG_DATABASE_URL"] = "sqlite+aiosqlite:////home/user/treg/treg-dev.db"
for line in open("/home/user/treg/scripts/.dev-home/dev-keys.env"):
    k, _, v = line.strip().partition("=")
    if k:
        os.environ.setdefault(k, v)

from sqlmodel import select  # noqa: E402

from treg.domain import money  # noqa: E402
from treg.infra.db import session_maker  # noqa: E402
from treg.models import Org  # noqa: E402


async def main(slug: str, target_usd: float) -> None:
    async with session_maker() as db:
        org = (await db.execute(select(Org).where(Org.slug == slug))).scalar_one()
        need = int(target_usd * 1_000_000) - int(org.balance_micro or 0)
        if need > 0:
            await money.grant(db, org.id, amount_micro=need, kind="ops",
                              meta={"note": "local eval test credit"}, once=False)
            await db.commit()
        print(f"{slug}: org {org.id}, topped up by ${max(need, 0) / 1e6:.2f}")


asyncio.run(main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 50.0))
