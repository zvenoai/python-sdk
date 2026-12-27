"""Код ошибки из тела ответа 200.

Долгий нестриминговый запрос API удерживает пробелами: через несколько секунд ожидания уходит
HTTP 200, и отказ после этого приходит телом ошибки с кодом внутри. Возвращаем ответу этот код,
чтобы он прошёл обычный путь ошибок и повторов, а не выглядел успешным.
"""

import json
import re
import typing

import httpx

_ERROR_START = re.compile(rb'\s*\{\s*"(error|type)"')

_ANTHROPIC_STATUS = {
    "invalid_request_error": 400,
    "authentication_error": 401,
    "billing_error": 402,
    "permission_error": 403,
    "not_found_error": 404,
    "request_too_large": 413,
    "rate_limit_error": 429,
    "api_error": 500,
    "timeout_error": 504,
    "overloaded_error": 529,
}


def _error_status(body: typing.Any) -> typing.Optional[int]:
    error = body.get("error") if isinstance(body, dict) else None
    if not isinstance(error, dict):
        return None
    if body.get("type") == "error":
        return _ANTHROPIC_STATUS.get(str(error.get("type")), 500)
    # У неуспешного ответа Responses код ошибки строковый: это результат, а не отказ запроса.
    code = error.get("code")
    return code if type(code) is int and 400 <= code <= 599 else None


def restore_error_status(response: httpx.Response) -> None:
    if response.status_code != 200 or "application/json" not in response.headers.get("content-type", ""):
        return
    if not _ERROR_START.match(response.content):
        return
    try:
        status = _error_status(json.loads(response.content))
    except ValueError:
        return
    if status is not None:
        response.status_code = status
