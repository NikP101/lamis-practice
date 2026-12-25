"""Скачивает ленту заявок и пишет сводку в 07-autopilot/reports/<date>.md."""

import json
import urllib.request
from collections import Counter
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

FEED_URL = (
    "https://lamis.badboyidrisov.workers.dev/practice/feed/"
    "1eccba2580245e803bd96620abf061dc/today.json"
)
REPORTS_DIR = Path(__file__).resolve().parent / "reports"


def normalize(value):
    return str(value or "").strip().casefold()


def build_report(feed):
    unique = {}
    for request in feed["requests"]:
        unique.setdefault(request["id"], request)  # остаётся первая запись

    requests = list(unique.values())
    done = sum(normalize(r["status"]) == "выполнена" for r in requests)
    active = [r for r in requests if normalize(r["status"]) != "отменена"]

    categories = Counter(normalize(r["category"]) for r in active)
    categories.pop("", None)
    if categories:
        top = min(categories, key=lambda c: (-categories[c], c.replace("ё", "е")))
        top = top.capitalize()
    else:
        top = "нет"

    total_cost = sum(
        (Decimal(str(r["cost"])) for r in active if r.get("cost") is not None),
        Decimal(0),
    ).quantize(Decimal(1), rounding=ROUND_HALF_UP)

    return (
        f"Дата: {feed['date']}\n"
        f"Всего заявок: {len(requests)}\n"
        f"Выполнено: {done}\n"
        f"Самая частая категория: {top}\n"
        f"Сумма расходов: {total_cost} сум\n"
    )


def main():
    request = urllib.request.Request(
        FEED_URL, headers={"User-Agent": "lamis-practice-autopilot"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        feed = json.load(response)

    date.fromisoformat(feed["date"])  # дата идёт в имя файла, проверяем формат
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / f"{feed['date']}.md"
    path.write_text(build_report(feed), encoding="utf-8", newline="\n")
    print(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
