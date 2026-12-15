import argparse
import logging
import os
import time
from confluent_kafka import Producer, Consumer, KafkaException
from pydantic import ValidationError
from app.events import Transaction, synthetic_events

log = logging.getLogger(__name__)
TOPIC = os.getenv("KAFKA_TOPIC", "transactions")
BROKERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

def produce(count=100, interval=0.2):
    producer = Producer({"bootstrap.servers": BROKERS, "enable.idempotence": True})
    failures = []
    def delivered(error, message):
        if error:
            failures.append(str(error))
    try:
        for event in synthetic_events(count):
            producer.produce(TOPIC, key=event.account_id, value=event.model_dump_json(), callback=delivered)
            producer.poll(0)
            time.sleep(interval)
    finally:
        remaining = producer.flush(15)
    if remaining or failures:
        raise RuntimeError("Some events were not delivered")

def consume(detector, stop):
    consumer = Consumer({"bootstrap.servers": BROKERS,
                         "group.id": os.getenv("KAFKA_GROUP_ID", "anomaly-detector"),
                         "auto.offset.reset": "earliest", "enable.auto.commit": False})
    try:
        consumer.subscribe([TOPIC])
        while not stop.is_set():
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                log.warning("Kafka poll error: %s", msg.error())
                continue
            try:
                event = Transaction.model_validate_json(msg.value())
            except ValidationError:
                log.warning("Skipping invalid transaction")
            else:
                detector.score(event)
            consumer.commit(message=msg, asynchronous=False)
    finally:
        consumer.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--interval", type=float, default=0.2)
    args = parser.parse_args()
    if not 1 <= args.count <= 100000 or args.interval < 0:
        parser.error("Invalid count or interval")
    produce(args.count, args.interval)
