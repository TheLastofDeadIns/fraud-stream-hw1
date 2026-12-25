from .broker import consume
from .storage import connect, save

if __name__ == "__main__":
    with connect() as conn:
        consume("scores", "writer-v1", lambda record, ref: save(conn, record))
