import json
import time
from uuid import uuid4
from kafka import KafkaProducer
from kafka.errors import NoBrokersAvailable
from src.config import KAFKA_BOOTSTRAP, KAFKA_TOPIC
from src.data_generator import generate_transactions

def main():
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BOOTSTRAP,
            value_serializer=lambda value: json.dumps(value).encode("utf-8"),
            retries=5,
        )
    except NoBrokersAvailable as exc:
        raise SystemExit("Kafka broker not found. Start your local Kafka server first.") from exc

    rows = generate_transactions(n=25, seed=int(time.time()), include_label=False)
    for row in rows.to_dict(orient="records"):
        event = {"transaction_id": str(uuid4()), **row}
        producer.send(KAFKA_TOPIC, value=event)
        print(f"Sent transaction: {event['transaction_id']} | amount={event['amount']}")
        time.sleep(0.2)
    producer.flush()
    producer.close()
    print("Finished sending 25 transactions.")

if __name__ == "__main__":
    main()
