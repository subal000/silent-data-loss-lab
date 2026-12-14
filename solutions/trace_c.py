"""Solution to step 4: profile source C to find WHICH records are missing.

Compare the source's own breakdown (/v1/stats by_region) with what we loaded.
A gap concentrated in one slice points at a filter, not at random loss.
"""
from __future__ import annotations

import json
import urllib.request

import psycopg

from lab.config import PG_DSN, RUN_ID, SOURCE_C_URL


def main() -> None:
    with urllib.request.urlopen(f"{SOURCE_C_URL}/v1/stats", timeout=10) as r:
        expected = json.load(r)["by_region"]
    with psycopg.connect(PG_DSN) as conn:
        loaded = dict(
            conn.execute(
                "SELECT region, count(*) FROM events WHERE source = 'c' AND batch_id = %s GROUP BY region",
                (RUN_ID,),
            ).fetchall()
        )
    print(f"source c by region, batch {RUN_ID}")
    print(f"  {'region':<12}{'expected':>10}{'loaded':>10}")
    for region in sorted(expected, key=expected.get, reverse=True):
        got = loaded.get(region, 0)
        flag = "   <-- missing entirely" if got == 0 else ("   <-- short" if got < expected[region] else "")
        print(f"  {region:<12}{expected[region]:>10}{got:>10}{flag}")
    print("\nNext: what decides which regions the API returns? Re-read GET /docs, then test it:")
    print("  curl 'localhost:8080/v1/events?page=1&page_size=1'            # note total_pages")
    print("  curl 'localhost:8080/v1/events?page=1&page_size=1&scope=all'  # compare")


if __name__ == "__main__":
    main()
