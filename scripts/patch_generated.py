"""Исправления поверх кода генератора; запускает scripts/generate.sh.

Каждая замена обязана найти своё место (replace — ровно ожидаемое число мест): если новая версия генератора
поменяла код, генерация падает, и исправление пересматривают, а не теряют молча.
"""
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = pathlib.Path(sys.argv[1])
PATCHES = ROOT / "scripts/generated_patches"


def replace(path: str, old: str, new: str, count: int) -> None:
    file = SRC / path
    text = file.read_text()
    found = text.count(old)
    if found != count:
        sys.exit(f"{path}: expected {count} matches, found {found}: {old!r}")
    file.write_text(text.replace(old, new))


# Сгенерированная картинка приходит одним событием потока в base64: предел строки
# в 1 МиБ обрывал такой ответ ошибкой SSEError.
replace(
    "core/http_sse/_api.py",
    "MAX_LINE_SIZE: int = 1_048_576  # 1 MiB",
    "MAX_LINE_SIZE: int = 67_108_864  # 64 MiB",
    1,
)

# Сгенерированный ключ повтора перекрывал ключ из заголовков клиента.
replace(
    "core/idempotency.py",
    "def generate_idempotency_key() -> str:\n    return str(uuid.uuid4())",
    "class GeneratedIdempotencyKey(str):\n    pass\n\n\n"
    "def generate_idempotency_key() -> str:\n    return GeneratedIdempotencyKey(uuid.uuid4())",
    1,
)
replace(
    "core/http_client.py",
    "            if existing_key is not None:\n",
    "            if existing_key is not None and isinstance(value, GeneratedIdempotencyKey):\n                continue\n"
    "            if existing_key is not None:\n",
    1,
)
replace(
    "core/http_client.py",
    "from .force_multipart import FORCE_MULTIPART\n",
    "from .force_multipart import FORCE_MULTIPART\nfrom .idempotency import GeneratedIdempotencyKey\n",
    1,
)

shutil.copy(PATCHES / "error_status.py", SRC / "core/error_status.py")
replace(
    "core/http_client.py",
    "        if _should_retry(response=response):\n",
    "        restore_error_status(response)\n        if _should_retry(response=response):\n",
    2,
)
replace(
    "core/http_client.py",
    "from .force_multipart import FORCE_MULTIPART\n",
    "from .error_status import restore_error_status\nfrom .force_multipart import FORCE_MULTIPART\n",
    1,
)


def edit(paths: "list[pathlib.Path]", change, what: str) -> None:
    total = 0
    for path in paths:
        text, found = change(path.read_text())
        path.write_text(text)
        total += found
    if total == 0:
        sys.exit(f"{what}: nothing to change")


# Аргументы запроса типизированы словарями, но объекты моделей (например, ответ,
# возвращаемый в messages) принимаются тоже: разрешаем в сигнатурах оба вида.
def accept_models(text: str) -> "tuple[str, int]":
    text = re.sub(
        r"^from (\.+)requests\.(\w+) import (\w+)Params$",
        r"from \1requests.\2 import \3Params\nfrom \1types.\2 import \3",
        text,
        flags=re.M,
    )
    return re.subn(
        r"^(        \w+: .*?)\b(\w+)Params\b(.*,)$", r"\1typing.Union[\2, \2Params]\3", text, flags=re.M
    )


clients = sorted([*SRC.rglob("client.py"), *SRC.rglob("raw_client.py")])
edit(clients, accept_models, "request arguments")

# Без типа результата mypy считает группы методов (client.chat) за Any.
edit(
    clients,
    lambda text: re.subn(
        r"(    @property\n    def \w+\(self\)):\n(        if self\._\w+ is None:\n            from \S+ import (\w+))",
        r'\1 -> "\3":\n\2',
        text,
    ),
    "resource properties",
)

# События потока разбирались строже обычных ответов: чанк без обязательного поля или с null
# пропадал, и клиент терял часть оплаченного текста.
replace(
    "core/pydantic_utilities.py",
    "            return parse_obj_as(type_, parsed_data)\n",
    "            from .unchecked_base_model import construct_type\n\n"
    "            return cast(T, construct_type(type_=type_, object_=parsed_data))\n",
    1,
)

# О битом событии потока сообщал корневой логгер вместе с содержимым события: ответ модели
# попадал в логи приложения, а вызов logging.warning ещё и настраивал корневой логгер за него.
replace(
    "core/pydantic_utilities.py",
    "        try:\n"
    "            parsed_data = json.loads(data_value)\n"
    "            from .unchecked_base_model import construct_type\n\n"
    "            return cast(T, construct_type(type_=type_, object_=parsed_data))\n"
    "        except json.JSONDecodeError as e:\n"
    "            _logger.warning(\n"
    '                "Failed to parse SSE data field as JSON: %s, data: %s",\n'
    "                e,\n"
    "                data_value[:100] if len(data_value) > 100 else data_value,\n"
    "            )\n",
    "        from .unchecked_base_model import construct_type\n\n"
    "        return cast(T, construct_type(type_=type_, object_=json.loads(data_value)))\n",
    1,
)
path = SRC / "core/pydantic_utilities.py"
path.write_text(
    path.read_text()
    + "\n\ndef log_skipped_event(error: Exception, sse: \"ServerSentEvent\") -> None:\n"
    '    """Report a stream event that could not be parsed, without its content."""\n'
    '    _logger.warning("Skipping malformed stream event: %s, %d characters", type(error).__name__, len(sse.data))\n'
)


def log_without_content(text: str) -> "tuple[str, int]":
    text, found = re.subn(
        r"^( +)except JSONDecodeError as e:\n +warning\(f\"Skipping SSE event with invalid JSON.*?"
        r"^\1except Exception as e:\n +error\(\n.*?\n +\)\n",
        r"\1except Exception as e:\n\1    log_skipped_event(e, _sse)\n",
        text,
        flags=re.M | re.S,
    )
    if found:
        text = text.replace("from logging import error, warning\n", "")
        text = re.sub(r"(import (?:\w+, )*)parse_sse_obj", r"\1log_skipped_event, parse_sse_obj", text, count=1)
    return text, found


edit(sorted(SRC.rglob("raw_client.py")), log_without_content, "stream event logging")

# pathlib.Path в загрузке файла падал на отправке: httpx путей не знает.
replace(
    "core/file.py",
    "from typing import IO, Dict,",
    "import os\nimport pathlib\nfrom typing import IO, Dict,",
    1,
)
replace(
    "core/file.py",
    "    # file (or bytes)\n    FileContent,\n    # (filename, file (or bytes))\n",
    "    # file (or bytes)\n    FileContent,\n    # path to a file\n    \"os.PathLike[str]\",\n"
    "    # (filename, file (or bytes))\n",
    1,
)
replace(
    "core/file.py",
    "    httpx_tuples = []\n",
    "    def read_path(file: File) -> File:\n"
    "        if isinstance(file, os.PathLike):\n"
    "            path = pathlib.Path(file)\n"
    "            return (path.name, path.read_bytes())\n"
    "        return file\n\n"
    "    httpx_tuples: List[Tuple[str, File]] = []\n",
    1,
)
replace("core/file.py", "append((key, file_like_item))", "append((key, read_path(file_like_item)))", 1)
replace("core/file.py", "append((key, file_like))", "append((key, read_path(file_like)))", 1)

# Класс исключения зависел от списка ошибок метода и от формата тела: неверный ключ в credits.get
# и страница 502 от прокси давали общий ApiError вместо UnauthorizedError и BadGatewayError.
shutil.copy(PATCHES / "status_error.py", SRC / "core/status_error.py")


def error_by_status(text: str) -> "tuple[str, int]":
    text, found = re.subn(
        r"raise ApiError\(\s*status_code=_response\.status_code,\s*headers=dict\(_response\.headers\),\s*body=(\w+(?:\.\w+)?),?\s*\)",
        r"raise error_for_status(_response.status_code, dict(_response.headers), \1)",
        text,
    )
    if found:
        text = re.sub(r"^from (\.+)core\.api_error import ApiError\n", "", text, flags=re.M)
        text = re.sub(
            r"^(from (\.+)core\.serialization import [^\n]+\n|(?=from \.+core\.unchecked_base_model import))",
            lambda m: (m[1] or "") + "from " + dots + "core.status_error import error_for_status\n",
            text,
            count=1,
            flags=re.M,
        ) if (dots := re.search(r"^from (\.+)core\.", text, flags=re.M)[1]) else text
    return text, found


edit(sorted(SRC.rglob("raw_client.py")), error_by_status, "API exceptions")
