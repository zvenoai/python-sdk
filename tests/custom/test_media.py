"""Распознавание речи и генерация картинок."""

from __future__ import annotations

from email import message_from_bytes

import pytest

from zvenoai import AsyncZvenoAI, ZvenoAI

from .conftest import SSE

TRANSCRIPT = {"text": "привет", "usage": {"type": "duration", "seconds": 2.5}}
SPEECH = {
    "file": ("a.wav", b"RIFF", "audio/wav"),
    "model": "openai/whisper-1",
    "timestamp_granularities": ["word", "segment"],
    "known_speaker_names": ["Anna", "Boris"],
}


@pytest.fixture
def client(server):
    return ZvenoAI(api_key="k", base_url=server.url, max_retries=0)


def check_lists(server) -> None:
    request = server.last
    head = f"Content-Type: {request['headers']['content-type']}\r\n\r\n".encode()
    parts = message_from_bytes(head + request["raw"]).get_payload()
    fields = [(p.get_param("name", header="content-disposition"), p.get_payload()) for p in parts]
    assert [f for f in fields if f[0].endswith("[]")] == [
        ("timestamp_granularities[]", "word"),
        ("timestamp_granularities[]", "segment"),
        ("known_speaker_names[]", "Anna"),
        ("known_speaker_names[]", "Boris"),
    ]


def test_transcription_lists_use_names_the_api_reads(server, client):
    server.on("POST", "/v1/audio/transcriptions", TRANSCRIPT)
    out = client.audio.transcribe(**SPEECH)
    assert out.usage.seconds == 2.5
    check_lists(server)


async def test_async_transcription_lists_use_names_the_api_reads(server):
    server.on("POST", "/v1/audio/transcriptions", TRANSCRIPT)
    await AsyncZvenoAI(api_key="k", base_url=server.url, max_retries=0).audio.transcribe(**SPEECH)
    check_lists(server)


def test_image_stream_yields_partial_finished_and_error(server, client):
    events = [
        {"partial_image_index": 0, "b64_json": "QQ=="},
        {"b64_json": "QUI=", "created": 1766000000, "media_type": "image/png"},
        {"message": "provider error"},
    ]
    server.on("POST", "/v1/images", SSE(events))
    partial, finished, failed = client.images.generate_stream(model="openai/gpt-image-1", prompt="cat")
    assert (partial.partial_image_index, partial.b64json) == (0, "QQ==")
    assert (finished.created, finished.b64json) == (1766000000, "QUI=")
    assert failed.message == "provider error"
    assert server.last["json"]["stream"] is True
