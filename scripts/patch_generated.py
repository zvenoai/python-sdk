"""Исправления поверх кода генератора; запускает scripts/generate.sh.

Каждая замена обязана найти ровно ожидаемое число мест: если новая версия генератора
поменяла код, генерация падает, и исправление пересматривают, а не теряют молча.
"""
import pathlib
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
