from aws_real_time_data_lakehouse.storage import write_events_to_s3


class FakeS3:
    def __init__(self): self.objects = []
    def put_object(self, **kwargs): self.objects.append(kwargs)


def test_s3_writer_validates_and_writes_date_partitions():
    client = FakeS3()
    result = write_events_to_s3([
        {"event_id":"e1","event_time":"2026-12-01T10:00:00Z"},
        {"event_id":"e2","event_time":"2026-12-02T10:00:00Z"},
    ], "portfolio-bucket", client=client)
    assert result["record_count"] == 2
    assert len(client.objects) == 2
    assert all("event_date=" in item["Key"] for item in client.objects)
    assert all(item["ContentType"] == "application/x-ndjson" for item in client.objects)


def test_naive_event_timestamps_are_treated_as_utc():
    client = FakeS3()
    result = write_events_to_s3(
        [{"event_id": "naive", "event_time": "2026-12-01T23:30:00"}],
        "portfolio-bucket",
        client=client,
    )
    assert "event_date=2026-12-01" in result["objects_written"][0]["key"]
