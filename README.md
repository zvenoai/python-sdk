# ZvenoAI SDK для Python

[English](https://github.com/zvenoai/python-sdk/blob/main/README.en.md) · [Справочник методов](https://github.com/zvenoai/python-sdk/blob/main/REFERENCE.md)

Официальный SDK [ZvenoAI](https://zveno.ai): сотни моделей (Claude, GPT, Gemini, DeepSeek, Qwen и другие) через один ключ, оплата в рублях. Типизированный клиент для всех публичных методов API: чат, Responses, Anthropic Messages, эмбеддинги, изображения, видео, распознавание речи, файлы, модерация, каталог моделей с ценами в рублях, баланс, расход ключа и стоимость каждой генерации.

SDK генерируется из OpenAPI-спецификации ZvenoAI, поэтому типы запросов и ответов совпадают с API.

## Установка

```bash
pip install zvenoai
```

Нужен Python 3.10+. Ключ создаётся в [кабинете](https://zveno.ai/api-keys):

```bash
export ZVENOAI_API_KEY="sk-..."
```

## Быстрый старт

```python
from zvenoai import ZvenoAI

client = ZvenoAI()  # ключ из ZVENOAI_API_KEY или ZvenoAI(api_key="sk-...")

completion = client.chat.send(
    model="anthropic/claude-sonnet-4.6",
    messages=[{"role": "user", "content": "Привет! Расскажи о себе в двух предложениях."}],
)
print(completion.choices[0].message.content)
```

Модель всегда указывается как `vendor/model`. Список моделей — `client.models.list()` или [каталог на сайте](https://zveno.ai/models).

### Стриминг

```python
for chunk in client.chat.send_stream(
    model="deepseek/deepseek-v4.1-flash",
    messages=[{"role": "user", "content": "Напиши хайку про Москву"}],
):
    if chunk.error:
        raise RuntimeError(f"stream failed: {chunk.error.message}")
    if chunk.choices:
        print(chunk.choices[0].delta.content or "", end="", flush=True)
```

Если ошибка случится посреди потока, HTTP-статус уже 200: она придёт последним чанком с `finish_reason="error"` и полем `chunk.error`. Проверяйте его, иначе оборванный ответ выглядит как успешный.

Так же работают `client.responses.send()` и `client.responses.send_stream()`.

### Асинхронный клиент

```python
import asyncio
from zvenoai import AsyncZvenoAI

async def main() -> None:
    client = AsyncZvenoAI()
    completion = await client.chat.send(
        model="anthropic/claude-sonnet-4.6",
        messages=[{"role": "user", "content": "Привет!"}],
    )
    print(completion.choices[0].message.content)

asyncio.run(main())
```

## Выбор провайдера

Одну модель обычно обслуживают несколько провайдеров с разной ценой, скоростью и политикой хранения данных. По умолчанию ZvenoAI выбирает маршрут сам и при сбое переключается на запасной. Управлять выбором можно в запросе:

```python
completion = client.chat.send(
    model="anthropic/claude-sonnet-4.6",
    models=["openai/gpt-5.3-codex"],  # запасные модели по порядку
    messages=[{"role": "user", "content": "..."}],
    provider={
        "zdr": True,          # только провайдеры, не сохраняющие запросы
        "sort": "price",      # сначала самый дешёвый
        "max_price": {"prompt": 0.5, "completion": 2.0},  # ₽ за 1000 токенов
    },
)
```

| Ключ | Что делает |
|---|---|
| `order` | Порядок перебора провайдеров. Предпочтение: остальные остаются запасными |
| `only` / `ignore` | Использовать только перечисленных / не использовать перечисленных |
| `allow_fallbacks` | `False` — только первый подходящий маршрут, без запасных |
| `sort` | `price`, `throughput` или `latency`. Суффиксы модели `:floor` и `:nitro` — то же для `price` и `throughput` |
| `max_price` | Потолок цены в рублях за 1000 токенов (`prompt`, `completion`) |
| `zdr` | Только провайдеры, не сохраняющие данные запроса |
| `data_collection` | `deny` — только провайдеры, не использующие данные для обучения |
| `require_parameters` | Только провайдеры, поддерживающие все параметры запроса |
| `quantizations` | Допустимые квантования, например `["fp16", "fp8"]` |

Невыполнимое ограничение отклоняет запрос с ошибкой 400, а не подбирает замену молча. Провайдеры модели и их цены:

```python
result = client.models.list_providers(vendor="anthropic", model="claude-sonnet-4.6")
for p in result.providers:
    print(p.provider, p.price_in_per1k, p.price_out_per1k, p.data_retention_policy)
```

## Стоимость, баланс и расход

```python
generation = client.generations.get(id=completion.id).data
print(generation.total_cost, generation.currency, generation.provider)  # "1.2345" RUB ...

key = client.key.get().data
print(key.balance, key.usage_monthly, key.limit_remaining)  # рубли; limit_remaining None — лимита нет

print(client.credits.get().data.balance)
for row in client.activity.get().data:  # расход по дням и моделям за 30 дней
    print(row.date, row.model, row.cost, row.requests)
```

Денежные поля приходят так, как их отдаёт API: decimal-строки (`"15.50"`) у генераций, кредитов, активности и цен моделей, числа у ключа. Для расчётов используйте `decimal.Decimal(value)`.

## Каталог моделей

```python
models = client.models.list(search="claude", model_type="chat", sort_by="price", per_page=20)
for m in models.data:
    print(m.id, m.context_length, m.price_in_per1k, m.price_out_per1k)  # ₽ за 1000 токенов
```

`model_type`: `chat`, `audio_transcription`, `image_generation`, `video_generation`, `embeddings`; без него возвращаются чат и распознавание речи.

## Другие методы

| Метод | Что делает |
|---|---|
| `client.responses.send()` | Responses API |
| `client.messages.send()`, `send_stream()` | Anthropic Messages API, обычный ответ и поток событий |
| `client.embeddings.generate()` | Эмбеддинги |
| `client.rerank.rerank()` | Переранжирование документов по запросу. Пока недоступно: API отвечает 501 |
| `client.images.generate()`, `generate_stream()` | Генерация изображений, обычный ответ и поток с промежуточными картинками |
| `client.videos.create()`, `get()`, `get_content()` | Генерация видео |
| `client.audio.transcribe()` | Распознавание речи |
| `client.files.upload()`, `list()`, `get()`, `get_content()`, `delete()` | Файлы |
| `client.containers.create()`, `list()`, `get()`, `delete()`, `client.containers.files.*` | Контейнеры для инструментов: создание, файлы, перенос результата в Files API |
| `client.moderations.create()` | Модерация |

Все параметры и типы — в [справочнике](https://github.com/zvenoai/python-sdk/blob/main/REFERENCE.md).

## Ошибки

Ответ API с кодом 4xx или 5xx поднимает исключение своего класса: `BadRequestError`, `UnauthorizedError`, `PaymentRequiredError` (не хватает денег на балансе или в лимите ключа), `TooManyRequestsError` и другие из `zvenoai.errors`. У всех есть `status_code`, `headers` и `body`.

```python
from zvenoai.core.api_error import ApiError
from zvenoai.errors import PaymentRequiredError

try:
    client.chat.send(model="anthropic/claude-sonnet-4.6", messages=[{"role": "user", "content": "..."}])
except PaymentRequiredError:
    print("Пополните баланс: https://zveno.ai/balance")
except ApiError as e:
    print(e.status_code, e.body)
```

## Настройки

```python
client = ZvenoAI(
    api_key="sk-...",   # по умолчанию ZVENOAI_API_KEY
    timeout=600,        # секунды, по умолчанию 600
    max_retries=2,      # повторы при 408, 429 и 5xx
)
```

В каждый метод можно передать `request_options={"timeout_in_seconds": 30, "max_retries": 5, "additional_headers": {...}}`. Свой `httpx.Client` — параметр `httpx_client`. Сырой ответ с заголовками — `client.chat.with_raw_response.send(...)`.

Повтор создания видео не приводит ко второй оплате: SDK отправляет `videos.create` с заголовком `Idempotency-Key`, и повтор вернёт первую задачу. Свой ключ можно передать в запросе.

## Известные ограничения

- `rerank` пока недоступен: API отвечает 501. Метод останется в SDK и заработает без обновления, когда его включат.
- `audio.transcribe` разбирает только JSON-ответ: используйте `response_format="json"` или `"verbose_json"`. Форматы `text`, `srt` и `vtt` придут в SDK позже.

## Версии

SDK следует [semver](https://semver.org/lang/ru/). Пока версия `0.x`, минорный выпуск может менять публичный интерфейс; изменения описаны в [CHANGELOG](https://github.com/zvenoai/python-sdk/blob/main/CHANGELOG.md).

## Документация и поддержка

- Документация API: https://zveno.ai/docs
- Каталог моделей и цены: https://zveno.ai/models
- Поддержка: support@zveno.ai

## Лицензия

Apache-2.0
