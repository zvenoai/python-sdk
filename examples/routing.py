"""Провайдеры модели и выбор провайдера: без хранения данных, сначала дешёвые, с потолком цены."""

from zvenoai import ZvenoAI

client = ZvenoAI()

for p in client.models.list_providers(vendor="anthropic", model="claude-sonnet-4.6").providers:
    print(f"{p.provider:30} вход {p.price_in_per1k} ₽  выход {p.price_out_per1k} ₽ за 1000 токенов")

completion = client.chat.send(
    model="anthropic/claude-sonnet-4.6",
    messages=[{"role": "user", "content": "Одной фразой: зачем нужен ZDR?"}],
    provider={"zdr": True, "sort": "price", "max_price": {"prompt": 1.0, "completion": 5.0}},
)
print(completion.choices[0].message.content)
