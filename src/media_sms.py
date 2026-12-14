"""A small media-delivery workflow with suppression as a first-class decision."""

from dataclasses import dataclass
import json
import os
from typing import Any, Mapping, Sequence
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class MediaAsset:
    asset_id: str
    stream_url: str
    title: str


@dataclass(frozen=True)
class ProcessingJob:
    job_id: str
    asset_id: str
    status: str


@dataclass(frozen=True)
class CreatorDelivery:
    creator_id: str
    phone_number: str
    asset_id: str


@dataclass(frozen=True)
class DeliveryDecision:
    allowed: bool
    reason: str
    delivery: CreatorDelivery


class InfraiError(RuntimeError):
    """A business result returned in the API envelope."""

    def __init__(self, error: Mapping[str, Any], status: int) -> None:
        super().__init__(str(error))
        self.error = dict(error)
        self.status = status


class SmsBatchSender:
    """The narrow transport boundary; domain decisions stay independent of HTTP."""

    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or os.environ.get("INFRAI_API_KEY")

    def send(self, request_body: Mapping[str, Any]) -> Mapping[str, Any]:
        if not self.api_key:
            raise ValueError("INFRAI_API_KEY is required for delivery")
        request = Request(
            "https://api.infrai.cc/v1/sms/batch/send",
            method="POST",
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            data=json.dumps(dict(request_body)).encode("utf-8"),
        )
        with urlopen(request) as response:
            envelope = json.loads(response.read().decode("utf-8"))
            if not envelope.get("ok"):
                raise InfraiError(envelope.get("error", {}), response.status)
            return envelope.get("data", {})


def decide_delivery(
    asset: MediaAsset,
    job: ProcessingJob,
    delivery: CreatorDelivery,
    suppressed_numbers: Sequence[str],
) -> DeliveryDecision:
    """Allow only completed assets whose destination is absent from suppression."""
    if job.asset_id != asset.asset_id or job.status != "complete":
        return DeliveryDecision(False, "asset_not_ready", delivery)
    if delivery.phone_number in set(suppressed_numbers):
        return DeliveryDecision(False, "recipient_suppressed", delivery)
    return DeliveryDecision(True, "ready", delivery)


def build_delivery(asset: MediaAsset, job: ProcessingJob, delivery: CreatorDelivery, suppressed_numbers: Sequence[str]) -> DeliveryDecision:
    return decide_delivery(asset, job, delivery, suppressed_numbers)

