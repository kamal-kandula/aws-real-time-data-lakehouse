"""AWS S3 landing-zone writer for validated event JSONL."""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from typing import Any
from .core import validate_records


def write_events_to_s3(records: list[dict[str, Any]], bucket: str, prefix: str = "raw/events", client=None) -> dict[str, Any]:
    errors = validate_records(records)
    if errors:
        raise ValueError("; ".join(errors))
    if not isinstance(bucket, str) or not bucket.strip():
        raise ValueError("bucket is required")
    if client is None:
        try:
            import boto3
        except ImportError as exc:
            raise RuntimeError("S3 publishing requires: pip install -e '.[aws]'") from exc
        client = boto3.client("s3")
    partitions: dict[str, list[dict[str, Any]]] = {}
    for row in records:
        timestamp = datetime.fromisoformat(row["event_time"].replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        day = timestamp.astimezone(timezone.utc).date().isoformat()
        partitions.setdefault(day, []).append(row)
    written = []
    for day, rows in sorted(partitions.items()):
        body = "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows).encode()
        digest = hashlib.sha256(body).hexdigest()[:16]
        key = f"{prefix.strip('/')}/event_date={day}/events-{digest}.jsonl"
        client.put_object(Bucket=bucket, Key=key, Body=body, ContentType="application/x-ndjson")
        written.append({"bucket": bucket, "key": key, "records": len(rows), "sha256": hashlib.sha256(body).hexdigest()})
    return {"objects_written": written, "record_count": len(records)}
