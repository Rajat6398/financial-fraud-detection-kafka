
import json
import pandas as pd
from joblib import load
from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable
from src.config import KAFKA_BOOTSTRAP, KAFKA_TOPIC, MODEL_PATH
from src.database import initialize_database, get_connection


def main():
    if not MODEL_PATH.exists():
        raise SystemExit("Model not found. Run: python -m src.train_model")

    model = load(MODEL_PATH)
    initialize_database()

    try:
        consumer = KafkaConsumer(
            KAFKA_TOPIC,
            bootstrap_servers=KAFKA_BOOTSTRAP,
            auto_offset_reset="earliest",
            enable_auto_commit=True,
            group_id="fraud-detection-demo",
            value_deserializer=lambda value: json.loads(value.decode("utf-8")),
            consumer_timeout_ms=1000,
        )
    except NoBrokersAvailable as exc:
        raise SystemExit(
            "Kafka broker not found. Start your local Kafka server first."
        ) from exc

    print("Consumer listening for transactions. Press Ctrl+C to stop.")

    try:
        while True:
            received = False

            for message in consumer:
                received = True
                event = message.value

                features = pd.DataFrame([{
                    "transaction_type": event["transaction_type"],
                    "amount": float(event["amount"]),
                    "hour": int(event["hour"]),
                    "old_balance_origin": float(event["old_balance_origin"]),
                    "new_balance_origin": float(event["new_balance_origin"]),
                    "old_balance_destination": float(event["old_balance_destination"]),
                    "new_balance_destination": float(event["new_balance_destination"]),
                }])

                probability = float(model.predict_proba(features)[0, 1])
                predicted = int(probability >= 0.5)

                with get_connection() as conn:
                    conn.execute("""
                        INSERT OR REPLACE INTO transaction_predictions
                        (transaction_id, transaction_type, amount, hour,
                         fraud_probability, predicted_fraud)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        event["transaction_id"],
                        event["transaction_type"],
                        event["amount"],
                        event["hour"],
                        probability,
                        predicted
                    ))

                print(
                    f"Received {event['transaction_id']} | "
                    f"fraud_probability={probability:.3f} | "
                    f"prediction={'FRAUD' if predicted else 'LEGITIMATE'}"
                )

            if not received:
                print("Waiting for messages...")

    except KeyboardInterrupt:
        print("Stopping consumer...")

    finally:
        consumer.close()


if __name__ == "__main__":
    main()
