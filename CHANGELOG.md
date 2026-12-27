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

## 0.2.0

- Chat streaming: typed `chunk.error` for an error in the middle of a stream (last chunk, `finish_reason="error"`).
- `messages.send_stream`: streaming for the Anthropic Messages API, typed events (`message_start`, `content_block_delta`, `message_delta`, `message_stop` and others).
- README: `rerank` is marked unavailable until the API supports it (it answers 501).
- License changed to Apache-2.0.

## 0.1.0

- First release. Client generated from the ZvenoAI OpenAPI specification (API contract 3.98.0): chat, Responses, Anthropic Messages, embeddings, rerank, images, video, speech recognition, files, moderation, models and providers, generations, key, credits, activity.
- Streaming for chat and Responses (`send_stream`).
- Typed provider routing (`provider`) and fallback models (`models`).
