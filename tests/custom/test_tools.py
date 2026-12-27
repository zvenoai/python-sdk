"""Диалог с инструментами в Messages и Responses."""

from __future__ import annotations

import pytest

from zvenoai import ZvenoAI

from .conftest import SSE


@pytest.fixture
def client(server):
    return ZvenoAI(api_key="k", base_url=server.url, max_retries=0)


def test_messages_return_signed_thinking_and_accept_server_tool(server, client):
    content = [
        {"type": "thinking", "thinking": "нужна погода", "signature": "c2ln"},
        {"type": "tool_use", "id": "t1", "name": "weather", "input": {"city": "Москва"}},
    ]
    server.on("POST", "/v1/messages", {
        "id": "m", "type": "message", "role": "assistant", "content": content, "model": "x",
        "stop_reason": "tool_use", "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1},
    })
    tools = [
        {"name": "weather", "input_schema": {"type": "object"}},
        {"name": "web_search", "type": "web_search_20250305", "max_uses": 2, "allowed_domains": ["meteoinfo.ru"]},
    ]
    question = {"role": "user", "content": "Погода?"}
    options = {
        "model": "anthropic/claude-sonnet-4.6", "max_tokens": 2048, "tools": tools,
        "fallbacks": [{"model": "anthropic/claude-haiku-4.5"}], "provider": {"zdr": True},
    }
    first = client.messages.send(messages=[question], **options)
    assert first.content[0].signature == "c2ln"

    result = {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": "дождь"}]}
    client.messages.send(messages=[question, {"role": "assistant", "content": first.content}, result], **options)
    sent = server.last["json"]
    assert sent["messages"] == [question, {"role": "assistant", "content": content}, result]
    assert sent["tools"] == tools
    assert (sent["fallbacks"], sent["provider"]) == (options["fallbacks"], options["provider"])


def test_responses_events_carry_item_id_and_encrypted_reasoning(server, client):
    events = [
        {"type": "response.output_item.done", "sequence_number": 1, "output_index": 0,
         "item": {"type": "reasoning", "id": "rs_1", "summary": [], "encrypted_content": "ZW5j"}},
        {"type": "response.function_call_arguments.done", "sequence_number": 2, "output_index": 1,
         "item_id": "fc_1", "arguments": '{"city":"Москва"}'},
        {"type": "response.refusal.done", "sequence_number": 3, "output_index": 2, "content_index": 0,
         "item_id": "msg_1", "refusal": "не могу"},
        {"type": "error", "code": "server_error", "message": "сбой"},
    ]
    server.on("POST", "/v1/responses", SSE(events))
    got = list(client.responses.send_stream(
        model="openai/gpt-5.5", input="Погода?", truncation="auto", include=["reasoning.encrypted_content"],
    ))
    assert got[0].item.encrypted_content == "ZW5j"
    assert (got[1].item_id, got[1].arguments) == ("fc_1", '{"city":"Москва"}')
    assert (got[2].refusal, got[3].message) == ("не могу", "сбой")
    assert server.last["json"]["truncation"] == "auto"
