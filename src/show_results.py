from src.database import initialize_database, get_connection

def main():
    initialize_database()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT transaction_id, transaction_type, amount,
                   ROUND(fraud_probability, 3), predicted_fraud, created_at
            FROM transaction_predictions
            ORDER BY created_at DESC
            LIMIT 20
        """).fetchall()
    if not rows:
        print("No predictions found yet. Run the Kafka producer and consumer.")
        return
    print("transaction_id | type | amount | fraud_probability | predicted_fraud | created_at")
    for row in rows:
        print(" | ".join(map(str, row)))

if __name__ == "__main__":
    main()
