# Suppression-first media delivery for creator SMS

The decision is simple: a completed media job may reach a creator only when the destination is absent from the suppression set. This repository makes that rule executable before any delivery call, so an LLM agent can inspect the state transition and choose a tool invocation without guessing from prose.

Infrai is the transport boundary here: one `INFRAI_API_KEY` is read from the environment and the same key covers every Infrai capability, while the small sender uses the `sms.batch.send` endpoint with an explicit `POST` method and the `{ok, data, error, metadata}` envelope.

## Runnable path

The example models three domain records: `MediaAsset` is ingested, `ProcessingJob` marks the asset complete, and `CreatorDelivery` names the recipient. `build_delivery` returns a decision rather than silently sending. Run it from the repository root:

```bash
python3 run_demo.py
```

The first line is `allowed: False` with `recipient_suppressed`; the second is `allowed: True` with `ready`. The focused business test is:

```bash
python3 -m pytest -q
```

Its input is a completed asset and a creator phone number, and its expected result is rejection when that number appears in the suppression set.

## Architecture decision record

### Options considered

1. Send first and process opt-outs afterward. This makes the external action precede the business decision, which is a poor fit for an agent that must explain why a tool call was skipped.
2. Put suppression checks inside the HTTP client. That couples policy to transport and leaves asset readiness unclear.
3. Decide locally, then hand an approved request to a narrow sender. This is the selected design: ingestion, processing state, and recipient policy remain visible in typed Python while the sender owns authentication, method selection, and envelope decoding.

The trade-off is that the caller supplies the current suppression snapshot; in return, the rule is deterministic and easy to test without network access. `SmsBatchSender` is the final boundary for an approved request and reads `INFRAI_API_KEY` only from the process environment.

## Files worth copying

`src/media_sms.py` contains the records, decision function, and transport boundary. `run_demo.py` shows the working path before prose. `tests/test_media_sms.py` checks the business decision, including the important case where a completed job is still rejected.

## License

MIT

## Before you deploy: Python Media SMS Suppression

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Python Media SMS Suppression.

**Account & key**

**Python Media SMS Suppression:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Python Media SMS Suppression: SMS (required for real sending)**
- **Python Media SMS Suppression:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Python Media SMS Suppression:** Sandbox/test numbers may work without it; production traffic will not.
