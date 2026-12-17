# Примеры

```bash
pip install zvenoai
export ZVENOAI_API_KEY="sk-..."   # ключ из https://zveno.ai/api-keys
python examples/chat.py
```

| Файл | Что показывает |
|---|---|
| `chat.py` | Чат, стоимость генерации, стриминг |
| `routing.py` | Провайдеры модели и цены, выбор провайдера |
| `balance.py` | Баланс, лимит ключа, расход по моделям |

Каждый запуск тратит деньги с баланса ключа.
