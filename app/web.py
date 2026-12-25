from flask import Flask, request

from .broker import producer, publish
from .source import demo, from_csv
from .storage import results, connect

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256 * 1024 * 1024


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/health")
def health():
    with connect() as db:
        db.execute("SELECT seq FROM scores LIMIT 1")
    return {"ok": True}


@app.get("/api/results")
def report():
    return results()


@app.post("/api/send")
def send():
    try:
        if "file" in request.files:
            rows = from_csv(request.files["file"].stream)
        elif request.args.get("demo") == "1":
            rows = demo()
        else:
            return {"error": "Выберите CSV"}, 400
    except (ValueError, UnicodeError) as exc:
        return {"error": str(exc)}, 400
    publish(producer(), "transactions", rows)
    return {"sent": len(rows), "last": rows[-1]["transaction_id"]}
