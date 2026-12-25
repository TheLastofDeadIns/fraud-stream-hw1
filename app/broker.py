import json
import logging
import os

from confluent_kafka import Consumer, KafkaException, Producer

BROKER = os.getenv("BROKER", "kafka:9092")


def producer():
    return Producer({"bootstrap.servers": BROKER, "enable.idempotence": True,
                     "linger.ms": 2, "message.timeout.ms": 20000})


def publish(client, topic, records):
    errors = []

    def delivered(err, msg):
        if err:
            errors.append(str(err))

    for record in records:
        client.produce(topic, key=str(record["transaction_id"]),
                       value=json.dumps(record, allow_nan=False).encode(), on_delivery=delivered)
    if client.flush(25) or errors:
        raise RuntimeError(f"Kafka delivery failed: {errors[:1]}")


def consume(topic, group, handle):
    client = Consumer({"bootstrap.servers": BROKER, "group.id": group,
                       "auto.offset.reset": "earliest", "enable.auto.commit": False})
    client.subscribe([topic])
    try:
        while True:
            msg = client.poll(1)
            if msg is None:
                continue
            if msg.error():
                raise KafkaException(msg.error())
            ref = f"{topic}-{msg.partition()}-{msg.offset()}"
            try:
                payload = json.loads(msg.value() or b"")
                handle(payload, ref)
            except (ValueError, OverflowError) as exc:
                logging.warning("Invalid record %s (%s)", ref, type(exc).__name__)
            client.commit(message=msg, asynchronous=False)
    finally:
        client.close()
