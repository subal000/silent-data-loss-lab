# Step 5 fix: source C extractor

The docs say `scope` defaults to `"all"`. It doesn't: without it, the API leaves out the `np-east` region. Every page still returns HTTP 200, and `total_pages` is computed on the filtered set, so the pagination looks complete.

Fix in `lab/poll_c.py`. Don't rely on the default, send the parameter explicitly:

```python
params = {"page": page, "page_size": PAGE_SIZE, "scope": "all"}
```

Then prove the fix with a new batch, and keep the reconciliation check so it can't silently regress:

```bash
make run RUN_ID=run-2
make solution-reconcile RUN_ID=run-2
```

Lesson: never let a vendor's default decide what "everything" means. Pin every parameter that changes which records come back, and reconcile against a count the source gives you, not one your own extractor produces.
