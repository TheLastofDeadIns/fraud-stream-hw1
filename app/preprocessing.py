"""Online equivalent of run_preproc from mlops-fraud-monitoring."""
import math
from datetime import datetime

CATS = ("merch", "cat_id", "gender", "one_city", "us_state", "jobs")
NUMS = ("amount", "post_code", "lat", "lon", "population_city", "merchant_lat", "merchant_lon")
FIELDS = ("transaction_time", *CATS, *NUMS)


def features(row):
    if not isinstance(row, dict):
        raise ValueError("Ожидается объект JSON")
    for key in FIELDS:
        if not isinstance(row.get(key), (str, float, int)) or not str(row[key]).strip():
            raise ValueError(f"Отсутствует значение {key}")
    result = {key: str(row[key]) for key in CATS}
    for key in NUMS:
        value = float(row[key])
        if not math.isfinite(value):
            raise ValueError(f"Некорректное число {key}")
        result[key] = value
    time = datetime.fromisoformat(str(row["transaction_time"]).strip())
    a, b, c, d = (math.radians(result[k]) for k in ("lat", "lon", "merchant_lat", "merchant_lon"))
    h = math.sin((c-a)/2)**2 + math.cos(a)*math.cos(c)*math.sin((d-b)/2)**2
    distance = 12742 * math.asin(math.sqrt(max(0, min(h, 1))))
    result.update(haversine=distance, year=time.year, month=time.month, day=time.day,
                  hour=time.hour, minute=time.minute, weekend=int(time.weekday() > 4))
    return result


def unpack(message, fallback):
    if not isinstance(message, dict):
        raise ValueError("Ожидается объект JSON")
    data = message.get("data", message)
    values = features(data)
    tid = message.get("transaction_id", data.get("transaction_id"))
    if tid is None or tid == "":
        tid = fallback
    if not isinstance(tid, (str, int)) or not str(tid).strip() or len(str(tid)) > 200 or "\0" in str(tid):
        raise ValueError("Некорректный transaction_id")
    return str(tid), values
