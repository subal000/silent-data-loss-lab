# Lab guide: catch the silent data loss (2 hours)

You've inherited a small pipeline. Three sources send the same kind of event (a payment) in three different shapes. A normaliser maps them onto one canonical table in Postgres. It has tests, a reject table, and it reports zero errors.

It's also losing data. Your job is to prove that, find out which data and why, fix it, and make sure it can't happen quietly again.

```
source A ─┐  (pushes to Kafka + manifest)
source B ─┼─► Kafka raw.* ─► normaliser ─► Postgres: events / rejects / manifests
source C ─┘  (REST API, pulled by our extractor lab/poll_c.py)
```

**Rule:** `lab/source_api.py` plays a vendor's closed system. Learn about it only through HTTP (`/docs`, `/v1/events`, `/v1/stats`), the same way you would with a real vendor.

---

## Step 0: start it (10 min)

```bash
make up
make test
make run
```

Read the output. Every page was fetched, nothing was rejected, and the tests pass. Would you ship this batch?

`make psql` opens a SQL shell if you want to look around.

## Step 1: what does "complete" mean? (15 min)

Before writing any code, answer these with your neighbour:
- How many records *should* be in `events` for batch `run-1`? Who told you that number?
- Sources A and B publish a **manifest** (`SELECT * FROM manifests;`). What does source C give you instead?
- Our extractor reports "sent N events". Why is that number not evidence of completeness?

## Step 2: write the contract (20 min)

`lab/mapping.py` has an `Event` model, which covers the schema only. Write down (in a comment, or in a `CONTRACT.md`) the **completeness clause** for the output table:

> For each batch and each source, the number of rows equals the count the *source* reports, or the batch is marked incomplete and not published.

Then decide: where does each source's expected count come from?

## Step 3: reconcile (25 min)

Finish `lab/reconcile.py` (`make reconcile`):
1. Compare loaded counts with each source's expected count.
2. For source C, find an expected count. Hint: read `curl localhost:8080/docs`.
3. Print coverage per source **and** in total, and exit non-zero if anything is below 100%.

Look at the total line next to source C's line. Which one would a dashboard show? Which one tells you something is wrong?

Stuck? `make solution-reconcile`

## Step 4: trace it (25 min)

You know *how many* are missing. Now find *which ones*, without looking at the vendor's code.
- Profile what you received against what the source says exists. `/v1/stats` breaks totals down by region.
- Is the loss random, or concentrated in one slice? What does that suggest?
- Test your hypothesis against the API with `curl`. Compare `total_pages` under different parameters.

Stuck? `make solution-trace`

## Step 5: fix it and prove it (15 min)

Change the extractor so it stops trusting the vendor's default. Then run a new batch and reconcile it:

```bash
make run RUN_ID=run-2
make reconcile RUN_ID=run-2
```

Prove it with numbers: run-1 vs run-2 coverage, side by side. Solution: `solutions/poll_c_fix.md`.

## Step 6: wrap-up (10 min)

- Which of these would have caught the bug in production: tests, the reject table, HTTP status checks, or reconciliation?
- Where else do you rely on a default you've never checked?
- Take-home checklist: see the README.

`make down` deletes everything.
