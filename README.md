# Real-Time Financial Fraud Detection using Kafka

A beginner-friendly Python + Kafka + Machine Learning + SQL project for demonstrating a simple real-time transaction scoring pipeline.

## What this project does

1. Creates a **synthetic demo dataset** (not real bank/customer data).
2. Trains and compares Logistic Regression and Random Forest.
3. Selects the model with the better PR-AUC and saves it in `models/`.
4. Sends sample transactions to a Kafka topic using a Producer.
5. Reads them using a Kafka Consumer, predicts fraud risk, and stores results in SQLite.
6. Provides SQL queries for business analysis.

> Important: Synthetic data is for learning and pipeline demonstration only. Do not claim its scores represent real-world bank fraud performance. For a real-data evaluation, download PaySim separately and build a dataset adapter after checking its license and schema.

## Requirements

- Windows 10/11
- Python 3.10–3.12
- Java 17 or later (required by Kafka)
- Apache Kafka 3.9.1 (local, KRaft mode; no Docker)

## First-time setup (PowerShell)

Open PowerShell in this project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in the same terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Step 1 — Prepare and train the ML model

```powershell
python -m src.train_model
```

This creates:
- `data/transactions.csv`
- `models/fraud_model.joblib`
- `reports/model_metrics.json`

## Step 2 — Install and start Kafka (no Docker)

1. Install Java 17+ and confirm `java -version` works.
2. Download Kafka **3.9.1 binary** (`kafka_2.13-3.9.1`) from the official Apache Kafka downloads page: https://kafka.apache.org/downloads
3. Extract it, for example to `C:\kafka`.
4. Open a **second PowerShell window** and run these commands (adjust the folder if needed):

```powershell
cd C:\kafka
.\bin\windows\kafka-storage.bat random-uuid
```

Copy the UUID it prints. Then run (replace `PASTE_UUID_HERE`):

```powershell
.\bin\windows\kafka-storage.bat format -t PASTE_UUID_HERE -c .\config\kraft\server.properties
.\bin\windows\kafka-server-start.bat .\config\kraft\server.properties
```

Keep this Kafka window open. This is the local Kafka broker.

## Step 3 — Run the demo

Return to the project folder in your first PowerShell window. Make sure the virtual environment is active.

```powershell
python -m src.init_db
python -m src.consumer
```

Keep the consumer running. Open a **third PowerShell window**, go to this project folder, activate `.venv`, then run:

```powershell
python -m src.producer
```

The producer sends 25 demo transactions. The consumer scores them and writes predictions to SQLite. Stop the consumer with Ctrl+C after messages are processed.

## Step 4 — View stored results

```powershell
python -m src.show_results
```

Run SQL queries in `sql/analysis.sql` using SQLite tools or Python's sqlite3 module.

## Project folders

- `src/` — data generation, model training, Kafka producer/consumer, database helpers
- `sql/` — business analysis queries
- `tests/` — basic automated tests
- `data/` — generated demo data
- `models/` — trained model artifact
- `reports/` — evaluation metrics

## Interview explanation (simple)

- **Producer:** publishes each transaction as a JSON message.
- **Topic:** Kafka stream/channel named `transactions`.
- **Consumer:** reads each message from the topic.
- **ML pipeline:** converts transaction fields into model features and returns a fraud probability.
- **SQLite:** stores the transaction, probability, and predicted label for later SQL analysis.
- **Precision/Recall/PR-AUC:** more useful than accuracy alone when fraud cases are rare.

## Limitations and honest claims

- The included generator creates synthetic data using transparent demo rules.
- Kafka is real, but the sample event stream is generated locally.
- The model is a learning demonstration, not a production banking fraud system.
- This starter project does not implement distributed deployment, authentication, exactly-once processing, or production monitoring.
