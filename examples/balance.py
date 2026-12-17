"""Баланс, лимит ключа и расход по моделям за 30 дней."""

from collections import defaultdict
from decimal import Decimal

from zvenoai import ZvenoAI

client = ZvenoAI()

key = client.key.get().data
print(f"Баланс: {key.balance} ₽, расход ключа за месяц: {key.usage_monthly} ₽")
if key.limit is not None:
    print(f"Лимит ключа: {key.limit} ₽, осталось {key.limit_remaining} ₽")

by_model: dict = defaultdict(Decimal)
for row in client.activity.get().data:
    by_model[row.model] += Decimal(row.cost)
for model, cost in sorted(by_model.items(), key=lambda kv: -kv[1]):
    print(f"{model:45} {cost:.2f} ₽")
