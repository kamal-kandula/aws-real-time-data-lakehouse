# AWS Real-Time Data Lakehouse

A local event validation/UTC partitioning core with an optional, working Amazon S3 landing-zone writer.

## Implemented

- Validate event IDs and ISO-8601 event timestamps.
- Produce UTC-day summaries in the Python core.
- Serialize events as deterministic JSON Lines.
- Write content-hash-named objects to S3 under event_date=YYYY-MM-DD partitions.
- Unit-test the S3 adapter using a mocked boto3-compatible client.
- Expose the local analysis core through FastAPI.

This repository does not claim that Glue, EMR, Kafka, Redshift, or Airflow jobs have been deployed. The S3 adapter is implemented; an AWS account and credentials are required to execute a real upload.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,aws]"
pytest -q
```

Configure AWS credentials using the standard boto3 credential chain (for example, an IAM role or aws configure).

## Upload validated events

```python
from aws_real_time_data_lakehouse.storage import write_events_to_s3

result = write_events_to_s3(
    records=[
        {"event_id": "e-1", "event_time": "2026-12-01T10:00:00Z", "event_type": "order"}
    ],
    bucket="YOUR_BUCKET",
    prefix="raw/events",
)
print(result)
```

The writer emits JSONL objects with SHA-256-derived names and returns object keys, record counts, and hashes. Repeating identical input writes to the same object key.

## Run the API

```bash
uvicorn aws_real_time_data_lakehouse.api:app --reload
```

Open http://127.0.0.1:8000/docs.

## Scope

The object writer is a landing-zone adapter, not a complete streaming lakehouse. IAM least privilege, encryption, lifecycle policy, catalog registration, schema evolution, orchestration, and downstream query engines must be configured for a real deployment.

## License

MIT