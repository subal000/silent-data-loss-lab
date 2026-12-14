"""Source C has no Kafka producer: we pull its REST API and publish to Kafka.

This is our extractor. It walks every page the API reports and checks HTTP
status on each one. Looks solid, doesn't it?
"""
from __future__ import annotations

import json
import urllib.request
from urllib.parse import urlencode

from confluent_kafka import Producer

from lab.config import KAFKA_BOOTSTRAP, RAW_TOPICS, RUN_ID, SOURCE_C_URL

PAGE_SIZE = 100


def fetch_page(page: int) -> dict:
    params = {"page": page, "page_size": PAGE_SIZE}
    with urllib.request.urlopen(f"{SOURCE_C_URL}/v1/events?{urlencode(params)}", timeout=10) as r:
        if r.status != 200:
            raise RuntimeError(f"page {page}: HTTP {r.status}")
        return json.load(r)


def main() -> None:
    p = Producer({"bootstrap.servers": KAFKA_BOOTSTRAP, "enable.idempotence": True})
    first = fetch_page(1)
    total_pages = first["total_pages"]
    sent = 0
    for page in range(1, total_pages + 1):
        body = first if page == 1 else fetch_page(page)
        for item in body["items"]:
            p.produce(
                RAW_TOPICS["c"],
                key=item["ref"],
                value=json.dumps({"batch_id": RUN_ID, "payload": item}),
            )
            sent += 1
        p.poll(0)
    p.flush()
    print(f"source c: fetched {total_pages}/{total_pages} pages, sent {sent} events, 0 HTTP errors ({RUN_ID})")


if __name__ == "__main__":
    main()
