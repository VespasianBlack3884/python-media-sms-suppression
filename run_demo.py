from src.media_sms import CreatorDelivery, MediaAsset, ProcessingJob, build_delivery


asset = MediaAsset("asset-17", "https://media.example/17", "Agent field notes")
job = ProcessingJob("job-17", asset.asset_id, "complete")

for number, suppressed in (("+15550001", ("+15550001",)), ("+15550002", ("+15550001",))):
    result = build_delivery(
        asset,
        job,
        CreatorDelivery("creator-7", number, asset.asset_id),
        suppressed,
    )
    print({"phone_number": number, "allowed": result.allowed, "reason": result.reason})

