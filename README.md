# Silent data loss lab

A hands-on lab about data defects that produce **plausible output instead of errors**.

Three sources feed a Kafka → Python → Postgres pipeline. Every check passes: tests, HTTP status codes, a reject table. Meanwhile 1.8% of one source's records never arrive. Participants prove the loss, trace it to its cause without reading the vendor's code, fix it, and make the pipeline refuse to publish an incomplete batch.

It's based on a real production incident: a vendor's documentation said a parameter was optional, and leaving it out silently filtered part of the data.

```
make up      # Kafka (KRaft), Postgres, and a mock vendor REST API, all in Docker
make test    # mapping tests: all green
make run     # one batch: produce A+B, extract C, normalise
make solution-reconcile
```

```
reconciliation, batch run-1
  source    expected    loaded   missing   coverage
  a             5000      5000         0    100.00%
  b             5000      5000         0    100.00%
  c             6000      5892       108     98.20%   <-- FAIL
  total        16000     15892       108     99.33%
RESULT: INCOMPLETE: do not publish this batch
```

The participant guide is **[LAB.md](LAB.md)**.

**Needs:** Docker with about 4 GB RAM free, `make` and `curl`. No cloud account, and no Python on the host (everything runs in containers).

## What's in it

| Path | What |
|---|---|
| `lab/data.py` | Deterministic data for three sources with incompatible shapes (ISO-UTC / epoch-ms / day-first local time; NPR / paisa / string amounts) |
| `lab/produce.py` | Sources A and B push to Kafka and publish a manifest per batch |
| `lab/source_api.py` | Source C: a paginated vendor API with docs that don't match its behaviour |
| `lab/poll_c.py` | Our extractor for C. Checks every HTTP status, walks every page, and still loses data |
| `lab/mapping.py` | Canonical `Event` contract (pydantic) and the per-source mappers |
| `lab/normalise.py` | Kafka consumer → Postgres upsert; rejects are stored, never swallowed; offsets committed after rows |
| `lab/reconcile.py` | Exercise starter |
| `solutions/` | Reconciliation, region-level trace, and the fix |

## Take-home checklist

1. **Every batch has an expected count, and it comes from the source**, not from your own extractor.
2. **Reconcile per source, not just in total.** A 1.8% hole in one source showed up as 99.33% overall.
3. **Fail loudly.** An incomplete batch exits non-zero and doesn't get published.
4. **Pin every parameter that decides which records come back.** Never rely on a vendor default.
5. **Profile the gap.** Loss concentrated in one slice means a filter, not noise.
6. **Store rejects, never swallow them.** But know that a clean reject table proves nothing about records that never arrived.

## Full-day workshop version

This lab is the last module of a full-day workshop, *Build a real-time pipeline in a day: Kafka → Flink → StarRocks*:

| Module | Time | Status |
|---|---|---|
| 1. Ingest: Kafka topics, keys, partitions; three inconsistent sources | 1 h | sources and topics in this repo |
| 2. Normalise: a Flink job mapping every source onto one schema | 1.5 h | planned (Python normaliser here as the reference) |
| 3. Enrich: keyed state lookups with a fallback for late reference data | 1 h | planned |
| 4. Serve: StarRocks primary-key tables, upserts on write | 1 h | planned |
| 5. Prove it's complete: reconciliation and the planted silent loss | 1 h | **this lab, working** |
| 6. Wrap-up: what changes at production scale | 0.5 h | |

## Author

Subal Ghimire, data engineer. [github.com/subal000](https://github.com/subal000) · [linkedin.com/in/subalghimire](https://linkedin.com/in/subalghimire)
