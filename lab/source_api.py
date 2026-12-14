"""Source C: a stand-in for a third-party REST API you don't control.

LAB RULE: treat this file as a vendor's closed system. During the lab, learn
about it only through its HTTP endpoints and its published docs at /docs,
the same way you would with a real vendor. No peeking.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from lab.data import source_c_records

RECORDS = sorted(source_c_records(), key=lambda r: r["ref"])
_SERVED_BY_DEFAULT = {"np-bagmati", "np-koshi", "np-gandaki", "np-lumbini"}

DOCS = """\
Source C Events API v1
======================

GET /v1/events
  Returns events, oldest reference first, paginated.

  Query parameters
    page        int, default 1
    page_size   int, default 100, max 500
    scope       optional. "all" returns every region. Defaults to "all".

  Response
    {"page": 1, "page_size": 100, "total_pages": 60, "items": [ ... ]}

  Item fields
    ref            string   unique event reference
    date           string   local time (NPT), DD/MM/YYYY HH:MM
    customer_code  string   e.g. "C-0042"
    value          string   amount in NPR, 2 decimals
    region         string   operating region

GET /v1/stats
  Totals for reconciliation: {"total": <int>, "by_region": {<region>: <int>}}
"""


def _select(scope: str | None) -> list[dict]:
    # The docs say scope defaults to "all". The implementation disagrees.
    if scope == "all":
        return RECORDS
    return [r for r in RECORDS if r["region"] in _SERVED_BY_DEFAULT]


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body, ctype: str = "application/json") -> None:
        raw = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == "/health":
            return self._send(200, {"ok": True})
        if url.path == "/docs":
            return self._send(200, DOCS, "text/plain; charset=utf-8")
        if url.path == "/v1/stats":
            return self._send(
                200,
                {"total": len(RECORDS), "by_region": dict(Counter(r["region"] for r in RECORDS))},
            )
        if url.path == "/v1/events":
            try:
                page = max(1, int(q.get("page", 1)))
                size = min(500, max(1, int(q.get("page_size", 100))))
            except ValueError:
                return self._send(400, {"error": "page and page_size must be integers"})
            rows = _select(q.get("scope"))
            start = (page - 1) * size
            return self._send(
                200,
                {
                    "page": page,
                    "page_size": size,
                    "total_pages": max(1, math.ceil(len(rows) / size)),
                    "items": rows[start : start + size],
                },
            )
        return self._send(404, {"error": "not found"})

    def log_message(self, *args) -> None:  # keep the lab output readable
        pass


if __name__ == "__main__":
    print("Source C API listening on :8080 (docs at /docs)")
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
