# ZvenoAI Python SDK

[Русский](https://github.com/zvenoai/python-sdk/blob/main/README.md) · [API reference](https://github.com/zvenoai/python-sdk/blob/main/REFERENCE.md)

The official SDK for [ZvenoAI](https://zveno.ai): hundreds of models (Claude, GPT, Gemini, DeepSeek, Qwen and more) behind one API key, billed in rubles. A typed client for every public API method: chat, Responses, Anthropic Messages, embeddings, images, video, speech recognition, files, moderation, the model catalogue with ruble prices, balance, key spend and the cost of each generation.

The SDK is generated from the ZvenoAI OpenAPI specification, so request and response types match the API.

## Install

```bash
pip install zvenoai
```

Python 3.10+. Create a key in your [dashboard](https://zveno.ai/api-keys):

```bash
export ZVENOAI_API_KEY="sk-..."
```

## Quick start

```python
from zvenoai import ZvenoAI

client = ZvenoAI()  # reads ZVENOAI_API_KEY, or ZvenoAI(api_key="sk-...")

completion = client.chat.send(
    model="anthropic/claude-sonnet-4.6",
    messages=[{"role": "user", "content": "Hi! Tell me about yourself in two sentences."}],
)
print(completion.choices[0].message.content)
```

Models are always addressed as `vendor/model`. See `client.models.list()` or the [catalogue](https://zveno.ai/models).

### Streaming

```python
for chunk in client.chat.send_stream(
    model="deepseek/deepseek-v4.1-flash",
    messages=[{"role": "user", "content": "Write a haiku about Moscow"}],
):
    if chunk.error:
        raise RuntimeError(f"stream failed: {chunk.error.message}")
    if chunk.choices:
        print(chunk.choices[0].delta.content or "", end="", flush=True)
```

If an error happens mid-stream, the HTTP status is already 200: it arrives as the last chunk with `finish_reason="error"` and `chunk.error`. Check it, or a cut-off answer looks like a success.

`client.responses.send()` and `client.responses.send_stream()` work the same way.

### Async client

```python
import asyncio
from zvenoai import AsyncZvenoAI

async def main() -> None:
    client = AsyncZvenoAI()
    completion = await client.chat.send(
        model="anthropic/claude-sonnet-4.6",
        messages=[{"role": "user", "content": "Hi!"}],
    )
    print(completion.choices[0].message.content)

asyncio.run(main())
```

## Provider routing

A model is usually served by several providers with different price, speed and data-retention policy. By default ZvenoAI picks the route and fails over automatically. You can steer it per request:

```python
completion = client.chat.send(
    model="anthropic/claude-sonnet-4.6",
    models=["openai/gpt-5.3-codex"],  # fallback models, in order
    messages=[{"role": "user", "content": "..."}],
    provider={
        "zdr": True,          # only providers that do not retain requests
        "sort": "price",      # cheapest first
        "max_price": {"prompt": 0.5, "completion": 2.0},  # RUB per 1,000 tokens
    },
)
```

| Key | Effect |
|---|---|
| `order` | Provider order. A preference: the rest stay as fallbacks |
| `only` / `ignore` | Use only these / never use these |
| `allow_fallbacks` | `False` — first matching route only, no fallbacks |
| `sort` | `price`, `throughput` or `latency`. Model suffixes `:floor` and `:nitro` mean `price` and `throughput` |
| `max_price` | Price ceiling in RUB per 1,000 tokens (`prompt`, `completion`) |
| `zdr` | Only providers that do not retain request data |
| `data_collection` | `deny` — only providers that do not train on your data |
| `require_parameters` | Only providers that support every request parameter |
| `quantizations` | Allowed quantizations, e.g. `["fp16", "fp8"]` |

An unsatisfiable constraint fails with 400 instead of silently picking something else. Providers and prices for a model:

```python
result = client.models.list_providers(vendor="anthropic", model="claude-sonnet-4.6")
for p in result.providers:
    print(p.provider, p.price_in_per1k, p.price_out_per1k, p.data_retention_policy)
```

## Cost, balance and spend

```python
generation = client.generations.get(id=completion.id).data
print(generation.total_cost, generation.currency, generation.provider)  # "1.2345" RUB ...

key = client.key.get().data
print(key.balance, key.usage_monthly, key.limit_remaining)  # rubles; limit_remaining None means no limit

print(client.credits.get().data.balance)
for row in client.activity.get().data:  # spend by day and model, last 30 days
    print(row.date, row.model, row.cost, row.requests)
```

Money fields arrive as the API sends them: decimal strings (`"15.50"`) for generations, credits, activity and model prices, numbers for the key. Use `decimal.Decimal(value)` for arithmetic.

## Model catalogue

```python
models = client.models.list(search="claude", model_type="chat", sort_by="price", per_page=20)
for m in models.data:
    print(m.id, m.context_length, m.price_in_per1k, m.price_out_per1k)  # RUB per 1,000 tokens
```

`model_type`: `chat`, `audio_transcription`, `image_generation`, `video_generation`, `embeddings`; without it you get chat and speech recognition.

## Other methods

| Method | What it does |
|---|---|
| `client.responses.send()` | Responses API |
| `client.messages.send()`, `send_stream()` | Anthropic Messages API, single response or event stream |
| `client.embeddings.generate()` | Embeddings |
| `client.rerank.rerank()` | Rerank documents against a query. Not available yet: the API answers 501 |
| `client.images.generate()`, `generate_stream()` | Image generation, a plain response or a stream with partial images |
| `client.videos.create()`, `get()`, `get_content()` | Video generation |
| `client.audio.transcribe()` | Speech recognition |
| `client.files.upload()`, `list()`, `get()`, `get_content()`, `delete()` | Files |
| `client.containers.create()`, `list()`, `get()`, `delete()`, `client.containers.files.*` | Tool containers: lifecycle, files, promoting a result to the Files API |
| `client.moderations.create()` | Moderation |

All parameters and types are in the [reference](https://github.com/zvenoai/python-sdk/blob/main/REFERENCE.md).

## Errors

A 4xx or 5xx response raises its own exception class: `BadRequestError`, `UnauthorizedError`, `PaymentRequiredError` (not enough money on the balance or in the key limit), `TooManyRequestsError` and others from `zvenoai.errors`. Each has `status_code`, `headers` and `body`.

```python
from zvenoai.core.api_error import ApiError
from zvenoai.errors import PaymentRequiredError

try:
    client.chat.send(model="anthropic/claude-sonnet-4.6", messages=[{"role": "user", "content": "..."}])
except PaymentRequiredError:
    print("Top up your balance: https://zveno.ai/balance")
except ApiError as e:
    print(e.status_code, e.body)
```

## Configuration

```python
client = ZvenoAI(
    api_key="sk-...",   # defaults to ZVENOAI_API_KEY
    timeout=600,        # seconds, default 600
    max_retries=2,      # retries on 408, 429 and 5xx
)
```

Every method accepts `request_options={"timeout_in_seconds": 30, "max_retries": 5, "additional_headers": {...}}`. Pass your own `httpx.Client` as `httpx_client`. For the raw response with headers use `client.chat.with_raw_response.send(...)`.

A retried video is not paid for twice: the SDK sends `videos.create` with an `Idempotency-Key` header, and the retry returns the first job. You can pass your own key in the request.

## Known limitations

- `rerank` is not available yet: the API answers 501. The method stays in the SDK and will work without an upgrade once it is enabled.
- `audio.transcribe` parses JSON responses only: use `response_format="json"` or `"verbose_json"`. `text`, `srt` and `vtt` will come in a later release.

## Versioning

The SDK follows [semver](https://semver.org/). While on `0.x`, a minor release may change the public surface; changes are listed in the [CHANGELOG](https://github.com/zvenoai/python-sdk/blob/main/CHANGELOG.md).

## Docs and support

- API docs: https://zveno.ai/docs
- Models and prices: https://zveno.ai/models
- Support: support@zveno.ai

## License

Apache-2.0
