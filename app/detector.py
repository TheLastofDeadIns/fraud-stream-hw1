from .broker import consume, producer, publish
from .preprocessing import unpack
from .scorer import Scorer


def main():
    model = Scorer()
    output = producer()

    def handle(payload, ref):
        tid, values = unpack(payload, ref)
        publish(output, "scores", [model.predict(tid, values)])

    print("CPU model ready", flush=True)
    consume("transactions", "detector-v1", handle)


if __name__ == "__main__":
    main()
