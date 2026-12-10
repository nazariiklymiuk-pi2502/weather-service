"""Перевірка погодних даних WeatherCity без сторонніх бібліотек."""

import csv
import json
from datetime import date
from pathlib import Path


def validate(data_dir):
    with (data_dir / "weather_data.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["Дата", "Температура", "Вологість"]:
            raise ValueError("CSV: неправильні заголовки")
        rows = list(reader)
    if len(rows) < 8:
        raise ValueError("CSV: потрібно щонайменше 8 записів")
    normalized = []
    for row in rows:
        date.fromisoformat(row["Дата"])
        temp = float(row["Температура"])
        humidity = float(row["Вологість"])
        if not -90 <= temp <= 60 or not 0 <= humidity <= 100:
            raise ValueError("CSV: неправдоподібна температура або вологість")
        normalized.append({"date": row["Дата"], "temp": temp, "humidity": humidity})
    with (data_dir / "weather_data.json").open(encoding="utf-8") as f:
        records = json.load(f)
    if not isinstance(records, list) or len(records) != 2:
        raise ValueError("JSON: потрібен масив із двох записів")
    for record in records:
        if not isinstance(record, dict) or set(record) != {"date", "temp", "humidity"}:
            raise ValueError("JSON: неправильні ключі")
        date.fromisoformat(record["date"])
        if any(type(record[key]) not in (int, float) for key in ("temp", "humidity")):
            raise ValueError("JSON: temp і humidity мають бути числами без лапок")
    if records != normalized[:2]:
        raise ValueError("JSON не відповідає першим двом рядкам CSV")
    expected = [
        {"date": "2026-10-10", "temp": 12, "humidity": 78},
        {"date": "2026-10-11", "temp": 9, "humidity": 81},
    ]
    if records != expected:
        raise ValueError("Перші записи не відповідають варіанту 10")
    return len(rows)


if __name__ == "__main__":
    count = validate(Path(__file__).resolve().parents[1] / "data")
    print(f"Перевірку пройдено: CSV — {count} записів; JSON — 2 записи; типи й дані відповідають варіанту 10.")
