from __future__ import annotations
from datetime import datetime, timezone
from typing import Any

def validate_records(records: list[dict[str,Any]]) -> list[str]:
    if not isinstance(records,list): return ["records must be a list"]
    errors=[]
    for i,r in enumerate(records):
        if not isinstance(r,dict): errors.append(f"record[{i}] must be an object"); continue
        if not r.get("event_id"): errors.append(f"record[{i}].event_id is required")
        if not r.get("event_time"): errors.append(f"record[{i}].event_time is required")
    return errors

def analyze(records: list[dict[str,Any]]) -> dict[str,Any]:
    seen=set(); accepted=[]; duplicates=[]; invalid=[]
    for row in records:
        eid=row.get("event_id") if isinstance(row,dict) else None
        if not eid or not row.get("event_time"):
            invalid.append(eid); continue
        if eid in seen: duplicates.append(eid); continue
        seen.add(eid); accepted.append(row)
    by_day={}
    for row in accepted:
        ts=datetime.fromisoformat(str(row["event_time"]).replace("Z","+00:00"))
        day=ts.astimezone(timezone.utc).date().isoformat()
        by_day[day]=by_day.get(day,0)+1
    return {"accepted":accepted,"duplicate_event_ids":duplicates,"invalid_event_ids":invalid,"counts_by_utc_day":dict(sorted(by_day.items()))}

