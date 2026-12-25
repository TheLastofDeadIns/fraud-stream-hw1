import csv
import io
import random
from uuid import uuid4

from .preprocessing import FIELDS, unpack


def demo(n=120):
    rng = random.Random(42)
    batch = uuid4().hex[:8]
    records = []
    for i in range(n):
        night = i % 4 == 0
        data = {
            "transaction_time": f"2020-06-{1+i%28:02d} {rng.choice([0,1,23] if night else range(7,21)):02d}:{i%60:02d}:00",
            "merch": "demo_market", "cat_id": "shopping_net" if night else "food_dining",
            "amount": round(rng.uniform(880,1100) if night else rng.uniform(2,65), 2),
            "gender": "F", "name_1": "Demo", "name_2": "Shopper", "street": "Example St",
            "one_city": "Seattle", "us_state": "WA", "post_code": 98101,
            "lat": 47.61, "lon": -122.33, "population_city": 730000, "jobs": "Teacher",
            "merchant_lat": 47.62 + rng.uniform(-0.2,0.2), "merchant_lon": -122.31,
        }
        records.append({"transaction_id": f"{batch}-{i+1:04d}", "data": data})
    return records


def from_csv(content):
    stream = io.BytesIO(content) if isinstance(content, bytes) else content
    reader = csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig", newline=""))
    missing = set(FIELDS) - set(reader.fieldnames or [])
    if missing:
        raise ValueError("Нет полей: " + ", ".join(sorted(missing)))
    batch = uuid4().hex[:8]
    records = []
    for i, row in enumerate(reader, 1):
        try:
            tid, _ = unpack(row, f"{batch}-{i:04d}")
        except (ValueError, OverflowError) as exc:
            raise ValueError(f"Ошибка в строке {i+1}: {exc}") from exc
        records.append({"transaction_id": tid, "data": {k: row[k] for k in FIELDS}})
        if i >= 500:
            break
    if not records:
        raise ValueError("CSV без данных")
    return records
