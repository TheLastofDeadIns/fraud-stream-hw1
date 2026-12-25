import os
import psycopg


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5)


def save(conn, record):
    if not isinstance(record, dict) or set(record) != {"transaction_id", "score", "fraud_flag"}:
        raise ValueError("Invalid schema")
    tid, score, flag = record["transaction_id"], record["score"], record["fraud_flag"]
    if not isinstance(tid, str) or not tid.strip() or "\0" in tid or len(tid) > 200:
        raise ValueError("Invalid ID")
    if type(score) not in (int, float) or not 0 <= score <= 1 or type(flag) is not int or flag not in (0, 1):
        raise ValueError("Invalid score")
    with conn.transaction():
        conn.execute("""INSERT INTO scores(transaction_id,score,fraud_flag) VALUES (%s,%s,%s)
                        ON CONFLICT (transaction_id) DO NOTHING""", (tid, score, flag))


def results():
    with connect() as conn:
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        total, flagged = conn.execute("SELECT count(*), count(*) FILTER (WHERE fraud_flag=1) FROM scores").fetchone()
        rows = conn.execute("""SELECT transaction_id,score,to_char(received_at AT TIME ZONE 'UTC',
                               'DD.MM.YYYY HH24:MI:SS') FROM scores WHERE fraud_flag=1
                               ORDER BY seq DESC LIMIT 10""").fetchall()
        scores = conn.execute("SELECT score FROM scores ORDER BY seq DESC LIMIT 100").fetchall()
    bins = [0] * 10
    for (score,) in scores:
        bins[min(9, int(score * 10))] += 1
    return dict(total=total, flagged=flagged, rows=rows, bins=bins)
