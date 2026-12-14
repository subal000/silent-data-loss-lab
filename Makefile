RUN_ID ?= run-1
LAB = docker compose run --rm -e RUN_ID=$(RUN_ID) lab

.PHONY: up run produce poll normalise reconcile solution-reconcile solution-trace psql test down

up:                 ## start Kafka, Postgres and the source C API
	docker compose up -d --build --wait kafka postgres source-api
	docker compose build lab

run: produce poll normalise   ## one full batch: A+B produce, C extract, normalise

produce:
	$(LAB) python -m lab.produce
poll:
	$(LAB) python -m lab.poll_c
normalise:
	$(LAB) python -m lab.normalise

reconcile:          ## your version (step 3)
	$(LAB) python -m lab.reconcile
solution-reconcile:
	$(LAB) python -m solutions.reconcile
solution-trace:
	$(LAB) python -m solutions.trace_c

psql:
	docker compose exec postgres psql -U lab -d lab

test:
	$(LAB) python -m pytest -q tests

down:               ## stop everything and delete all data
	docker compose down -v
