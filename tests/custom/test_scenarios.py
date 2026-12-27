"""Сценарии ZvenoAI SDK на локальном мок-сервере."""

from __future__ import annotations

from urllib.parse import parse_qs

import pytest

from zvenoai import AsyncZvenoAI, ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment
from zvenoai.errors import PaymentRequiredError, TooManyRequestsError

from .conftest import CHAT_COMPLETION, SSE

MSG = [{"role": "user", "content": "hi"}]
KEY = {
    "data": {
        "label": "prod",
        "limit": None,
        "limit_reset": None,
        "limit_remaining": None,
        "include_byok_in_limit": False,
        "usage": 150.5,
        "usage_daily": 1.0,
        "usage_weekly": 2.0,
        "usage_monthly": 3.0,
        "byok_usage": 0,
        "byok_usage_daily": 0,
        "byok_usage_weekly": 0,
        "byok_usage_monthly": 0,
        "is_free_tier": False,
        "is_management_key": False,
        "is_provisioning_key": False,
        "expires_at": None,
        "rate_limit": {"requests": -1, "interval": "10s", "note": "deprecated"},
        "currency": "RUB",
        "balance": 1000.0,
    }
}


def test_production_url_and_env_key(monkeypatch):
    monkeypatch.setenv("ZVENOAI_API_KEY", "zv-env")
    client = ZvenoAI()
    assert ZvenoAIEnvironment.PRODUCTION.value == "https://api.zveno.ai"
    assert client._client_wrapper.get_base_url() == "https://api.zveno.ai"
    assert client._client_wrapper.get_headers()["Authorization"] == "Bearer zv-env"


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("ZVENOAI_API_KEY", raising=False)
    with pytest.raises(Exception, match="ZVENOAI_API_KEY"):
        ZvenoAI()


def test_chat_send_sends_typed_provider(server):
    server.on("POST", "/v1/chat/completions", CHAT_COMPLETION)
    client = ZvenoAI(api_key="zv-test", base_url=server.url)
    out = client.chat.send(
        model="anthropic/claude-sonnet-4.5",
        messages=MSG,
        provider={"zdr": True, "sort": "price", "max_price": {"prompt": 0.5}},
        models=["openai/gpt-5"],
    )
    assert out.choices[0].message.content == "ок"
    body = server.last["json"]
    assert body["provider"] == {"zdr": True, "sort": "price", "max_price": {"prompt": 0.5}}
    assert body["models"] == ["openai/gpt-5"]
    assert server.last["headers"]["authorization"] == "Bearer zv-test"


def test_chat_send_stream_yields_chunks(server):
    chunk = {
        "id": "gen-1",
        "object": "chat.completion.chunk",
        "created": 1,
        "model": "m/x",
        "choices": [{"index": 0, "delta": {"content": "при"}, "finish_reason": None}],
    }
    tail = {**chunk, "choices": [{"index": 0, "delta": {"content": "вет"}, "finish_reason": "stop"}]}
    server.on("POST", "/v1/chat/completions", SSE([chunk, tail]))
    client = ZvenoAI(api_key="k", base_url=server.url)
    text = "".join(c.choices[0].delta.content or "" for c in client.chat.send_stream(model="m/x", messages=MSG))
    assert text == "привет"
    assert server.last["json"]["stream"] is True


def test_chat_stream_exposes_mid_stream_error(server):
    chunk = {
        "id": "gen-1",
        "object": "chat.completion.chunk",
        "created": 1,
        "model": "m/x",
        "choices": [{"index": 0, "delta": {"content": "при"}, "finish_reason": None}],
    }
    failed = {
        **chunk,
        "choices": [{"index": 0, "delta": {"content": ""}, "finish_reason": "error"}],
        "error": {"code": 502, "message": "upstream connection reset"},
    }
    server.on("POST", "/v1/chat/completions", SSE([chunk, failed]))
    client = ZvenoAI(api_key="k", base_url=server.url)
    chunks = list(client.chat.send_stream(model="m/x", messages=MSG))
    assert chunks[0].error is None
    assert chunks[-1].choices[0].finish_reason == "error"
    assert chunks[-1].error.code == 502
    assert chunks[-1].error.message == "upstream connection reset"


def test_responses_send_stream_parses_events_until_done(server):
    response = {"id": "resp_1", "object": "response", "created_at": 1, "model": "m/x", "output": [], "status": "in_progress"}
    created = {"type": "response.created", "sequence_number": 0, "response": response}
    deltas = [
        {"type": "response.output_text.delta", "sequence_number": i + 1, "output_index": 0, "content_index": 0, "delta": d}
        for i, d in enumerate(["при", "вет"])
    ]
    failed = {"type": "error", "error": {"code": "rate_limit_exceeded", "message": "slow down"}}
    server.on("POST", "/v1/responses", SSE([created, *deltas, failed]))
    client = ZvenoAI(api_key="k", base_url=server.url)
    events = list(client.responses.send_stream(model="m/x", input="hi"))
    assert [e.type for e in events] == ["response.created", "response.output_text.delta", "response.output_text.delta", "error"]
    assert "".join(e.delta or "" for e in events if e.type == "response.output_text.delta") == "привет"
    assert events[-1].error is not None
    assert server.last["json"]["stream"] is True
    assert server.last["json"]["input"] == "hi"


def test_messages_send_stream_parses_anthropic_events(server):
    events = [
        {"type": "message_start", "message": {"id": "msg_1", "type": "message", "role": "assistant", "model": "anthropic/claude-sonnet-4.5", "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 5, "output_tokens": 0}}},
        {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
        {"type": "ping"},
        {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "при"}},
        {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "вет"}},
        {"type": "content_block_stop", "index": 0},
        {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 2}},
        {"type": "message_stop"},
    ]
    server.on("POST", "/v1/messages", SSE(events, named=True))
    client = ZvenoAI(api_key="k", base_url=server.url)
    got = list(
        client.messages.send_stream(
            model="anthropic/claude-sonnet-4.5", max_tokens=64, messages=[{"role": "user", "content": "hi"}]
        )
    )
    assert [e.type for e in got] == [e["type"] for e in events]
    assert got[0].message.id == "msg_1" and got[0].message.stop_reason is None
    assert "".join(e.delta.text or "" for e in got if e.type == "content_block_delta") == "привет"
    assert got[-2].delta.stop_reason == "end_turn" and got[-2].usage.output_tokens == 2
    assert server.last["json"]["stream"] is True


def test_key_and_generation_are_typed(server):
    server.on("GET", "/v1/key", KEY)
    server.on(
        "GET",
        "/v1/generation",
        {"data": {"id": "gen-1", "model": "openai/gpt-5", "provider": "openai", "total_cost": "1.2345",
                  "currency": "RUB", "created_at": "2026-12-16T10:00:00Z", "status": "success"}},
    )
    client = ZvenoAI(api_key="k", base_url=server.url)
    key = client.key.get().data
    assert key.balance == 1000.0 and key.limit is None
    gen = client.generations.get(id="gen-1").data
    assert parse_qs(server.last["query"]) == {"id": ["gen-1"]}
    assert gen.total_cost == "1.2345" and gen.status == "success"


def test_models_list_and_providers(server):
    server.on("GET", "/v1/models", {"object": "list", "data": [{
        "id": "anthropic/claude-sonnet-4.5", "base_model": "claude-sonnet-4.5", "object": "model", "created": 1,
        "owned_by": "anthropic", "vendor": "anthropic", "name": "Claude Sonnet 4.5", "model_type": "chat",
        "price_in_per_1k": "0.30", "price_out_per_1k": "1.50", "popularity_users_30d": 42,
        "popularity_computed_at": None}]})
    server.on("GET", "/v1/models/anthropic/claude-sonnet-4.5/providers", {
        "model_id": "1", "model_slug": "anthropic/claude-sonnet-4.5", "model_name": "Claude Sonnet 4.5",
        "providers": [{"id": "p1", "provider": "anthropic", "provider_model_id": "c", "updated_at": "x",
                       "routes": [{"provider": "DeepInfra", "pricing": {"base": {"prompt_per_1k": "0.3", "completion_per_1k": "1.5"}}}]}]})
    client = ZvenoAI(api_key="k", base_url=server.url)
    models = client.models.list(search="claude", model_type="chat", per_page=10)
    assert parse_qs(server.last["query"]) == {"search": ["claude"], "model_type": ["chat"], "per_page": ["10"]}
    assert models.data[0].price_in_per1k == "0.30"
    providers = client.models.list_providers(vendor="anthropic", model="claude-sonnet-4.5")
    assert providers.providers[0].provider == "anthropic"
    route = providers.providers[0].routes[0]
    assert (route.provider, route.pricing.base.prompt_per1k) == ("DeepInfra", "0.3")


def test_payment_required_maps_to_error_class(server):
    server.on("POST", "/v1/chat/completions",
              {"error": {"code": 402, "message": "Недостаточно средств", "metadata": {"reason": "insufficient_balance"}}},
              status=402)
    client = ZvenoAI(api_key="k", base_url=server.url, max_retries=0)
    with pytest.raises(PaymentRequiredError) as exc:
        client.chat.send(model="m/x", messages=MSG)
    assert exc.value.status_code == 402
    assert exc.value.body.error.metadata["reason"] == "insufficient_balance"


def test_rate_limit_maps_to_error_class(server):
    server.on("POST", "/v1/chat/completions", {"error": {"code": 429, "message": "slow down"}}, status=429)
    client = ZvenoAI(api_key="k", base_url=server.url, max_retries=0)
    with pytest.raises(TooManyRequestsError):
        client.chat.send(model="m/x", messages=MSG)


async def test_async_key(server):
    server.on("GET", "/v1/key", KEY)
    client = AsyncZvenoAI(api_key="k", base_url=server.url)
    assert (await client.key.get()).data.usage == 150.5
