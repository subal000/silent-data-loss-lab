from datetime import timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from lab.data import source_a_events, source_b_events, source_c_records
from lab.mapping import from_a, from_b, from_c


def test_every_source_maps_cleanly():
    # The normaliser has no bugs. That is the point of the lab.
    for fn, rows in ((from_a, source_a_events()), (from_b, source_b_events()), (from_c, source_c_records())):
        for r in rows:
            fn(r, "t")


def test_shapes_converge():
    a = from_a({"id": "a-1", "ts": "2026-12-01T00:00:00Z", "customer": "c-42", "amount": 12.5}, "t")
    b = from_b({"eventId": 1, "occurred_at_ms": 1796083200000, "cust": {"id": "42"}, "amount_paisa": 1250}, "t")
    c = from_c({"ref": "C1", "date": "01/12/2026 05:45", "customer_code": "C-0042", "value": "12.50", "region": "np-koshi"}, "t")
    assert a.customer_id == b.customer_id == c.customer_id == "cust-42"
    assert a.amount_npr == b.amount_npr == c.amount_npr == Decimal("12.50")
    assert a.occurred_at == b.occurred_at == c.occurred_at.astimezone(timezone.utc)


def test_contract_rejects_bad_customer():
    with pytest.raises((ValidationError, ValueError)):
        from_a({"id": "a-1", "ts": "2026-12-01T00:00:00Z", "customer": "c-x", "amount": 1}, "t")


def test_region_mix_has_a_small_slice():
    regions = [r["region"] for r in source_c_records()]
    assert len(regions) == 6000
    assert regions.count("np-east") == 108  # 1.8% of source C
