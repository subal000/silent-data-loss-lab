"""Solution to step 3: reconcile loaded counts against what each source says.

Key idea for source C: we have no manifest, and our own extractor's count is
not evidence (it can only count what it was given). Ask the source itself,
via its /v1/stats endpoint.
"""
from __future__ import annotations

import json
import sys
import urllib.request

import psycopg

from lab.config import PG_DSN, RUN_ID, SOURCE_C_URL
from lab.reconcile import loaded_counts, manifest_counts


def expected_counts(conn, batch_id: str) -> dict[str, int]:
    expected = manifest_counts(conn, batch_id)
    with urllib.request.urlopen(f"{SOURCE_C_URL}/v1/stats", timeout=10) as r:
        expected["c"] = json.load(r)["total"]
    return expected


def main() -> int:
    with psycopg.connect(PG_DSN) as conn:
        loaded = loaded_counts(conn, RUN_ID)
        expected = expected_counts(conn, RUN_ID)

    print(f"reconciliation, batch {RUN_ID}")
    print(f"  {'source':<8}{'expected':>10}{'loaded':>10}{'missing':>10}{'coverage':>11}")
    ok = True
    for s in ("a", "b", "c"):
        exp, got = expected.get(s), loaded.get(s, 0)
        if exp is None:
            print(f"  {s:<8}{'?':>10}{got:>10}{'?':>10}{'NO EXPECTED COUNT':>19}")
            ok = False
            continue
        cov = 100.0 * got / exp if exp else 100.0
        flag = "" if got == exp else "   <-- FAIL"
        print(f"  {s:<8}{exp:>10}{got:>10}{exp - got:>10}{cov:>10.2f}%{flag}")
        ok &= got == exp
    tot_e, tot_l = sum(expected.values()), sum(loaded.values())
    print(f"  {'total':<8}{tot_e:>10}{tot_l:>10}{tot_e - tot_l:>10}{100.0 * tot_l / tot_e:>10.2f}%")
    print("RESULT:", "complete" if ok else "INCOMPLETE: do not publish this batch")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
