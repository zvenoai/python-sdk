# Changelog

## Unreleased

- API contract 3.102.0. Tool containers: `client.containers` creates, lists, reads and deletes containers; `client.containers.files` lists, uploads, downloads, deletes and promotes container files.
- File download: `files.get_content()`.
- File upload accepts an expiry (`expires_after_anchor`, `expires_after_seconds`).
- `stop` in Responses requests accepts a string or an array of strings; the model catalogue can be filtered by `embeddings`.
- Streaming accepts events up to 64 MiB. Before, a generated image in a stream failed with `SSEError`.
- An error that arrives inside a 200 response of a long non-streaming request is raised as its usual error class and retried like any other error status. Before, it was a `ParsingError`.
- The default timeout is 10 minutes instead of 60 seconds, so long generations are not cut off.
- Every POST carries an `Idempotency-Key`, the same one on retries: a retried `videos.create` returns the first job instead of paying for a second video.
- `audio.transcribe`: `timestamp_granularities`, `include`, `known_speaker_names` and `known_speaker_references` are lists and take effect. Before, they were sent under names the API does not read.
- `images.generate_stream`: image streaming with typed events: partial images, the finished image and an error.
- Transcription `usage.seconds` accepts fractions of a second.
- Responses are no longer rejected when the API omits a field, sends `null` or another type: `responses.send` with a tool call and `embeddings.generate(encoding_format="base64")` failed after the request had been paid for.
- Tools in the Anthropic Messages API: the `signature` of a thinking block is typed, so a dialogue can be continued with it; server tools such as `web_search_20250305` no longer require `input_schema`; requests accept `provider`, `models`, `fallbacks`, `plugins` and a top-level `cache_control`.
- Responses stream events are typed with `item_id`, `text`, `refusal`, `arguments`, `annotation`, `code` and `message`; output items with `encrypted_content`. `truncation` accepts `"auto"` and `"disabled"`.
- Model providers list `routes`: the vendors behind a provider with their prices. The `endpoints` field is gone, the API never filled it. Responses results carry `service_tier`, `reasoning`, `text`, `tool_choice`, `parallel_tool_calls` and `truncation`.
- Types: dictionaries in arguments, as in the README, pass type checkers; model objects are still accepted. Before, editors marked `messages=[{...}]` as an error. `client.chat` and other method groups have types in mypy.
- Streaming no longer drops chunks in which a required field is missing or `null`; they used to be skipped with a log warning.
- A malformed stream event is reported once by the `zvenoai` logger, without its content. Before, the text of the answer got into the application log through the root logger.
- File arguments accept `pathlib.Path`: `client.files.upload(file=Path("report.pdf"), ...)`. Before, it failed with `AttributeError`.
- Responses stream events: `response` is always a `ResponsesResponse`, so `usage` and `output` need no type check. `output_text` is optional: the API omits it when there is no text.
- The error class follows the HTTP status in every method, also when a proxy answers with an HTML page. Before, a wrong key in the credits, key or models methods and an HTML 502 were a bare `ApiError`.

## 0.2.0

- Chat streaming: typed `chunk.error` for an error in the middle of a stream (last chunk, `finish_reason="error"`).
- `messages.send_stream`: streaming for the Anthropic Messages API, typed events (`message_start`, `content_block_delta`, `message_delta`, `message_stop` and others).
- README: `rerank` is marked unavailable until the API supports it (it answers 501).
- License changed to Apache-2.0.

## 0.1.0

- First release. Client generated from the ZvenoAI OpenAPI specification (API contract 3.98.0): chat, Responses, Anthropic Messages, embeddings, rerank, images, video, speech recognition, files, moderation, models and providers, generations, key, credits, activity.
- Streaming for chat and Responses (`send_stream`).
- Typed provider routing (`provider`) and fallback models (`models`).
