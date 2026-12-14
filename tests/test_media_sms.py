from src.media_sms import CreatorDelivery, MediaAsset, ProcessingJob, build_delivery


def test_suppression_wins_over_a_completed_media_job() -> None:
    asset = MediaAsset("asset-1", "https://media.example/1", "Lesson one")
    job = ProcessingJob("job-1", "asset-1", "complete")
    creator = CreatorDelivery("creator-1", "+15550100", "asset-1")

    result = build_delivery(asset, job, creator, ("+15550100",))

    assert result.allowed is False
    assert result.reason == "recipient_suppressed"


def test_completed_media_job_can_be_delivered_when_not_suppressed() -> None:
    asset = MediaAsset("asset-2", "https://media.example/2", "Lesson two")
    job = ProcessingJob("job-2", "asset-2", "complete")
    creator = CreatorDelivery("creator-2", "+15550101", "asset-2")

    result = build_delivery(asset, job, creator, ())

    assert result.allowed is True
    assert result.reason == "ready"

