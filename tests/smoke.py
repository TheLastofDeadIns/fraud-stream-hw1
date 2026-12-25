"""Run in the UI container with no other publishers active."""
import json
import time
from urllib.request import urlopen

from app.storage import connect

BASE = "http://localhost:8000/api/"


def request(path, data=None):
    with urlopen(BASE + path, data=data, timeout=35) as response:
        return json.load(response)


before = request("results")["total"]
batch = request("send?demo=1", b"")
assert batch["sent"] == 120
deadline = time.monotonic() + 120
while time.monotonic() < deadline:
    result = request("results")
    if result["total"] == before + 120:
        break
    time.sleep(1)
else:
    raise TimeoutError(f"Expected {before+120} rows, got {result['total']}")

with connect() as db:
    records = db.execute("""SELECT transaction_id,score,fraud_flag FROM scores
                            ORDER BY seq DESC LIMIT 120""").fetchall()
    assert records[0][0] == batch["last"]
    assert len({r[0] for r in records}) == 120
    assert all(0 <= s <= 1 and f == int(s > 0.5) for _,s,f in records)
    flagged = [r for r in records if r[2]]
    assert 10 <= len(flagged) < 120
    assert [r[:2] for r in result["rows"]] == [[t,s] for t,s,_ in flagged[:10]]
    bins = [sum(i/10 <= s < (i+1)/10 or (i == 9 and s == 1)
                for _,s,_ in records[:100]) for i in range(10)]
    assert result["bins"] == bins and sum(bins) == 100
    print(f"PASS: 120 rows, {len(flagged)} flags, latest 10 verified, histogram {bins}")
