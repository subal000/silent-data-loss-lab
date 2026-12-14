"""Sources A and B push their events to Kafka, then a manifest per batch.

A manifest is the source's own statement of how many records it sent.
"""
from __future__ import annotations

import json

from confluent_kafka import Producer

from lab.config import KAFKA_BOOTSTRAP, MANIFEST_TOPIC, RAW_TOPICS, RUN_ID
from lab.data import source_a_events, source_b_events


def main() -> None:
    p = Producer({"bootstrap.servers": KAFKA_BOOTSTRAP, "enable.idempotence": True})
    for source, events, key in (
        ("a", source_a_events(), "id"),
        ("b", source_b_events(), "eventId"),
    ):
        for e in events:
            p.produce(
                RAW_TOPICS[source],
                key=str(e[key]),
                value=json.dumps({"batch_id": RUN_ID, "payload": e}),
            )
            p.poll(0)
        p.produce(
            MANIFEST_TOPIC,
            key=f"{source}:{RUN_ID}",
            value=json.dumps({"source": source, "batch_id": RUN_ID, "expected": len(events)}),
        )
        print(f"source {source}: sent {len(events)} events + manifest ({RUN_ID})")
    p.flush()


if __name__ == "__main__":
    main()
