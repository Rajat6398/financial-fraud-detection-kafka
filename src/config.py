from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
MODEL_DIR = ROOT / "models"
REPORT_DIR = ROOT / "reports"
DB_PATH = ROOT / "data" / "fraud_predictions.db"
DATA_PATH = DATA_DIR / "transactions.csv"
MODEL_PATH = MODEL_DIR / "fraud_model.joblib"
METRICS_PATH = REPORT_DIR / "model_metrics.json"
KAFKA_BOOTSTRAP = "localhost:9092"
KAFKA_TOPIC = "transactions"
