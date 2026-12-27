# Changelog

## Unreleased

- API contract 3.102.0. Tool containers: `client.containers` creates, lists, reads and deletes containers; `client.containers.files` lists, uploads, downloads, deletes and promotes container files.
- File download: `files.get_content()`.
- File upload accepts an expiry (`expires_after_anchor`, `expires_after_seconds`).
- `stop` in Responses requests accepts a string or an array of strings; the model catalogue can be filtered by `embeddings`.

## 0.2.0

- Chat streaming: typed `chunk.error` for an error in the middle of a stream (last chunk, `finish_reason="error"`).
- `messages.send_stream`: streaming for the Anthropic Messages API, typed events (`message_start`, `content_block_delta`, `message_delta`, `message_stop` and others).
- README: `rerank` is marked unavailable until the API supports it (it answers 501).
- License changed to Apache-2.0.

## 0.1.0

- First release. Client generated from the ZvenoAI OpenAPI specification (API contract 3.98.0): chat, Responses, Anthropic Messages, embeddings, rerank, images, video, speech recognition, files, moderation, models and providers, generations, key, credits, activity.
- Streaming for chat and Responses (`send_stream`).
- Typed provider routing (`provider`) and fallback models (`models`).
