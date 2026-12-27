# Reference
## Activity
<details><summary><code>client.activity.<a href="src/zvenoai/activity/client.py">get</a>(...) -> V1ActivityResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает активность пользователя, сгруппированную по дате и модели,
за последние 30 завершённых UTC-дней.

Поддерживает фильтрацию по конкретной дате.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.activity.get()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**date:** `typing.Optional[str]` — Фильтр по дате (YYYY-MM-DD). Если не указан — последние 30 дней.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Audio
<details><summary><code>client.audio.<a href="src/zvenoai/audio/client.py">transcribe</a>(...) -> AudioTranscriptionResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Транскрибирует аудиофайл в текст.
Совместим с OpenAI Audio Transcriptions API — можно использовать любой OpenAI SDK,
указав `base_url: "https://api.zveno.ai/v1"`.

Ограничение на размер файла: **25 MB**.

Поддерживаемые форматы входного аудио: `mp3`, `mp4`, `mpeg`, `mpga`, `m4a`, `wav`, `webm`.

Формат ответа (`response_format`) зависит от модели и подключения.
При прямом подключении:
- `openai/whisper-1` — `json`, `text`, `srt`, `verbose_json`, `vtt`
- `openai/gpt-4o-transcribe`, `openai/gpt-4o-mini-transcribe` — `json`, `text`
- `openai/gpt-4o-transcribe-diarize` — `json`, `text`, `diarized_json` (с сегментами по говорящим)

Для остальных подключений доступны только `json` и `text`. Неподдерживаемый формат возвращает 400 с `error.metadata.reason = response_format_unsupported` до обращения к поставщику.

Референсные аудио-сэмплы говорящих (`known_speaker_references`) передаются как data URLs
и принимают те же форматы, что и входной файл.

Модель указывается в формате `vendor/model` (например, `openai/whisper-1`).

Аутентификация: `Authorization: Bearer <api-key>`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.audio.transcribe(
    file="example_file",
    model="model",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**file:** `core.File` — Аудио файл (max 25MB, форматы: mp3, mp4, mpeg, mpga, m4a, wav, webm)
    
</dd>
</dl>

<dl>
<dd>

**model:** `str` — Модель для транскрипции (например, openai/gpt-4o-transcribe)
    
</dd>
</dl>

<dl>
<dd>

**language:** `typing.Optional[str]` — Язык аудио (ISO 639-1)
    
</dd>
</dl>

<dl>
<dd>

**prompt:** `typing.Optional[str]` — Подсказка для направления транскрипции
    
</dd>
</dl>

<dl>
<dd>

**response_format:** `typing.Optional[str]` 

Формат ответа. Набор допустимых значений зависит от модели:
- `openai/whisper-1` — `json`, `text`, `srt`, `verbose_json`, `vtt`
- `openai/gpt-4o-transcribe`, `openai/gpt-4o-mini-transcribe` — `json`, `text`
- `openai/gpt-4o-transcribe-diarize` — `json`, `text`, `diarized_json`
    
</dd>
</dl>

<dl>
<dd>

**temperature:** `typing.Optional[str]` — Температура сэмплирования (0-1)
    
</dd>
</dl>

<dl>
<dd>

**chunking_strategy:** `typing.Optional[str]` — Стратегия разбиения на части (auto или JSON объект)
    
</dd>
</dl>

<dl>
<dd>

**timestamp_granularities_array:** `typing.Optional[typing.List[str]]` — Гранулярность временных меток: segment, word
    
</dd>
</dl>

<dl>
<dd>

**include_array:** `typing.Optional[typing.List[str]]` — Дополнительные данные в ответе, например logprobs
    
</dd>
</dl>

<dl>
<dd>

**known_speaker_names_array:** `typing.Optional[typing.List[str]]` — Известные имена говорящих (для диаризации)
    
</dd>
</dl>

<dl>
<dd>

**known_speaker_references_array:** `typing.Optional[typing.List[str]]` — Аудио-сэмплы говорящих как data URL, в том же порядке, что known_speaker_names
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Chat
<details><summary><code>client.chat.<a href="src/zvenoai/chat/client.py">send_stream</a>(...) -> typing.Iterator[bytes]</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Создает chat completion запрос к LLM-модели.
Совместим с OpenAI Chat Completions API — можно использовать любой OpenAI SDK,
указав `base_url: "https://api.zveno.ai/v1"`.

Поддерживает:
- Обычный и streaming (`stream: true`) режимы
- Function calling / tool use
- Vision (изображения в сообщениях)
- Structured output (JSON schema, grammar)
- Reasoning (extended thinking)
- Мульти-модельный fallback (`models: [...]`)
- Настройки выбора провайдера (`provider`)

Модель указывается в формате `vendor/model` (например, `openai/gpt-4o`, `anthropic/claude-sonnet-4-20250514`).

Аутентификация: `Authorization: Bearer <api-key>`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.chat.send_stream()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**stream:** `typing.Literal` — Включить streaming режим; маршрутизатор поддерживает аудиовывод только при stream: true
    
</dd>
</dl>

<dl>
<dd>

**audio:** `typing.Optional[AudioConfig]` — Настройки аудиовывода при modalities, включающем "audio"; маршрутизатор требует stream: true
    
</dd>
</dl>

<dl>
<dd>

**frequency_penalty:** `typing.Optional[float]` — Штраф за частоту токенов (-2.0 до 2.0)
    
</dd>
</dl>

<dl>
<dd>

**image_config:** `typing.Optional[ImageConfig]` — Настройки генерации изображений
    
</dd>
</dl>

<dl>
<dd>

**include_reasoning:** `typing.Optional[bool]` — Legacy параметр для включения reasoning в ответ
    
</dd>
</dl>

<dl>
<dd>

**logit_bias:** `typing.Optional[typing.Dict[str, float]]` — Смещение для определенных токенов
    
</dd>
</dl>

<dl>
<dd>

**logprobs:** `typing.Optional[bool]` — Включить логарифмические вероятности
    
</dd>
</dl>

<dl>
<dd>

**max_completion_tokens:** `typing.Optional[int]` — Максимальное количество токенов для completion
    
</dd>
</dl>

<dl>
<dd>

**max_tokens:** `typing.Optional[int]` — Максимальное количество токенов для генерации
    
</dd>
</dl>

<dl>
<dd>

**messages:** `typing.Optional[typing.List[ChatMessage]]` — Список сообщений в чате
    
</dd>
</dl>

<dl>
<dd>

**metadata:** `typing.Optional[typing.Dict[str, str]]` — Метаданные для прикрепления к запросу
    
</dd>
</dl>

<dl>
<dd>

**modalities:** `typing.Optional[typing.List[str]]` — Модальности вывода ("text", "image", "audio"); для аудиовывода требуется stream: true
    
</dd>
</dl>

<dl>
<dd>

**n:** `typing.Optional[int]` — Количество вариантов/изображений для генерации
    
</dd>
</dl>

<dl>
<dd>

**input_references:** `typing.Optional[typing.List[typing.Dict[str, typing.Any]]]` — Reference images for image-to-image generation. Preserved as a bag compatible with the router.
    
</dd>
</dl>

<dl>
<dd>

**model:** `typing.Optional[str]` — ID модели для использования. Суффиксы :floor/:nitro задают provider.sort «price»/«throughput»; явный provider.sort в теле запроса имеет приоритет.
    
</dd>
</dl>

<dl>
<dd>

**models:** `typing.Optional[typing.List[str]]` — Список моделей для fallback (в порядке приоритета)
    
</dd>
</dl>

<dl>
<dd>

**presence_penalty:** `typing.Optional[float]` — Штраф за присутствие токенов (-2.0 до 2.0)
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[ProviderPreferences]` — Настройки выбора провайдера
    
</dd>
</dl>

<dl>
<dd>

**reasoning:** `typing.Optional[ReasoningConfig]` — Настройки reasoning режима
    
</dd>
</dl>

<dl>
<dd>

**reasoning_effort:** `typing.Optional[SendChatStreamRequestReasoningEffort]` — Уровень reasoning в формате OpenAI; альтернатива reasoning.effort. Маршрутизатор нормализует оба параметра.
    
</dd>
</dl>

<dl>
<dd>

**response_format:** `typing.Optional[ResponseFormat]` — Формат ответа (JSON schema, grammar)
    
</dd>
</dl>

<dl>
<dd>

**seed:** `typing.Optional[int]` — Seed для детерминированной генерации
    
</dd>
</dl>

<dl>
<dd>

**stop:** `typing.Optional[typing.List[str]]` — Последовательности остановки генерации
    
</dd>
</dl>

<dl>
<dd>

**stream_options:** `typing.Optional[StreamOptions]` — Опции для streaming режима
    
</dd>
</dl>

<dl>
<dd>

**debug:** `typing.Optional[ChatDebugOptions]` — Router debug options. Only honored for Chat Completions with stream=true.
    
</dd>
</dl>

<dl>
<dd>

**temperature:** `typing.Optional[float]` — Температура сэмплирования (0-2)
    
</dd>
</dl>

<dl>
<dd>

**tool_choice:** `typing.Optional[typing.Any]` — Настройки выбора инструментов
    
</dd>
</dl>

<dl>
<dd>

**tools:** `typing.Optional[typing.List[ChatTool]]` — Список доступных инструментов (функций)
    
</dd>
</dl>

<dl>
<dd>

**top_logprobs:** `typing.Optional[int]` — Количество топ вероятностей (0-5)
    
</dd>
</dl>

<dl>
<dd>

**top_p:** `typing.Optional[float]` — Nucleus sampling параметр (0-1)
    
</dd>
</dl>

<dl>
<dd>

**user:** `typing.Optional[str]` — Уникальный идентификатор пользователя
    
</dd>
</dl>

<dl>
<dd>

**verbosity:** `typing.Optional[str]` — Уровень детализации ответа (low/medium/high/max)
    
</dd>
</dl>

<dl>
<dd>

**plugins:** `typing.Optional[typing.Any]` — Плагины (например, web search: [{"id": "web"}])
    
</dd>
</dl>

<dl>
<dd>

**session_id:** `typing.Optional[str]` — Сквозной идентификатор сессии клиента (пробрасывается в маршрутизатор без преобразования)
    
</dd>
</dl>

<dl>
<dd>

**cache_control:** `typing.Optional[AnthropicCacheControl]` 

Автоматический кэш промпта (Claude): поставщик ставит точку кэша на последний кэшируемый блок
и сдвигает её по мере роста диалога. Можно сочетать с точками в частях сообщений,
всего не больше четырёх. У ключа с prompt_cache_enabled ставится сервером,
если в запросе нет ни одной пометки кэша.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.chat.<a href="src/zvenoai/chat/client.py">send</a>(...) -> ChatCompletionResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Создает chat completion запрос к LLM-модели.
Совместим с OpenAI Chat Completions API — можно использовать любой OpenAI SDK,
указав `base_url: "https://api.zveno.ai/v1"`.

Поддерживает:
- Обычный и streaming (`stream: true`) режимы
- Function calling / tool use
- Vision (изображения в сообщениях)
- Structured output (JSON schema, grammar)
- Reasoning (extended thinking)
- Мульти-модельный fallback (`models: [...]`)
- Настройки выбора провайдера (`provider`)

Модель указывается в формате `vendor/model` (например, `openai/gpt-4o`, `anthropic/claude-sonnet-4-20250514`).

Аутентификация: `Authorization: Bearer <api-key>`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.chat.send_stream()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**stream:** `typing.Literal` — Включить streaming режим; маршрутизатор поддерживает аудиовывод только при stream: true
    
</dd>
</dl>

<dl>
<dd>

**audio:** `typing.Optional[AudioConfig]` — Настройки аудиовывода при modalities, включающем "audio"; маршрутизатор требует stream: true
    
</dd>
</dl>

<dl>
<dd>

**frequency_penalty:** `typing.Optional[float]` — Штраф за частоту токенов (-2.0 до 2.0)
    
</dd>
</dl>

<dl>
<dd>

**image_config:** `typing.Optional[ImageConfig]` — Настройки генерации изображений
    
</dd>
</dl>

<dl>
<dd>

**include_reasoning:** `typing.Optional[bool]` — Legacy параметр для включения reasoning в ответ
    
</dd>
</dl>

<dl>
<dd>

**logit_bias:** `typing.Optional[typing.Dict[str, float]]` — Смещение для определенных токенов
    
</dd>
</dl>

<dl>
<dd>

**logprobs:** `typing.Optional[bool]` — Включить логарифмические вероятности
    
</dd>
</dl>

<dl>
<dd>

**max_completion_tokens:** `typing.Optional[int]` — Максимальное количество токенов для completion
    
</dd>
</dl>

<dl>
<dd>

**max_tokens:** `typing.Optional[int]` — Максимальное количество токенов для генерации
    
</dd>
</dl>

<dl>
<dd>

**messages:** `typing.Optional[typing.List[ChatMessage]]` — Список сообщений в чате
    
</dd>
</dl>

<dl>
<dd>

**metadata:** `typing.Optional[typing.Dict[str, str]]` — Метаданные для прикрепления к запросу
    
</dd>
</dl>

<dl>
<dd>

**modalities:** `typing.Optional[typing.List[str]]` — Модальности вывода ("text", "image", "audio"); для аудиовывода требуется stream: true
    
</dd>
</dl>

<dl>
<dd>

**n:** `typing.Optional[int]` — Количество вариантов/изображений для генерации
    
</dd>
</dl>

<dl>
<dd>

**input_references:** `typing.Optional[typing.List[typing.Dict[str, typing.Any]]]` — Reference images for image-to-image generation. Preserved as a bag compatible with the router.
    
</dd>
</dl>

<dl>
<dd>

**model:** `typing.Optional[str]` — ID модели для использования. Суффиксы :floor/:nitro задают provider.sort «price»/«throughput»; явный provider.sort в теле запроса имеет приоритет.
    
</dd>
</dl>

<dl>
<dd>

**models:** `typing.Optional[typing.List[str]]` — Список моделей для fallback (в порядке приоритета)
    
</dd>
</dl>

<dl>
<dd>

**presence_penalty:** `typing.Optional[float]` — Штраф за присутствие токенов (-2.0 до 2.0)
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[ProviderPreferences]` — Настройки выбора провайдера
    
</dd>
</dl>

<dl>
<dd>

**reasoning:** `typing.Optional[ReasoningConfig]` — Настройки reasoning режима
    
</dd>
</dl>

<dl>
<dd>

**reasoning_effort:** `typing.Optional[SendChatRequestReasoningEffort]` — Уровень reasoning в формате OpenAI; альтернатива reasoning.effort. Маршрутизатор нормализует оба параметра.
    
</dd>
</dl>

<dl>
<dd>

**response_format:** `typing.Optional[ResponseFormat]` — Формат ответа (JSON schema, grammar)
    
</dd>
</dl>

<dl>
<dd>

**seed:** `typing.Optional[int]` — Seed для детерминированной генерации
    
</dd>
</dl>

<dl>
<dd>

**stop:** `typing.Optional[typing.List[str]]` — Последовательности остановки генерации
    
</dd>
</dl>

<dl>
<dd>

**stream_options:** `typing.Optional[StreamOptions]` — Опции для streaming режима
    
</dd>
</dl>

<dl>
<dd>

**debug:** `typing.Optional[ChatDebugOptions]` — Router debug options. Only honored for Chat Completions with stream=true.
    
</dd>
</dl>

<dl>
<dd>

**temperature:** `typing.Optional[float]` — Температура сэмплирования (0-2)
    
</dd>
</dl>

<dl>
<dd>

**tool_choice:** `typing.Optional[typing.Any]` — Настройки выбора инструментов
    
</dd>
</dl>

<dl>
<dd>

**tools:** `typing.Optional[typing.List[ChatTool]]` — Список доступных инструментов (функций)
    
</dd>
</dl>

<dl>
<dd>

**top_logprobs:** `typing.Optional[int]` — Количество топ вероятностей (0-5)
    
</dd>
</dl>

<dl>
<dd>

**top_p:** `typing.Optional[float]` — Nucleus sampling параметр (0-1)
    
</dd>
</dl>

<dl>
<dd>

**user:** `typing.Optional[str]` — Уникальный идентификатор пользователя
    
</dd>
</dl>

<dl>
<dd>

**verbosity:** `typing.Optional[str]` — Уровень детализации ответа (low/medium/high/max)
    
</dd>
</dl>

<dl>
<dd>

**plugins:** `typing.Optional[typing.Any]` — Плагины (например, web search: [{"id": "web"}])
    
</dd>
</dl>

<dl>
<dd>

**session_id:** `typing.Optional[str]` — Сквозной идентификатор сессии клиента (пробрасывается в маршрутизатор без преобразования)
    
</dd>
</dl>

<dl>
<dd>

**cache_control:** `typing.Optional[AnthropicCacheControl]` 

Автоматический кэш промпта (Claude): поставщик ставит точку кэша на последний кэшируемый блок
и сдвигает её по мере роста диалога. Можно сочетать с точками в частях сообщений,
всего не больше четырёх. У ключа с prompt_cache_enabled ставится сервером,
если в запросе нет ни одной пометки кэша.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Containers
<details><summary><code>client.containers.<a href="src/zvenoai/containers/client.py">list</a>(...) -> ContainerList</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает контейнеры учётной записи, созданные через `POST /v1/containers`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.containers.list()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Размер страницы, 1–100, по умолчанию 20
    
</dd>
</dl>

<dl>
<dd>

**after:** `typing.Optional[str]` — Курсор: `last_id` предыдущей страницы
    
</dd>
</dl>

<dl>
<dd>

**order:** `typing.Optional[ListContainersRequestOrder]` — Порядок по времени создания: `desc` (по умолчанию) или `asc`
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.containers.<a href="src/zvenoai/containers/client.py">create</a>(...) -> Container</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Создаёт контейнер.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.containers.create(
    name="name",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**name:** `str` — Название контейнера, до 256 символов
    
</dd>
</dl>

<dl>
<dd>

**file_ids:** `typing.Optional[typing.List[str]]` 

Свои файлы Files API (`file_…`), до 20. Они появятся в домашнем каталоге
контейнера при первом запросе с ним
    
</dd>
</dl>

<dl>
<dd>

**expires_after:** `typing.Optional[ContainerExpiresAfter]` — Принимается для совместимости: поставщик усыпляет контейнер после 5 минут простоя
    
</dd>
</dl>

<dl>
<dd>

**memory_limit:** `typing.Optional[str]` — Принимается и сохраняется для совместимости, на песочницу не влияет
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.containers.<a href="src/zvenoai/containers/client.py">get</a>(...) -> Container</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает контейнер.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.containers.get(
    container_id="container_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**container_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.containers.<a href="src/zvenoai/containers/client.py">delete</a>(...) -> ContainerDeleted</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Удаляет контейнер: дальше он и его файлы недоступны клиенту (404 в ручках
контейнера и в `/v1/responses`). Песочницу поставщик удаляет сам, через
30 дней после последнего использования.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.containers.delete(
    container_id="container_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**container_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Credits
<details><summary><code>client.credits.<a href="src/zvenoai/credits/client.py">get</a>() -> CreditsResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает информацию о кредитах пользователя:
общую сумму зачислений, общую сумму списаний и текущий баланс.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.credits.get()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Embeddings
<details><summary><code>client.embeddings.<a href="src/zvenoai/embeddings/client.py">generate</a>(...) -> EmbeddingsResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Генерирует векторные представления (embeddings) для текста.
Совместим с OpenAI Embeddings API — можно использовать любой OpenAI SDK,
указав `base_url: "https://api.zveno.ai/v1"`.

Поддерживает:
- Единичный и batch input (строка или массив строк)
- Выбор формата (float, base64)
- Настройки выбора провайдера (`provider`)

Модель указывается в формате `vendor/model` (например, `openai/text-embedding-3-small`).

Аутентификация: `Authorization: Bearer <api-key>`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.embeddings.generate(
    model="model",
    input={"key": "value"},
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**model:** `str` — ID модели (например, openai/text-embedding-3-small)
    
</dd>
</dl>

<dl>
<dd>

**input:** `typing.Any` 
    
</dd>
</dl>

<dl>
<dd>

**encoding_format:** `typing.Optional[str]` — Формат кодирования: float (по умолчанию) или base64
    
</dd>
</dl>

<dl>
<dd>

**user:** `typing.Optional[str]` — Уникальный идентификатор пользователя
    
</dd>
</dl>

<dl>
<dd>

**dimensions:** `typing.Optional[int]` — Количество измерений для embeddings
    
</dd>
</dl>

<dl>
<dd>

**input_type:** `typing.Optional[str]` — Тип входных данных (search_query, search_document, classification, clustering)
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[EmbeddingsProviderPreferences]` — Настройки выбора провайдера
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.embeddings.<a href="src/zvenoai/embeddings/client.py">list_models</a>(...) -> EmbeddingsModelsListResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает список доступных embedding моделей с информацией
о размерности, ценах и поддерживаемых возможностях.

Авторизация не требуется.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.embeddings.list_models()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**search:** `typing.Optional[str]` — Поиск по названию, вендору или описанию
    
</dd>
</dl>

<dl>
<dd>

**model_type:** `typing.Optional[str]` — Фильтр по типу модели
    
</dd>
</dl>

<dl>
<dd>

**sort_by:** `typing.Optional[str]` — Поле сортировки; popularity — по умолчанию, по убыванию (desc). rank устарел и будет удалён в 4.0.0.
    
</dd>
</dl>

<dl>
<dd>

**sort_order:** `typing.Optional[str]` — Направление сортировки (asc, desc); для popularity по умолчанию desc.
    
</dd>
</dl>

<dl>
<dd>

**page:** `typing.Optional[int]` — Номер страницы
    
</dd>
</dl>

<dl>
<dd>

**per_page:** `typing.Optional[int]` — Количество на странице (max 100)
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Files
<details><summary><code>client.files.<a href="src/zvenoai/files/client.py">list</a>(...) -> ListFilesResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает файлы аккаунта от новых к старым.

Курсор — идентификатор последнего файла предыдущей страницы. Его принимают
равнозначные параметры `after` (OpenAI SDK), `after_id` и `page` (Anthropic SDK);
разные значения в одном запросе дают 400. `before_id` и `order=asc` не
поддерживаются (400).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.files.list()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Размер страницы, 1–1000. По умолчанию 20 в формате Anthropic и 1000 в формате OpenAI
    
</dd>
</dl>

<dl>
<dd>

**after:** `typing.Optional[str]` — Курсор OpenAI SDK
    
</dd>
</dl>

<dl>
<dd>

**after_id:** `typing.Optional[str]` — Курсор Anthropic SDK
    
</dd>
</dl>

<dl>
<dd>

**page:** `typing.Optional[str]` — Курсор Anthropic SDK из `next_page`
    
</dd>
</dl>

<dl>
<dd>

**anthropic_version:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.files.<a href="src/zvenoai/files/client.py">upload</a>(...) -> UploadFilesResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Загружает файл. Тело передаётся потоком, файл появляется в списке только после
успешного ответа.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.files.upload(
    file="example_file",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**file:** `core.File` 

Файл до 100 МиБ (104 857 600 байт). Типы: PDF; изображения JPEG, PNG, GIF, WebP;
документы DOCX, XLSX, PPTX; аудио MP3, WAV, FLAC, OGG; текст в UTF-8 (обычный
текст, CSV, JSON, NDJSON, Markdown). Тип определяется по содержимому, а не по
имени файла или заявленному типу; только вид текста (CSV, JSON, NDJSON, Markdown)
берётся из расширения имени: `.csv`, `.json`, `.ndjson`/`.jsonl`, `.md`/`.markdown`
    
</dd>
</dl>

<dl>
<dd>

**anthropic_version:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**purpose:** `typing.Optional[str]` — Параметр OpenAI SDK. Принимается с любым значением и не сохраняется
    
</dd>
</dl>

<dl>
<dd>

**expires_after_anchor:** `typing.Optional[UploadFilesRequestExpiresAfterAnchor]` — Точка отсчёта срока хранения: только `created_at`. Передаётся вместе с `expires_after[seconds]`
    
</dd>
</dl>

<dl>
<dd>

**expires_after_seconds:** `typing.Optional[int]` — Срок хранения в секундах от загрузки: от 3600 (1 час) до 2592000 (30 дней)
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.files.<a href="src/zvenoai/files/client.py">get</a>(...) -> GetFilesResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает метаданные файла.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.files.get(
    file_id="file_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**file_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**anthropic_version:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.files.<a href="src/zvenoai/files/client.py">delete</a>(...) -> DeleteFilesResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Удаляет файл у поставщика и из списка аккаунта. Запросы со ссылкой на удалённый
файл получают 404.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.files.delete(
    file_id="file_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**file_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**anthropic_version:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.files.<a href="src/zvenoai/files/client.py">get_content</a>(...) -> typing.Iterator[bytes]</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает содержимое файла потоком. Скачать можно только файл, созданный
сервисом; загруженный клиентом файл получает 400.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.files.get_content(
    file_id="file_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**file_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**anthropic_version:** `typing.Optional[str]` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Generations
<details><summary><code>client.generations.<a href="src/zvenoai/generations/client.py">get</a>(...) -> GenerationResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает метаданные конкретной генерации (API-запроса):
модель, провайдер, токены, стоимость, задержку и статус.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.generations.get(
    id="id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**id:** `str` — Идентификатор генерации (usage ID)
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Images
<details><summary><code>client.images.<a href="src/zvenoai/images/client.py">generate_stream</a>(...) -> typing.Iterator[bytes]</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Синхронно генерирует изображения. stream=true отдаёт SSE image_generation.* events на том же route.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.images.generate_stream(
    model="model",
    prompt="prompt",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**model:** `str` — Slug модели в формате vendor/model (например, openai/gpt-image-1).
    
</dd>
</dl>

<dl>
<dd>

**prompt:** `str` — Текстовое описание изображения.
    
</dd>
</dl>

<dl>
<dd>

**stream:** `typing.Literal` — true → SSE stream image_generation.* events.
    
</dd>
</dl>

<dl>
<dd>

**n:** `typing.Optional[int]` — Количество изображений. gpt-image/Seedream: 1-10; Gemini image: 1.
    
</dd>
</dl>

<dl>
<dd>

**seed:** `typing.Optional[int]` — Seed для детерминированной генерации, если поддерживается моделью.
    
</dd>
</dl>

<dl>
<dd>

**size:** `typing.Optional[str]` 

Размер «ШxВ» в пикселях, например 1024x640, 1024x1024, 1024x1536, 1536x1024.
Допустимые размеры определяет image_parameters.size модели: exact — размер в подтверждённых границах, enum — значение из списка.
Специальные литералы вроде "auto" допустимы только при наличии в values.
Для моделей с exact/enum size сочетание size с resolution или aspect_ratio даёт 400.
Некоторые модели округляют размер до ближайшего поддерживаемого; учитывайте image_parameters выбранной модели и транспорта.
    
</dd>
</dl>

<dl>
<dd>

**aspect_ratio:** `typing.Optional[str]` 

Соотношение сторон, например 1:1, 16:9, 9:16, 21:9; допустимые значения — в image_parameters.aspect_ratio модели.
Для моделей с exact/enum size нельзя сочетать с size: такой запрос даёт 400.
    
</dd>
</dl>

<dl>
<dd>

**resolution:** `typing.Optional[str]` 

Уровень разрешения, например 1K, 2K, 4K, только если он перечислен в image_parameters.resolution модели.
Для моделей с exact/enum size нельзя сочетать с size: такой запрос даёт 400.
    
</dd>
</dl>

<dl>
<dd>

**quality:** `typing.Optional[ImageQuality]` — Качество рендера.
    
</dd>
</dl>

<dl>
<dd>

**background:** `typing.Optional[ImageBackground]` — Фон изображения.
    
</dd>
</dl>

<dl>
<dd>

**output_format:** `typing.Optional[ImageOutputFormat]` — Формат результата.
    
</dd>
</dl>

<dl>
<dd>

**output_compression:** `typing.Optional[int]` — Уровень сжатия для lossy форматов (0-100).
    
</dd>
</dl>

<dl>
<dd>

**moderation:** `typing.Optional[ImageModeration]` — Уровень модерации.
    
</dd>
</dl>

<dl>
<dd>

**input_references:** `typing.Optional[typing.List[ImageInputReference]]` — Reference images: URL/data URL string или объект {url}.
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[ProviderPreferences]` — Provider preferences for routing, including provider.options passthrough.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.images.<a href="src/zvenoai/images/client.py">generate</a>(...) -> ImageGenerationResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Синхронно генерирует изображения. stream=true отдаёт SSE image_generation.* events на том же route.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.images.generate_stream(
    model="model",
    prompt="prompt",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**model:** `str` — Slug модели в формате vendor/model (например, openai/gpt-image-1).
    
</dd>
</dl>

<dl>
<dd>

**prompt:** `str` — Текстовое описание изображения.
    
</dd>
</dl>

<dl>
<dd>

**stream:** `typing.Literal` — true → SSE stream image_generation.* events.
    
</dd>
</dl>

<dl>
<dd>

**n:** `typing.Optional[int]` — Количество изображений. gpt-image/Seedream: 1-10; Gemini image: 1.
    
</dd>
</dl>

<dl>
<dd>

**seed:** `typing.Optional[int]` — Seed для детерминированной генерации, если поддерживается моделью.
    
</dd>
</dl>

<dl>
<dd>

**size:** `typing.Optional[str]` 

Размер «ШxВ» в пикселях, например 1024x640, 1024x1024, 1024x1536, 1536x1024.
Допустимые размеры определяет image_parameters.size модели: exact — размер в подтверждённых границах, enum — значение из списка.
Специальные литералы вроде "auto" допустимы только при наличии в values.
Для моделей с exact/enum size сочетание size с resolution или aspect_ratio даёт 400.
Некоторые модели округляют размер до ближайшего поддерживаемого; учитывайте image_parameters выбранной модели и транспорта.
    
</dd>
</dl>

<dl>
<dd>

**aspect_ratio:** `typing.Optional[str]` 

Соотношение сторон, например 1:1, 16:9, 9:16, 21:9; допустимые значения — в image_parameters.aspect_ratio модели.
Для моделей с exact/enum size нельзя сочетать с size: такой запрос даёт 400.
    
</dd>
</dl>

<dl>
<dd>

**resolution:** `typing.Optional[str]` 

Уровень разрешения, например 1K, 2K, 4K, только если он перечислен в image_parameters.resolution модели.
Для моделей с exact/enum size нельзя сочетать с size: такой запрос даёт 400.
    
</dd>
</dl>

<dl>
<dd>

**quality:** `typing.Optional[ImageQuality]` — Качество рендера.
    
</dd>
</dl>

<dl>
<dd>

**background:** `typing.Optional[ImageBackground]` — Фон изображения.
    
</dd>
</dl>

<dl>
<dd>

**output_format:** `typing.Optional[ImageOutputFormat]` — Формат результата.
    
</dd>
</dl>

<dl>
<dd>

**output_compression:** `typing.Optional[int]` — Уровень сжатия для lossy форматов (0-100).
    
</dd>
</dl>

<dl>
<dd>

**moderation:** `typing.Optional[ImageModeration]` — Уровень модерации.
    
</dd>
</dl>

<dl>
<dd>

**input_references:** `typing.Optional[typing.List[ImageInputReference]]` — Reference images: URL/data URL string или объект {url}.
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[ProviderPreferences]` — Provider preferences for routing, including provider.options passthrough.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.images.<a href="src/zvenoai/images/client.py">create_generation</a>(...) -> ImageGenerationResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Тот же запрос, что `POST /v1/images`, по пути OpenAI Images API: сюда шлёт
`client.images.generate()` из OpenAI SDK при `base_url: "https://api.zveno.ai/v1"`.
Тело, ответы и списание совпадают с `POST /v1/images`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.images.create_generation(
    model="model",
    prompt="prompt",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**model:** `str` — Slug модели в формате vendor/model (например, openai/gpt-image-1).
    
</dd>
</dl>

<dl>
<dd>

**prompt:** `str` — Текстовое описание изображения.
    
</dd>
</dl>

<dl>
<dd>

**n:** `typing.Optional[int]` — Количество изображений. gpt-image/Seedream: 1-10; Gemini image: 1.
    
</dd>
</dl>

<dl>
<dd>

**seed:** `typing.Optional[int]` — Seed для детерминированной генерации, если поддерживается моделью.
    
</dd>
</dl>

<dl>
<dd>

**size:** `typing.Optional[str]` 

Размер «ШxВ» в пикселях, например 1024x640, 1024x1024, 1024x1536, 1536x1024.
Допустимые размеры определяет image_parameters.size модели: exact — размер в подтверждённых границах, enum — значение из списка.
Специальные литералы вроде "auto" допустимы только при наличии в values.
Для моделей с exact/enum size сочетание size с resolution или aspect_ratio даёт 400.
Некоторые модели округляют размер до ближайшего поддерживаемого; учитывайте image_parameters выбранной модели и транспорта.
    
</dd>
</dl>

<dl>
<dd>

**aspect_ratio:** `typing.Optional[str]` 

Соотношение сторон, например 1:1, 16:9, 9:16, 21:9; допустимые значения — в image_parameters.aspect_ratio модели.
Для моделей с exact/enum size нельзя сочетать с size: такой запрос даёт 400.
    
</dd>
</dl>

<dl>
<dd>

**resolution:** `typing.Optional[str]` 

Уровень разрешения, например 1K, 2K, 4K, только если он перечислен в image_parameters.resolution модели.
Для моделей с exact/enum size нельзя сочетать с size: такой запрос даёт 400.
    
</dd>
</dl>

<dl>
<dd>

**quality:** `typing.Optional[ImageQuality]` — Качество рендера.
    
</dd>
</dl>

<dl>
<dd>

**background:** `typing.Optional[ImageBackground]` — Фон изображения.
    
</dd>
</dl>

<dl>
<dd>

**output_format:** `typing.Optional[ImageOutputFormat]` — Формат результата.
    
</dd>
</dl>

<dl>
<dd>

**output_compression:** `typing.Optional[int]` — Уровень сжатия для lossy форматов (0-100).
    
</dd>
</dl>

<dl>
<dd>

**moderation:** `typing.Optional[ImageModeration]` — Уровень модерации.
    
</dd>
</dl>

<dl>
<dd>

**input_references:** `typing.Optional[typing.List[ImageInputReference]]` — Reference images: URL/data URL string или объект {url}.
    
</dd>
</dl>

<dl>
<dd>

**stream:** `typing.Optional[bool]` — true → SSE stream image_generation.* events.
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[ProviderPreferences]` — Provider preferences for routing, including provider.options passthrough.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Key
<details><summary><code>client.key.<a href="src/zvenoai/key/client.py">get</a>() -> KeyResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает лимит, расход текущего API-ключа и баланс аккаунта.
Все денежные суммы — числа JSON в рублях, currency = RUB.
Дневные, недельные и месячные окна расхода считаются по Москве (Europe/Moscow).
Без лимита limit и limit_remaining равны null.
Доступен при исчерпанном бюджете ключа.

Аутентификация: Authorization: Bearer <api-key>.
При входе по JWT возвращает 401, error.metadata.reason = api_key_required.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.key.get()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Messages
<details><summary><code>client.messages.<a href="src/zvenoai/messages/client.py">send_stream</a>(...) -> typing.Iterator[bytes]</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Создает запрос к LLM-модели через Anthropic Messages API.
Совместим с Anthropic SDK и Claude Code — можно использовать любой Anthropic SDK,
указав `base_url: "https://api.zveno.ai"`.

Поддерживает:
- Обычный и streaming (`stream: true`) режимы
- Tool use (function calling)
- Vision (изображения в сообщениях)
- Extended thinking
- Prompt caching (`cache_control`)
- Computer use tools
- Автоматический failover между провайдерами

Модель указывается в формате `vendor/model` (например, `anthropic/claude-sonnet-4-20250514`).

Аутентификация: `Authorization: Bearer <api-key>` или `x-api-key: <api-key>`.
Заголовок `x-api-key` автоматически нормализуется для совместимости
с Claude Code и Anthropic SDK.

Тело запроса проксируется к провайдеру без конвертации формата,
единственное преобразование — замена поля `model` на provider-specific ID.
При включённой Маске дополнительно выполняются преобразования,
описанные в поле maska_enabled ключа API.

Ошибки возвращаются в формате Anthropic:
`{"type": "error", "error": {"type": "<error_type>", "message": "<message>"}}`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.messages.send_stream(
    model="model",
    messages=[],
    max_tokens=1,
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**model:** `str` — ID модели (например, "anthropic/claude-sonnet-4-20250514"). Суффиксы :floor/:nitro задают provider.sort «price»/«throughput»; явный provider.sort в теле запроса имеет приоритет.
    
</dd>
</dl>

<dl>
<dd>

**messages:** `typing.List[AnthropicMessage]` — Список сообщений
    
</dd>
</dl>

<dl>
<dd>

**max_tokens:** `int` — Максимальное количество выходных токенов
    
</dd>
</dl>

<dl>
<dd>

**stream:** `typing.Literal` — Включить streaming
    
</dd>
</dl>

<dl>
<dd>

**system:** `typing.Optional[typing.Any]` — Системный промпт — строка или массив AnthropicSystemBlock
    
</dd>
</dl>

<dl>
<dd>

**temperature:** `typing.Optional[float]` — Температура (0-1)
    
</dd>
</dl>

<dl>
<dd>

**top_p:** `typing.Optional[float]` — Top-p sampling (0-1)
    
</dd>
</dl>

<dl>
<dd>

**top_k:** `typing.Optional[int]` — Top-k sampling
    
</dd>
</dl>

<dl>
<dd>

**stop_sequences:** `typing.Optional[typing.List[str]]` — Последовательности остановки
    
</dd>
</dl>

<dl>
<dd>

**tools:** `typing.Optional[typing.List[AnthropicTool]]` — Инструменты
    
</dd>
</dl>

<dl>
<dd>

**tool_choice:** `typing.Optional[AnthropicToolChoice]` — Настройки выбора инструмента
    
</dd>
</dl>

<dl>
<dd>

**metadata:** `typing.Optional[AnthropicRequestMetadata]` — Метаданные запроса
    
</dd>
</dl>

<dl>
<dd>

**thinking:** `typing.Optional[AnthropicThinkingConfig]` — Настройки extended thinking
    
</dd>
</dl>

<dl>
<dd>

**cache_control:** `typing.Optional[AnthropicCacheControl]` 
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[ProviderPreferences]` 
    
</dd>
</dl>

<dl>
<dd>

**models:** `typing.Optional[typing.List[str]]` — Запасные модели по порядку. Вместе с fallbacks не больше трёх
    
</dd>
</dl>

<dl>
<dd>

**fallbacks:** `typing.Optional[typing.List[AnthropicFallback]]` — Запасные модели в формате Anthropic. Вместе с models не больше трёх
    
</dd>
</dl>

<dl>
<dd>

**plugins:** `typing.Optional[typing.Any]` — Плагины, например веб-поиск
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.messages.<a href="src/zvenoai/messages/client.py">send</a>(...) -> AnthropicMessagesResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Создает запрос к LLM-модели через Anthropic Messages API.
Совместим с Anthropic SDK и Claude Code — можно использовать любой Anthropic SDK,
указав `base_url: "https://api.zveno.ai"`.

Поддерживает:
- Обычный и streaming (`stream: true`) режимы
- Tool use (function calling)
- Vision (изображения в сообщениях)
- Extended thinking
- Prompt caching (`cache_control`)
- Computer use tools
- Автоматический failover между провайдерами

Модель указывается в формате `vendor/model` (например, `anthropic/claude-sonnet-4-20250514`).

Аутентификация: `Authorization: Bearer <api-key>` или `x-api-key: <api-key>`.
Заголовок `x-api-key` автоматически нормализуется для совместимости
с Claude Code и Anthropic SDK.

Тело запроса проксируется к провайдеру без конвертации формата,
единственное преобразование — замена поля `model` на provider-specific ID.
При включённой Маске дополнительно выполняются преобразования,
описанные в поле maska_enabled ключа API.

Ошибки возвращаются в формате Anthropic:
`{"type": "error", "error": {"type": "<error_type>", "message": "<message>"}}`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.messages.send_stream(
    model="model",
    messages=[],
    max_tokens=1,
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**model:** `str` — ID модели (например, "anthropic/claude-sonnet-4-20250514"). Суффиксы :floor/:nitro задают provider.sort «price»/«throughput»; явный provider.sort в теле запроса имеет приоритет.
    
</dd>
</dl>

<dl>
<dd>

**messages:** `typing.List[AnthropicMessage]` — Список сообщений
    
</dd>
</dl>

<dl>
<dd>

**max_tokens:** `int` — Максимальное количество выходных токенов
    
</dd>
</dl>

<dl>
<dd>

**stream:** `typing.Literal` — Включить streaming
    
</dd>
</dl>

<dl>
<dd>

**system:** `typing.Optional[typing.Any]` — Системный промпт — строка или массив AnthropicSystemBlock
    
</dd>
</dl>

<dl>
<dd>

**temperature:** `typing.Optional[float]` — Температура (0-1)
    
</dd>
</dl>

<dl>
<dd>

**top_p:** `typing.Optional[float]` — Top-p sampling (0-1)
    
</dd>
</dl>

<dl>
<dd>

**top_k:** `typing.Optional[int]` — Top-k sampling
    
</dd>
</dl>

<dl>
<dd>

**stop_sequences:** `typing.Optional[typing.List[str]]` — Последовательности остановки
    
</dd>
</dl>

<dl>
<dd>

**tools:** `typing.Optional[typing.List[AnthropicTool]]` — Инструменты
    
</dd>
</dl>

<dl>
<dd>

**tool_choice:** `typing.Optional[AnthropicToolChoice]` — Настройки выбора инструмента
    
</dd>
</dl>

<dl>
<dd>

**metadata:** `typing.Optional[AnthropicRequestMetadata]` — Метаданные запроса
    
</dd>
</dl>

<dl>
<dd>

**thinking:** `typing.Optional[AnthropicThinkingConfig]` — Настройки extended thinking
    
</dd>
</dl>

<dl>
<dd>

**cache_control:** `typing.Optional[AnthropicCacheControl]` 
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[ProviderPreferences]` 
    
</dd>
</dl>

<dl>
<dd>

**models:** `typing.Optional[typing.List[str]]` — Запасные модели по порядку. Вместе с fallbacks не больше трёх
    
</dd>
</dl>

<dl>
<dd>

**fallbacks:** `typing.Optional[typing.List[AnthropicFallback]]` — Запасные модели в формате Anthropic. Вместе с models не больше трёх
    
</dd>
</dl>

<dl>
<dd>

**plugins:** `typing.Optional[typing.Any]` — Плагины, например веб-поиск
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Models
<details><summary><code>client.models.<a href="src/zvenoai/models/client.py">list</a>(...) -> ModelsListResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает список доступных LLM-моделей в формате, совместимом с OpenAI Models API.
Авторизация не требуется.

Поддерживает:
- Поиск по названию, вендору и описанию (`search`)
- Фильтрацию по типу модели (`model_type`: chat, audio_transcription, video_generation, image_generation, embeddings)
- Фильтрацию по выходным модальностям (`output_modality`: text, image, audio, embeddings, video)
- Гибкую сортировку (по цене, контексту, рейтингу и др.)
- Пагинацию

Каждая модель содержит информацию о вендоре, контекстном окне,
поддерживаемых модальностях, ценах и возможностях (tool use, vision, streaming и др.).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.models.list()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**search:** `typing.Optional[str]` — Поиск по названию, вендору или описанию
    
</dd>
</dl>

<dl>
<dd>

**model_type:** `typing.Optional[str]` 

Фильтр по типу модели (chat, audio_transcription, video_generation, image_generation, embeddings); другое значение — 400.
Без фильтра возвращаются только chat и audio_transcription.
Модели embeddings отдаются только по model_type=embeddings; тот же список — в GET /v1/embeddings/models.
    
</dd>
</dl>

<dl>
<dd>

**output_modality:** `typing.Optional[typing.Union[str, typing.Sequence[str]]]` 

Фильтр по выходным модальностям (text, image, audio, embeddings, video), значения через запятую; неизвестное значение — 400.
Подходит модель, у которой есть хотя бы одна из перечисленных модальностей.
Модели с неизвестными модальностями фильтр не возвращает.
    
</dd>
</dl>

<dl>
<dd>

**sort_by:** `typing.Optional[str]` — Поле для сортировки (name, display_name, vendor, context_length, price, avg_price, created_at, input_price, output_price, rank, popularity). popularity — по умолчанию, по убыванию (desc). rank устарел и будет удалён в 4.0.0.
    
</dd>
</dl>

<dl>
<dd>

**sort_order:** `typing.Optional[str]` — Направление сортировки (asc, desc); для popularity по умолчанию desc.
    
</dd>
</dl>

<dl>
<dd>

**page:** `typing.Optional[int]` — Номер страницы
    
</dd>
</dl>

<dl>
<dd>

**per_page:** `typing.Optional[int]` — Количество на странице (max 100)
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.models.<a href="src/zvenoai/models/client.py">list_providers</a>(...) -> ModelProvidersResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает список провайдеров для конкретной модели с информацией
о ценах, поддерживаемых возможностях (streaming, tool use) и статусе.

Путь: `/v1/models/{vendor}/{model}/providers`
(например, `/v1/models/anthropic/claude-sonnet-4-20250514/providers`).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.models.list_providers(
    vendor="vendor",
    model="model",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**vendor:** `str` — Вендор модели (например, "openai", "anthropic", "google")
    
</dd>
</dl>

<dl>
<dd>

**model:** `str` — Название модели (например, "gpt-4o", "claude-sonnet-4-20250514")
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Moderations
<details><summary><code>client.moderations.<a href="src/zvenoai/moderations/client.py">create</a>(...) -> ModerationResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Модерация контента
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.moderations.create(
    input={"key": "value"},
    model="model",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**input:** `typing.Any` 
    
</dd>
</dl>

<dl>
<dd>

**model:** `str` — ID модели модерации
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Rerank
<details><summary><code>client.rerank.<a href="src/zvenoai/rerank/client.py">rerank</a>(...) -> RerankResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Ранжирует документы по релевантности поисковому запросу.
Принимает строки или объекты с текстом и/или изображением.
Результаты отсортированы по убыванию релевантности.
usage.cost — фактически списанная сумма в рублях.

Ошибки 400: error.metadata.reason = empty_documents при пустом списке;
top_n_out_of_range, если top_n меньше 1 или больше количества документов.

Аутентификация: Authorization: Bearer <api-key>.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.rerank.rerank(
    model="model",
    query="query",
    documents=[
        "documents"
    ],
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**model:** `str` — ID модели в формате vendor/model.
    
</dd>
</dl>

<dl>
<dd>

**query:** `str` — Поисковый запрос.
    
</dd>
</dl>

<dl>
<dd>

**documents:** `typing.List[RerankRequestDocumentsItem]` — Непустой список строк или документов с текстом и/или изображением.
    
</dd>
</dl>

<dl>
<dd>

**top_n:** `typing.Optional[int]` — Число результатов: от 1 до количества входных документов включительно.
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[ProviderPreferences]` — Настройки выбора провайдера.
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Responses
<details><summary><code>client.responses.<a href="src/zvenoai/responses/client.py">send_stream</a>(...) -> typing.Iterator[bytes]</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Создает response запрос к LLM-модели через OpenAI Responses API.
Совместим с OpenAI Responses API — можно использовать любой OpenAI SDK,
указав `base_url: "https://api.zveno.ai/v1"`.

Поддерживает:
- Текстовый, массивный и multi-turn input
- Обычный и streaming (`stream: true`) режимы
- Function calling / tool use
- Structured output (JSON schema)
- Reasoning (extended thinking)
- Мульти-модельный fallback (`models: [...]`)
- Настройки выбора провайдера (`provider`)

Запросы без состояния: ответы и диалоги не хранятся. Многоходовой диалог передаётся целиком в `input`.
400 до списания: `previous_response_id` (непустой), элементы `item_reference`, `store: true`,
`background: true`, `conversation`, `stream_options`, `prompt`.

Инструменты: `function`, `custom`, `namespace` (только с функциями внутри) и `web_search`.
Другие типы, в том числе внутри `namespace` и в `tool_choice`, дают 400 до списания.
В массивах `file_ids` допускаются только свои файлы (`file_…`), чужой или неизвестный id — 404.

Модель указывается в формате `vendor/model` (например, `openai/gpt-4o`, `anthropic/claude-sonnet-4-20250514`).

Аутентификация: `Authorization: Bearer <api-key>`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.responses.send_stream()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**stream:** `typing.Literal` — Включить streaming режим
    
</dd>
</dl>

<dl>
<dd>

**model:** `typing.Optional[str]` — ID модели (например, "openai/gpt-4o"). Суффиксы :floor/:nitro задают provider.sort «price»/«throughput»; явный provider.sort в теле запроса имеет приоритет.
    
</dd>
</dl>

<dl>
<dd>

**input:** `typing.Optional[typing.Any]` — Строка, массив input items или null
    
</dd>
</dl>

<dl>
<dd>

**instructions:** `typing.Optional[str]` — Системные инструкции
    
</dd>
</dl>

<dl>
<dd>

**max_output_tokens:** `typing.Optional[int]` — Лимит выходных токенов
    
</dd>
</dl>

<dl>
<dd>

**temperature:** `typing.Optional[float]` — Температура (0-2)
    
</dd>
</dl>

<dl>
<dd>

**top_p:** `typing.Optional[float]` — Nucleus sampling (0-1)
    
</dd>
</dl>

<dl>
<dd>

**tools:** `typing.Optional[typing.Any]` — Инструменты (tools)
    
</dd>
</dl>

<dl>
<dd>

**tool_choice:** `typing.Optional[typing.Any]` — Выбор инструмента ("auto", "required", "none" или объект)
    
</dd>
</dl>

<dl>
<dd>

**text:** `typing.Optional[ResponsesTextConfig]` — Конфигурация текстового ответа (structured output)
    
</dd>
</dl>

<dl>
<dd>

**reasoning:** `typing.Optional[ResponsesReasoningConfig]` — Настройки reasoning
    
</dd>
</dl>

<dl>
<dd>

**metadata:** `typing.Optional[typing.Dict[str, str]]` — Метаданные запроса
    
</dd>
</dl>

<dl>
<dd>

**store:** `typing.Optional[bool]` — Ответы не хранятся: допустимо только false, true даёт 400
    
</dd>
</dl>

<dl>
<dd>

**include:** `typing.Optional[typing.List[str]]` — Дополнительные поля ответа (usage, reasoning.encrypted_content, etc.)
    
</dd>
</dl>

<dl>
<dd>

**previous_response_id:** `typing.Optional[str]` — Не поддерживается: запросы без состояния, передавайте весь диалог в input. Непустое значение даёт 400
    
</dd>
</dl>

<dl>
<dd>

**truncation:** `typing.Optional[SendResponsesStreamRequestTruncation]` — Обрезка длинного контекста — "auto" или "disabled"
    
</dd>
</dl>

<dl>
<dd>

**user:** `typing.Optional[str]` — Идентификатор пользователя
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[ProviderPreferences]` — Настройки выбора провайдера
    
</dd>
</dl>

<dl>
<dd>

**models:** `typing.Optional[typing.List[str]]` — Модели для fallback (в порядке приоритета)
    
</dd>
</dl>

<dl>
<dd>

**verbosity:** `typing.Optional[str]` — Уровень детализации ответа
    
</dd>
</dl>

<dl>
<dd>

**plugins:** `typing.Optional[typing.Any]` — Плагины (например, web search: [{"id": "web"}])
    
</dd>
</dl>

<dl>
<dd>

**cache_control:** `typing.Optional[AnthropicCacheControl]` 

Автоматический кэш промпта (Claude): поставщик ставит точку кэша на последний кэшируемый блок.
Явная точка в элементе input — prompt_cache_breakpoint: true у части input_text (срок 5 минут).
У ключа с prompt_cache_enabled ставится сервером, если в запросе нет ни одной пометки кэша.
    
</dd>
</dl>

<dl>
<dd>

**parallel_tool_calls:** `typing.Optional[bool]` — Разрешить модели несколько вызовов функций за ход
    
</dd>
</dl>

<dl>
<dd>

**prompt_cache_key:** `typing.Optional[str]` 

Ключ кэша промпта. Это же id сессии песочницы: запросы с одним ключом попадают в один контейнер учётной записи.
Другие учётные записи этот контейнер не видят, даже назвав тот же ключ
    
</dd>
</dl>

<dl>
<dd>

**session_id:** `typing.Optional[str]` 

Id сессии: держит запросы на одном провайдере ради кэша и задаёт контейнер песочницы (как prompt_cache_key).
Заголовок x-session-id равносилен полю; поле важнее заголовка
    
</dd>
</dl>

<dl>
<dd>

**prompt_cache_options:** `typing.Optional[typing.Dict[str, typing.Any]]` — Настройки кэша промпта поставщика, передаются как есть
    
</dd>
</dl>

<dl>
<dd>

**safety_identifier:** `typing.Optional[str]` — Стабильный идентификатор конечного пользователя клиента для политик безопасности провайдера
    
</dd>
</dl>

<dl>
<dd>

**max_tool_calls:** `typing.Optional[int]` — Предел шагов встроенных инструментов за ответ
    
</dd>
</dl>

<dl>
<dd>

**stop_server_tools_when:** `typing.Optional[typing.Any]` — Условие остановки встроенных инструментов, передаётся как есть
    
</dd>
</dl>

<dl>
<dd>

**top_logprobs:** `typing.Optional[int]` — Сколько альтернатив токена вернуть в logprobs (0–20)
    
</dd>
</dl>

<dl>
<dd>

**context_management:** `typing.Optional[typing.Any]` — Управление контекстом (компакция), передаётся как есть; работает у моделей, которые это поддерживают
    
</dd>
</dl>

<dl>
<dd>

**modalities:** `typing.Optional[typing.List[str]]` — Модальности ответа, например ["text", "image"]
    
</dd>
</dl>

<dl>
<dd>

**image_config:** `typing.Optional[typing.Dict[str, typing.Any]]` — Параметры генерации изображения у моделей с выводом картинок, передаются как есть
    
</dd>
</dl>

<dl>
<dd>

**top_k:** `typing.Optional[int]` — Top-k sampling
    
</dd>
</dl>

<dl>
<dd>

**frequency_penalty:** `typing.Optional[float]` — Штраф за частоту токенов
    
</dd>
</dl>

<dl>
<dd>

**presence_penalty:** `typing.Optional[float]` — Штраф за присутствие токенов
    
</dd>
</dl>

<dl>
<dd>

**stop:** `typing.Optional[SendResponsesStreamRequestStop]` — Стоп-последовательности: строка или массив строк
    
</dd>
</dl>

<dl>
<dd>

**background:** `typing.Optional[bool]` — Не поддерживается: фонового режима нет. true даёт 400
    
</dd>
</dl>

<dl>
<dd>

**conversation:** `typing.Optional[typing.Any]` — Не поддерживается: диалоги не хранятся. Любое значение, кроме null, даёт 400
    
</dd>
</dl>

<dl>
<dd>

**stream_options:** `typing.Optional[typing.Any]` — Не поддерживается: любое значение, кроме null, даёт 400
    
</dd>
</dl>

<dl>
<dd>

**prompt:** `typing.Optional[typing.Any]` — Не поддерживается: сохранённых шаблонов промптов нет. Любое значение, кроме null, даёт 400
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.responses.<a href="src/zvenoai/responses/client.py">send</a>(...) -> ResponsesResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Создает response запрос к LLM-модели через OpenAI Responses API.
Совместим с OpenAI Responses API — можно использовать любой OpenAI SDK,
указав `base_url: "https://api.zveno.ai/v1"`.

Поддерживает:
- Текстовый, массивный и multi-turn input
- Обычный и streaming (`stream: true`) режимы
- Function calling / tool use
- Structured output (JSON schema)
- Reasoning (extended thinking)
- Мульти-модельный fallback (`models: [...]`)
- Настройки выбора провайдера (`provider`)

Запросы без состояния: ответы и диалоги не хранятся. Многоходовой диалог передаётся целиком в `input`.
400 до списания: `previous_response_id` (непустой), элементы `item_reference`, `store: true`,
`background: true`, `conversation`, `stream_options`, `prompt`.

Инструменты: `function`, `custom`, `namespace` (только с функциями внутри) и `web_search`.
Другие типы, в том числе внутри `namespace` и в `tool_choice`, дают 400 до списания.
В массивах `file_ids` допускаются только свои файлы (`file_…`), чужой или неизвестный id — 404.

Модель указывается в формате `vendor/model` (например, `openai/gpt-4o`, `anthropic/claude-sonnet-4-20250514`).

Аутентификация: `Authorization: Bearer <api-key>`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.responses.send_stream()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**stream:** `typing.Literal` — Включить streaming режим
    
</dd>
</dl>

<dl>
<dd>

**model:** `typing.Optional[str]` — ID модели (например, "openai/gpt-4o"). Суффиксы :floor/:nitro задают provider.sort «price»/«throughput»; явный provider.sort в теле запроса имеет приоритет.
    
</dd>
</dl>

<dl>
<dd>

**input:** `typing.Optional[typing.Any]` — Строка, массив input items или null
    
</dd>
</dl>

<dl>
<dd>

**instructions:** `typing.Optional[str]` — Системные инструкции
    
</dd>
</dl>

<dl>
<dd>

**max_output_tokens:** `typing.Optional[int]` — Лимит выходных токенов
    
</dd>
</dl>

<dl>
<dd>

**temperature:** `typing.Optional[float]` — Температура (0-2)
    
</dd>
</dl>

<dl>
<dd>

**top_p:** `typing.Optional[float]` — Nucleus sampling (0-1)
    
</dd>
</dl>

<dl>
<dd>

**tools:** `typing.Optional[typing.Any]` — Инструменты (tools)
    
</dd>
</dl>

<dl>
<dd>

**tool_choice:** `typing.Optional[typing.Any]` — Выбор инструмента ("auto", "required", "none" или объект)
    
</dd>
</dl>

<dl>
<dd>

**text:** `typing.Optional[ResponsesTextConfig]` — Конфигурация текстового ответа (structured output)
    
</dd>
</dl>

<dl>
<dd>

**reasoning:** `typing.Optional[ResponsesReasoningConfig]` — Настройки reasoning
    
</dd>
</dl>

<dl>
<dd>

**metadata:** `typing.Optional[typing.Dict[str, str]]` — Метаданные запроса
    
</dd>
</dl>

<dl>
<dd>

**store:** `typing.Optional[bool]` — Ответы не хранятся: допустимо только false, true даёт 400
    
</dd>
</dl>

<dl>
<dd>

**include:** `typing.Optional[typing.List[str]]` — Дополнительные поля ответа (usage, reasoning.encrypted_content, etc.)
    
</dd>
</dl>

<dl>
<dd>

**previous_response_id:** `typing.Optional[str]` — Не поддерживается: запросы без состояния, передавайте весь диалог в input. Непустое значение даёт 400
    
</dd>
</dl>

<dl>
<dd>

**truncation:** `typing.Optional[SendResponsesRequestTruncation]` — Обрезка длинного контекста — "auto" или "disabled"
    
</dd>
</dl>

<dl>
<dd>

**user:** `typing.Optional[str]` — Идентификатор пользователя
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[ProviderPreferences]` — Настройки выбора провайдера
    
</dd>
</dl>

<dl>
<dd>

**models:** `typing.Optional[typing.List[str]]` — Модели для fallback (в порядке приоритета)
    
</dd>
</dl>

<dl>
<dd>

**verbosity:** `typing.Optional[str]` — Уровень детализации ответа
    
</dd>
</dl>

<dl>
<dd>

**plugins:** `typing.Optional[typing.Any]` — Плагины (например, web search: [{"id": "web"}])
    
</dd>
</dl>

<dl>
<dd>

**cache_control:** `typing.Optional[AnthropicCacheControl]` 

Автоматический кэш промпта (Claude): поставщик ставит точку кэша на последний кэшируемый блок.
Явная точка в элементе input — prompt_cache_breakpoint: true у части input_text (срок 5 минут).
У ключа с prompt_cache_enabled ставится сервером, если в запросе нет ни одной пометки кэша.
    
</dd>
</dl>

<dl>
<dd>

**parallel_tool_calls:** `typing.Optional[bool]` — Разрешить модели несколько вызовов функций за ход
    
</dd>
</dl>

<dl>
<dd>

**prompt_cache_key:** `typing.Optional[str]` 

Ключ кэша промпта. Это же id сессии песочницы: запросы с одним ключом попадают в один контейнер учётной записи.
Другие учётные записи этот контейнер не видят, даже назвав тот же ключ
    
</dd>
</dl>

<dl>
<dd>

**session_id:** `typing.Optional[str]` 

Id сессии: держит запросы на одном провайдере ради кэша и задаёт контейнер песочницы (как prompt_cache_key).
Заголовок x-session-id равносилен полю; поле важнее заголовка
    
</dd>
</dl>

<dl>
<dd>

**prompt_cache_options:** `typing.Optional[typing.Dict[str, typing.Any]]` — Настройки кэша промпта поставщика, передаются как есть
    
</dd>
</dl>

<dl>
<dd>

**safety_identifier:** `typing.Optional[str]` — Стабильный идентификатор конечного пользователя клиента для политик безопасности провайдера
    
</dd>
</dl>

<dl>
<dd>

**max_tool_calls:** `typing.Optional[int]` — Предел шагов встроенных инструментов за ответ
    
</dd>
</dl>

<dl>
<dd>

**stop_server_tools_when:** `typing.Optional[typing.Any]` — Условие остановки встроенных инструментов, передаётся как есть
    
</dd>
</dl>

<dl>
<dd>

**top_logprobs:** `typing.Optional[int]` — Сколько альтернатив токена вернуть в logprobs (0–20)
    
</dd>
</dl>

<dl>
<dd>

**context_management:** `typing.Optional[typing.Any]` — Управление контекстом (компакция), передаётся как есть; работает у моделей, которые это поддерживают
    
</dd>
</dl>

<dl>
<dd>

**modalities:** `typing.Optional[typing.List[str]]` — Модальности ответа, например ["text", "image"]
    
</dd>
</dl>

<dl>
<dd>

**image_config:** `typing.Optional[typing.Dict[str, typing.Any]]` — Параметры генерации изображения у моделей с выводом картинок, передаются как есть
    
</dd>
</dl>

<dl>
<dd>

**top_k:** `typing.Optional[int]` — Top-k sampling
    
</dd>
</dl>

<dl>
<dd>

**frequency_penalty:** `typing.Optional[float]` — Штраф за частоту токенов
    
</dd>
</dl>

<dl>
<dd>

**presence_penalty:** `typing.Optional[float]` — Штраф за присутствие токенов
    
</dd>
</dl>

<dl>
<dd>

**stop:** `typing.Optional[SendResponsesRequestStop]` — Стоп-последовательности: строка или массив строк
    
</dd>
</dl>

<dl>
<dd>

**background:** `typing.Optional[bool]` — Не поддерживается: фонового режима нет. true даёт 400
    
</dd>
</dl>

<dl>
<dd>

**conversation:** `typing.Optional[typing.Any]` — Не поддерживается: диалоги не хранятся. Любое значение, кроме null, даёт 400
    
</dd>
</dl>

<dl>
<dd>

**stream_options:** `typing.Optional[typing.Any]` — Не поддерживается: любое значение, кроме null, даёт 400
    
</dd>
</dl>

<dl>
<dd>

**prompt:** `typing.Optional[typing.Any]` — Не поддерживается: сохранённых шаблонов промптов нет. Любое значение, кроме null, даёт 400
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Videos
<details><summary><code>client.videos.<a href="src/zvenoai/videos/client.py">create</a>(...) -> VideoJobResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Отправляет асинхронный запрос на генерацию видео. Стоимость удерживается
на балансе при создании задачи; нехватка средств — 402.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.videos.create(
    model="model",
    prompt="prompt",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**model:** `str` — Slug модели в формате vendor/model (например, google/veo-3.0, openai/sora-2). Обязательное поле
    
</dd>
</dl>

<dl>
<dd>

**prompt:** `str` — Текстовое описание видео. Обязательное поле (VideoGenerationRequest.required = [prompt, model])
    
</dd>
</dl>

<dl>
<dd>

**idempotency_key:** `typing.Optional[str]` 

Необязательный ключ повтора, до 255 символов, в пределах пользователя.
Повтор с тем же ключом и тем же телом возвращает 202 с той же задачей:
без второй задачи, резерва и списания. С другим телом — 409
metadata.reason=idempotency_key_reused. Ключ хранится 24 часа.
Без заголовка каждый запрос создаёт новую задачу.
    
</dd>
</dl>

<dl>
<dd>

**duration:** `typing.Optional[int]` — Длительность в секундах. Допустимые значения см. в supported_durations модели
    
</dd>
</dl>

<dl>
<dd>

**resolution:** `typing.Optional[str]` — Разрешение (480p, 720p, 1080p, 1K, 2K, 4K)
    
</dd>
</dl>

<dl>
<dd>

**aspect_ratio:** `typing.Optional[str]` — Соотношение сторон (16:9, 9:16, 1:1, 4:3, 3:4, 21:9, 9:21)
    
</dd>
</dl>

<dl>
<dd>

**size:** `typing.Optional[str]` — Точные пиксельные размеры WIDTHxHEIGHT. Допустимые см. в supported_sizes модели
    
</dd>
</dl>

<dl>
<dd>

**frame_images:** `typing.Optional[typing.List[VideoFrameImage]]` — Keyframe-изображения (first_frame/last_frame) для image-to-video interpolation
    
</dd>
</dl>

<dl>
<dd>

**input_references:** `typing.Optional[typing.List[VideoInputReference]]` — Референсы (изображения или видео) для guide общей стилистики, персонажа или движения
    
</dd>
</dl>

<dl>
<dd>

**generate_audio:** `typing.Optional[bool]` — Генерировать ли аудиодорожку. Default: capability flag generate_audio модели
    
</dd>
</dl>

<dl>
<dd>

**seed:** `typing.Optional[int]` — Seed для детерминированной генерации (не гарантируется всеми провайдерами)
    
</dd>
</dl>

<dl>
<dd>

**provider:** `typing.Optional[VideoProviderConfig]` — Provider-specific passthrough конфигурация
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.videos.<a href="src/zvenoai/videos/client.py">list_models</a>() -> VideoModelsListResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Каталог доступных видеомоделей. Публичный (auth не требуется), как и /v1/models. Модели упорядочены по popularity_users_30d desc, затем created_at desc, затем slug asc. Status codes: 200, 500
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.videos.list_models()

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.videos.<a href="src/zvenoai/videos/client.py">get</a>(...) -> VideoJobResponse</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает текущий статус и результат задачи видеогенерации. Status codes for GET /videos/{jobId}: 200, 401, 404, 500
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.videos.get(
    id="id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**id:** `str` — Public ID job'а (формат vj_<uuid>)
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.videos.<a href="src/zvenoai/videos/client.py">get_content</a>(...) -> typing.Iterator[bytes]</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Стримит содержимое своей задачи: 200/206; неготовая, истёкшая или чужая — 404.
Range поддерживает 206 и 416. error.code числовой и совпадает с HTTP status.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.videos.get_content(
    id="id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**id:** `str` — Public ID job'а (формат vj_<uuid>)
    
</dd>
</dl>

<dl>
<dd>

**index:** `typing.Optional[int]` — Индекс видео. По умолчанию 0; сейчас поддерживается только 0, иначе 400.
    
</dd>
</dl>

<dl>
<dd>

**range:** `typing.Optional[str]` — Range-заголовок для частичной загрузки
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

## Containers Files
<details><summary><code>client.containers.files.<a href="src/zvenoai/containers/files/client.py">list</a>(...) -> ContainerFileList</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает файлы контейнера.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.containers.files.list(
    container_id="container_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**container_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**limit:** `typing.Optional[int]` — Размер страницы, 1–1000, по умолчанию 100
    
</dd>
</dl>

<dl>
<dd>

**after:** `typing.Optional[str]` — Курсор: `last_id` предыдущей страницы
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.containers.files.<a href="src/zvenoai/containers/files/client.py">upload</a>(...) -> ContainerFile</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Добавляет файл в контейнер: новый файл (multipart `file`) сохраняется в Files
API учётной записи (лимиты Files API), либо берётся свой `file_id`. Файл
появится в домашнем каталоге при следующем запросе с этим контейнером под
именем `<последние 8 символов id>-<имя файла>`; до этого его нет в списке
файлов контейнера. Только для контейнеров, созданных через `POST /v1/containers`.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.containers.files.upload(
    container_id="container_id",
    file="example_file",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**container_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**file:** `typing.Optional[core.File]` — Новый файл, правила те же, что у `POST /v1/files`
    
</dd>
</dl>

<dl>
<dd>

**file_id:** `typing.Optional[str]` — Свой файл Files API (`file_…`)
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.containers.files.<a href="src/zvenoai/containers/files/client.py">get</a>(...) -> ContainerFile</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Возвращает метаданные файла контейнера.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.containers.files.get(
    container_id="container_id",
    file_id="file_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**container_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**file_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.containers.files.<a href="src/zvenoai/containers/files/client.py">delete</a>(...) -> ContainerFileDeleted</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Скрывает файл: он пропадает из списка и метаданных, содержимое больше не
отдаётся. Удалить файл внутри песочницы поставщик не даёт: модель видит его,
пока он не истечёт (30 дней после последнего использования контейнера).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.containers.files.delete(
    container_id="container_id",
    file_id="file_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**container_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**file_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.containers.files.<a href="src/zvenoai/containers/files/client.py">get_content</a>(...) -> typing.Iterator[bytes]</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Отдаёт содержимое файла контейнера потоком.
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.containers.files.get_content(
    container_id="container_id",
    file_id="file_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**container_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**file_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

<details><summary><code>client.containers.files.<a href="src/zvenoai/containers/files/client.py">promote</a>(...) -> OpenAiFile</code></summary>
<dl>
<dd>

#### 📝 Description

<dl>
<dd>

<dl>
<dd>

Сохраняет копию файла контейнера в Files API учётной записи. Новый файл
(`file_…`) можно скачать через `GET /v1/files/{file_id}/content` и подключать
к запросам. Копия входит в лимиты Files API (100 файлов и 500 МБ на учётную
запись, превышение — 400).
</dd>
</dl>
</dd>
</dl>

#### 🔌 Usage

<dl>
<dd>

<dl>
<dd>

```python
from zvenoai import ZvenoAI
from zvenoai.environment import ZvenoAIEnvironment

client = ZvenoAI(
    api_key="<token>",
    environment=ZvenoAIEnvironment.PRODUCTION,
)

client.containers.files.promote(
    container_id="container_id",
    file_id="file_id",
)

```
</dd>
</dl>
</dd>
</dl>

#### ⚙️ Parameters

<dl>
<dd>

<dl>
<dd>

**container_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**file_id:** `str` 
    
</dd>
</dl>

<dl>
<dd>

**request_options:** `typing.Optional[RequestOptions]` — Request-specific configuration.
    
</dd>
</dl>
</dd>
</dl>


</dd>
</dl>
</details>

