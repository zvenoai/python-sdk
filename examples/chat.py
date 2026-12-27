"""Чат, стриминг и стоимость генерации. Запуск: ZVENOAI_API_KEY=... python examples/chat.py"""

from zvenoai import ZvenoAI

client = ZvenoAI()

completion = client.chat.send(
    model="anthropic/claude-sonnet-4.6",
    messages=[{"role": "user", "content": "Привет! Расскажи о себе в двух предложениях."}],
)
print(completion.choices[0].message.content)

generation = client.generations.get(id=completion.id).data
print(f"Стоимость: {generation.total_cost} {generation.currency}, провайдер: {generation.provider}")

for chunk in client.chat.send_stream(
    model="deepseek/deepseek-v4.1-flash",
    messages=[{"role": "user", "content": "Напиши хайку про Москву"}],
):
    if chunk.error:
        raise RuntimeError(f"Поток оборвался: {chunk.error.message}")
    if chunk.choices:
        print(chunk.choices[0].delta.content or "", end="", flush=True)
print()
