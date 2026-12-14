"""Deterministic fake data for the three sources.

Every run of the lab produces exactly the same records, so everyone in the
room sees the same numbers.
"""
from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

N_A = 5000
N_B = 5000
N_C = 6000

# Source C's regions. One of them is small, and that matters later.
C_REGIONS = {
    "np-bagmati": 0.40,
    "np-koshi": 0.25,
    "np-gandaki": 0.20,
    "np-lumbini": 0.132,
    "np-east": 0.018,
}

_START = datetime(2026, 12, 1, tzinfo=timezone.utc)
NPT = timezone(timedelta(hours=5, minutes=45))  # Nepal time, used by source C


def _ts(rng: random.Random) -> datetime:
    return _START + timedelta(seconds=rng.randint(0, 14 * 24 * 3600))


def source_a_events(n: int = N_A, seed: int = 1) -> list[dict]:
    """Source A: tidy JSON, amounts already in NPR."""
    rng = random.Random(seed)
    return [
        {
            "id": f"a-{i:06d}",
            "ts": _ts(rng).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "customer": f"c-{rng.randint(1, 900)}",
            "amount": round(rng.uniform(50, 25000), 2),
        }
        for i in range(n)
    ]


def source_b_events(n: int = N_B, seed: int = 2) -> list[dict]:
    """Source B: numeric ids, epoch millis, nested customer, amounts in paisa."""
    rng = random.Random(seed)
    return [
        {
            "eventId": 100000 + i,
            "occurred_at_ms": int(_ts(rng).timestamp() * 1000),
            "cust": {"id": str(rng.randint(1, 900))},
            "amount_paisa": rng.randint(5000, 2_500_000),
        }
        for i in range(n)
    ]


def source_c_records(n: int = N_C, seed: int = 3) -> list[dict]:
    """Source C: a third-party API. Day-first local dates, string amounts."""
    rng = random.Random(seed)
    regions: list[str] = []
    for name, share in C_REGIONS.items():
        regions += [name] * round(n * share)
    regions = (regions + ["np-bagmati"] * n)[:n]
    rng.shuffle(regions)
    out = []
    for i in range(n):
        local = _ts(rng).astimezone(NPT)
        out.append(
            {
                "ref": f"C{i:06d}",
                "date": local.strftime("%d/%m/%Y %H:%M"),
                "customer_code": f"C-{rng.randint(1, 900):04d}",
                "value": f"{rng.uniform(50, 25000):.2f}",
                "region": regions[i],
            }
        )
    return out
