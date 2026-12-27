"""Потоки, ошибки долгих запросов, повторы и таймаут."""

from __future__ import annotations

import pytest

from zvenoai import AsyncZvenoAI, ZvenoAI
from zvenoai.core.api_error import ApiError
from zvenoai.errors import BadGatewayError, ForbiddenError, PaymentRequiredError, UnauthorizedError

from .conftest import CHAT_COMPLETION, SSE, Held

MSG = [{"role": "user", "content": "hi"}]
JOB = {"id": "job_1", "status": "pending", "polling_url": "x"}


def connect(server, max_retries: int = 0) -> ZvenoAI:
    return ZvenoAI(api_key="k", base_url=server.url, max_retries=max_retries)


def chunk(content: str) -> dict:
    return {
        "id": "g",
        "object": "chat.completion.chunk",
        "created": 1,
        "model": "m/x",
        "choices": [{"index": 0, "delta": {"content": content}, "finish_reason": None}],
    }


def test_stream_keeps_going_after_done_in_text(server):
    parts = ["Поток заканчивается строкой ", "data: [DONE]", ", после неё событий нет."]
    server.on("POST", "/v1/chat/completions", SSE([chunk(p) for p in parts]))
    stream = connect(server).chat.send_stream(model="m/x", messages=MSG)
    assert [c.choices[0].delta.content for c in stream] == parts


def test_stream_delivers_event_of_several_megabytes(server):
    image = "A" * (3 * 1024 * 1024)
    server.on("POST", "/v1/chat/completions", SSE([chunk(image)]))
    stream = connect(server).chat.send_stream(model="m/x", messages=MSG)
    assert [len(c.choices[0].delta.content) for c in stream] == [len(image)]


def test_error_inside_200_raises_by_code(server):
    error = {"error": {"code": 502, "message": "upstream failed"}}
    server.on("POST", "/v1/chat/completions", Held(error))
    with pytest.raises(BadGatewayError) as e:
        connect(server).chat.send(model="m/x", messages=MSG)
    assert e.value.status_code == 502
    assert e.value.body["error"]["message"] == "upstream failed"


async def test_async_error_inside_200_raises_by_code(server):
    server.on("POST", "/v1/chat/completions", Held({"error": {"code": 502, "message": "upstream failed"}}))
    client = AsyncZvenoAI(api_key="k", base_url=server.url, max_retries=0)
    with pytest.raises(BadGatewayError):
        await client.chat.send(model="m/x", messages=MSG)


def test_anthropic_error_inside_200_raises_by_type(server):
    server.on("POST", "/v1/messages", Held({"error": {"type": "permission_error", "message": "no"}, "type": "error"}))
    with pytest.raises(ForbiddenError):
        connect(server).messages.send(model="m/x", max_tokens=8, messages=MSG)


def test_error_inside_200_is_retried(server):
    server.on_once("POST", "/v1/chat/completions", Held({"error": {"code": 503, "message": "busy"}}))
    server.on("POST", "/v1/chat/completions", CHAT_COMPLETION)
    out = connect(server, max_retries=1).chat.send(model="m/x", messages=MSG)
    assert out.choices[0].message.content == "ок"
    assert len(server.requests) == 2


@pytest.mark.parametrize(
    "call, path, body, read",
    [
        (
            lambda c: c.responses.send(model="m/x", input="hi"),
            "/v1/responses",
            {"id": "r", "object": "response", "created_at": 1, "model": "m/x", "status": "completed", "output": []},
            lambda out: (out.id, out.output_text),
        ),
        (
            lambda c: c.embeddings.generate(model="m/x", input="hi", encoding_format="base64"),
            "/v1/embeddings",
            {"id": "r", "object": "list", "model": "m/x", "data": [{"object": "embedding", "index": 0, "embedding": "AAAA"}]},
            lambda out: (out.id, out.data[0].embedding),
        ),
        (
            lambda c: c.chat.send(model="m/x", messages=MSG),
            "/v1/chat/completions",
            {**CHAT_COMPLETION, "id": "r", "usage": {"prompt_tokens": 1, "completion_tokens": None, "total_tokens": 1}},
            lambda out: (out.id, out.usage.completion_tokens),
        ),
    ],
    ids=["missing field", "other type", "null"],
)
def test_paid_answer_survives_unexpected_fields(server, call, path, body, read):
    server.on("POST", path, body)
    expected = {"/v1/embeddings": "AAAA"}.get(path)
    assert read(call(connect(server))) == ("r", expected)


def test_video_retry_reuses_idempotency_key(server):
    server.on_once("POST", "/v1/videos", {"error": {"code": 503, "message": "busy"}}, status=503)
    server.on("POST", "/v1/videos", JOB, status=202)
    client = connect(server, max_retries=1)
    client.videos.create(model="m/x", prompt="cat")
    client.videos.create(model="m/x", prompt="cat")
    client.videos.create(model="m/x", prompt="cat", idempotency_key="order-1")
    first, retry, following, own = [r["headers"]["idempotency-key"] for r in server.requests]
    assert first and retry == first
    assert following != first
    assert own == "order-1"


def test_idempotency_key_from_client_headers_is_kept(server):
    server.on("POST", "/v1/videos", JOB, status=202)
    client = ZvenoAI(api_key="k", base_url=server.url, headers={"idempotency-key": "order-2"})
    client.videos.create(model="m/x", prompt="cat")
    client.videos.create(model="m/x", prompt="cat", idempotency_key="order-3")
    assert [r["headers"]["idempotency-key"] for r in server.requests] == ["order-2", "order-3"]


def test_default_timeout_fits_long_generations(server):
    assert connect(server)._client_wrapper.get_timeout() == 600


def test_stream_keeps_chunks_with_missing_or_null_fields(server):
    delta = {"index": 0, "delta": {"content": "текст"}}
    server.on("POST", "/v1/chat/completions", SSE([
        {"id": "gen-1", "choices": [delta]},
        {"id": "gen-1", "object": None, "created": None, "model": None, "choices": [delta]},
    ]))
    chunks = list(ZvenoAI(api_key="k", base_url=server.url).chat.send_stream(model="m/x", messages=[]))
    assert [c.choices[0].delta.content for c in chunks] == ["текст", "текст"]


async def test_async_stream_keeps_chunks_with_missing_fields(server):
    server.on("POST", "/v1/chat/completions", SSE([{"choices": [{"delta": {"content": "текст"}}]}]))
    client = AsyncZvenoAI(api_key="k", base_url=server.url)
    chunks = [c async for c in client.chat.send_stream(model="m/x", messages=[])]
    assert [c.choices[0].delta.content for c in chunks] == ["текст"]


def test_malformed_stream_event_is_reported_without_its_content(server, caplog):
    class Broken(SSE):
        def encode(self) -> bytes:
            return b'data: {"choices": [{"delta": {"content": "secret\n\n' + super().encode()

    server.on("POST", "/v1/chat/completions", Broken([chunk("текст")]))
    chunks = list(connect(server).chat.send_stream(model="m/x", messages=[]))
    assert [c.choices[0].delta.content for c in chunks] == ["текст"]
    [record] = caplog.records
    assert record.name.startswith("zvenoai") and "JSONDecodeError" in record.getMessage()
    assert "secret" not in caplog.text


@pytest.mark.parametrize(
    "status, body, expected",
    [
        (401, {"error": {"code": 401, "message": "bad key"}}, UnauthorizedError),
        (402, {"error": {"code": 402, "message": "no money"}}, PaymentRequiredError),
        (502, b"<html>Bad Gateway</html>", BadGatewayError),
        (418, {"error": {"code": 418, "message": "teapot"}}, ApiError),
    ],
)
def test_error_class_follows_status_in_every_method(server, status, body, expected):
    server.on("GET", "/v1/credits", body, status=status)
    with pytest.raises(ApiError) as exc:
        connect(server).credits.get()
    assert type(exc.value) is expected
    assert exc.value.status_code == status


async def test_async_error_class_follows_status(server):
    server.on("GET", "/v1/credits", {"error": {"code": 401, "message": "bad key"}}, status=401)
    with pytest.raises(UnauthorizedError):
        await AsyncZvenoAI(api_key="k", base_url=server.url, max_retries=0).credits.get()
