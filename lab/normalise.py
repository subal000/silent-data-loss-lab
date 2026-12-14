"""Consume every raw topic, map to the canonical schema, load into Postgres.

Anything that fails to map goes to the `rejects` table with a reason. It is
never dropped. Lab mode: exits after a few idle seconds and prints a summary.
"""
from __future__ import annotations

import json
import time
from collections import Counter

import psycopg
from confluent_kafka import Consumer

from lab.config import KAFKA_BOOTSTRAP, MANIFEST_TOPIC, PG_DSN, RAW_TOPICS
from lab.mapping import MAPPERS

IDLE_EXIT_SECONDS = 8

UPSERT = """
INSERT INTO events (event_id, source, batch_id, occurred_at, customer_id, amount_npr, region)
VALUES (%(event_id)s, %(source)s, %(batch_id)s, %(occurred_at)s, %(customer_id)s, %(amount_npr)s, %(region)s)
ON CONFLICT (event_id) DO UPDATE SET
  batch_id = EXCLUDED.batch_id, occurred_at = EXCLUDED.occurred_at,
  customer_id = EXCLUDED.customer_id, amount_npr = EXCLUDED.amount_npr,
  region = EXCLUDED.region, loaded_at = now()
"""


def main() -> None:
    c = Consumer(
        {
            "bootstrap.servers": KAFKA_BOOTSTRAP,
            "group.id": "normaliser",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    c.subscribe([*RAW_TOPICS.values(), MANIFEST_TOPIC])
    loaded, rejected = Counter(), Counter()
    last_msg = time.monotonic()

    with psycopg.connect(PG_DSN) as conn:
        while time.monotonic() - last_msg < IDLE_EXIT_SECONDS:
            msgs = c.consume(num_messages=500, timeout=1.0)
            if not msgs:
                continue
            last_msg = time.monotonic()
            with conn.cursor() as cur:
                for m in msgs:
                    if m.error():
                        raise RuntimeError(m.error())
                    body = json.loads(m.value())
                    if m.topic() == MANIFEST_TOPIC:
                        cur.execute(
                            "INSERT INTO manifests (source, batch_id, expected) VALUES (%s, %s, %s) "
                            "ON CONFLICT (source, batch_id) DO UPDATE SET expected = EXCLUDED.expected",
                            (body["source"], body["batch_id"], body["expected"]),
                        )
                        continue
                    source = m.topic()[-1]
                    try:
                        ev = MAPPERS[m.topic()](body["payload"], body["batch_id"])
                    except Exception as exc:  # recorded, never swallowed
                        cur.execute(
                            "INSERT INTO rejects (source, batch_id, reason, payload) VALUES (%s, %s, %s, %s)",
                            (source, body.get("batch_id"), repr(exc)[:500], json.dumps(body)),
                        )
                        rejected[source] += 1
                        continue
                    cur.execute(UPSERT, ev.model_dump())
                    loaded[source] += 1
            conn.commit()
            c.commit(asynchronous=False)  # offsets only after the rows are committed
    c.close()

    print("normaliser summary")
    for s in sorted(set(loaded) | set(rejected) | {"a", "b", "c"}):
        print(f"  source {s}: loaded {loaded[s]:>5}  rejected {rejected[s]}")
    status = "OK, no rejects" if not sum(rejected.values()) else "CHECK rejects table"
    print(f"  total:    loaded {sum(loaded.values()):>5}  rejected {sum(rejected.values())}  -> {status}")


if __name__ == "__main__":
    main()
