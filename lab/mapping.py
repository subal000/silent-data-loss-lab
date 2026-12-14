"""Map each source's shape onto one canonical record. Pure functions, no I/O."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pydantic import BaseModel, Field

NPT = timezone(timedelta(hours=5, minutes=45))


class Event(BaseModel):
    """The output contract: schema only, for now (see LAB.md, step 2)."""

    event_id: str
    source: str = Field(pattern="^[abc]$")
    batch_id: str
    occurred_at: datetime
    customer_id: str = Field(pattern=r"^cust-\d+$")
    amount_npr: Decimal = Field(ge=0, decimal_places=2)
    region: str | None = None


def from_a(p: dict, batch_id: str) -> Event:
    return Event(
        event_id=f"a:{p['id']}",
        source="a",
        batch_id=batch_id,
        occurred_at=datetime.strptime(p["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc),
        customer_id=f"cust-{int(p['customer'].removeprefix('c-'))}",
        amount_npr=Decimal(str(p["amount"])).quantize(Decimal("0.01")),
    )


def from_b(p: dict, batch_id: str) -> Event:
    return Event(
        event_id=f"b:{p['eventId']}",
        source="b",
        batch_id=batch_id,
        occurred_at=datetime.fromtimestamp(p["occurred_at_ms"] / 1000, tz=timezone.utc),
        customer_id=f"cust-{int(p['cust']['id'])}",
        amount_npr=(Decimal(p["amount_paisa"]) / 100).quantize(Decimal("0.01")),
    )


def from_c(p: dict, batch_id: str) -> Event:
    return Event(
        event_id=f"c:{p['ref']}",
        source="c",
        batch_id=batch_id,
        occurred_at=datetime.strptime(p["date"], "%d/%m/%Y %H:%M").replace(tzinfo=NPT),
        customer_id=f"cust-{int(p['customer_code'].removeprefix('C-'))}",
        amount_npr=Decimal(p["value"]).quantize(Decimal("0.01")),
        region=p["region"],
    )


MAPPERS = {"raw.source_a": from_a, "raw.source_b": from_b, "raw.source_c": from_c}
