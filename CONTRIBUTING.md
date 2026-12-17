# Участие в разработке

Почти весь код в `src/zvenoai/` сгенерирован из OpenAPI-спецификации ZvenoAI (`fern/openapi.yml`). Правки сгенерированных файлов перезапишет следующая генерация, поэтому pull request с ними мы не принимаем.

## Сообщить об ошибке

Откройте issue и укажите:

- что делали (минимальный код, модель, параметры запроса);
- что ожидали и что получили, текст ошибки и `body` исключения;
- версии SDK, Python и `httpx`.

Не прикладывайте API-ключи. Вопросы по балансу и счетам — на support@zveno.ai.

## Что можно менять руками

- `tests/custom/` — сценарные тесты на локальном мок-сервере;
- `fern/openapi-overrides.yml`, `fern/generators.yml` — настройки генерации;
- `scripts/`, `examples/`, README, CHANGELOG, CI.

```bash
pip install -e ".[dev]"
pytest -q
```

Перегенерация (нужны Docker и `npm i -g fern-api`): `scripts/generate.sh`.
