"""Step 3: reconciliation. Is what we loaded everything the sources sent?

Right now this only prints what we loaded. Your job (LAB.md, step 3):
  1. compare loaded counts with what each source says it sent;
  2. find an expected count for source C, which publishes no manifest;
  3. exit non-zero when any source is below 100%, so CI or a scheduler notices.
"""
from __future__ import annotations

import psycopg

from lab.config import PG_DSN, RUN_ID


def loaded_counts(conn, batch_id: str) -> dict[str, int]:
    rows = conn.execute(
        "SELECT source, count(*) FROM events WHERE batch_id = %s GROUP BY source", (batch_id,)
    ).fetchall()
    return dict(rows)


def manifest_counts(conn, batch_id: str) -> dict[str, int]:
    rows = conn.execute(
        "SELECT source, expected FROM manifests WHERE batch_id = %s", (batch_id,)
    ).fetchall()
    return dict(rows)


def main() -> None:
    with psycopg.connect(PG_DSN) as conn:
        loaded = loaded_counts(conn, RUN_ID)
        manifests = manifest_counts(conn, RUN_ID)
    print(f"batch {RUN_ID}")
    for s in ("a", "b", "c"):
        print(f"  source {s}: loaded {loaded.get(s, 0)}")
    print(f"  manifests received: {manifests}")
    # TODO(step 3): compare, report coverage %, and fail loudly.


if __name__ == "__main__":
    main()
