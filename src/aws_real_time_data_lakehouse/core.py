"""Event validation and deterministic daily aggregation for the lakehouse demo."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def validate_records(records: Any) -> list[str]:
    if not isinstance(records, list):
        return ["records must be a list"]
    errors: list[str] = []
    seen: set[str] = set()
    for index, row in enumerate(records):
        if not isinstance(row, dict):
            errors.append(f"record[{index}] must be an object")
            continue
        event_id = row.get("event_id")
        if not isinstance(event_id, str) or not event_id.strip():
            errors.append(f"record[{index}].event_id must be non-empty text")
        elif event_id in seen:
            errors.append(f"record[{index}].event_id is duplicated")
        else:
            seen.add(event_id)
        event_time = row.get("event_time")
        if not isinstance(event_time, str) or not event_time.strip():
            errors.append(f"record[{index}].event_time must be non-empty ISO-8601 text")
        else:
            try:
                datetime.fromisoformat(event_time.replace("Z", "+00:00"))
            except ValueError:
                errors.append(f"record[{index}].event_time must be valid ISO-8601")
    return errors


def analyze(records: list[dict[str, Any]]) -> dict[str, Any]:
    errors = validate_records(records)
    if errors:
        raise ValueError("; ".join(errors))

    accepted = list(records)
    by_day: dict[str, int] = {}
    for row in accepted:
        timestamp = datetime.fromisoformat(row["event_time"].replace("Z", "+00:00"))
        day = timestamp.astimezone(timezone.utc).date().isoformat()
        by_day[day] = by_day.get(day, 0) + 1

    return {
        "accepted": accepted,
        "accepted_count": len(accepted),
        "counts_by_utc_day": dict(sorted(by_day.items())),
    }
