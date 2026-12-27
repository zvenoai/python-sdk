"""Проверяется mypy в CI, не запускается: словари и объекты в аргументах, типы групп методов."""

from pathlib import Path

from zvenoai import ChatMessage, ProviderPreferences, ZvenoAI

client = ZvenoAI()
first = client.chat.send(
    model="m",
    messages=[ChatMessage(role="user", content="x")],
    provider=ProviderPreferences(zdr=True),
)
answer = first.choices[0].message
client.chat.send(
    model="m",
    messages=[{"role": "user", "content": "x"}, answer, {"role": "user", "content": [{"type": "text", "text": "y"}]}],
    tools=[{"type": "function", "function": {"name": "f", "parameters": {"type": "object"}}}],
    provider={"zdr": True, "sort": "price", "max_price": {"prompt": 0.5, "completion": 2.0}},
)
client.messages.send(
    model="m",
    max_tokens=1,
    messages=[{"role": "user", "content": "x"}],
    tools=[{"name": "web_search", "type": "web_search_20250305", "max_uses": 2}],
)
client.responses.send(model="m", input="x", truncation="auto", text={"format": {"type": "json_object"}})
client.files.upload(file=Path("a.pdf"))
client.chat.send(model="m", messages=[{"role": 1}])  # type: ignore[list-item]
