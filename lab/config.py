import os

KAFKA_BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "localhost:9092")
PG_DSN = os.environ.get("PG_DSN", "postgresql://lab:lab@localhost:5433/lab")
SOURCE_C_URL = os.environ.get("SOURCE_C_URL", "http://localhost:8080")
RUN_ID = os.environ.get("RUN_ID", "run-1")

RAW_TOPICS = {"a": "raw.source_a", "b": "raw.source_b", "c": "raw.source_c"}
MANIFEST_TOPIC = "manifests"
