import pytest

from aws_real_time_data_lakehouse import core


def test_validation_rejects_non_object_rows():
    assert core.validate_records(["bad"]) == ["record[0] must be an object"]


def test_validation_rejects_missing_and_invalid_fields():
    errors = core.validate_records([{"event_id": "e1", "event_time": "yesterday"}])
    assert any("valid ISO-8601" in error for error in errors)
    assert any("duplicated" in error for error in core.validate_records([
        {"event_id": "e1", "event_time": "2026-01-01T00:00:00Z"},
        {"event_id": "e1", "event_time": "2026-01-01T01:00:00Z"},
    ]))


def test_analysis_aggregates_by_utc_day():
    records = [
        {"event_id": "e1", "event_time": "2026-01-01T23:30:00-02:00"},
        {"event_id": "e2", "event_time": "2026-01-02T02:00:00Z"},
    ]
    result = core.analyze(records)
    assert result["accepted_count"] == 2
    assert result["counts_by_utc_day"] == {"2026-01-02": 2}


def test_analysis_rejects_invalid_records():
    with pytest.raises(ValueError, match="event_id"):
        core.analyze([{"event_time": "2026-01-01T00:00:00Z"}])


def test_analysis_handles_empty_input():
    assert core.analyze([])["counts_by_utc_day"] == {}
