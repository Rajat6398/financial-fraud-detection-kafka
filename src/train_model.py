import json
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, f1_score, average_precision_score, roc_auc_score
from joblib import dump

from src.config import DATA_DIR, MODEL_DIR, REPORT_DIR, DATA_PATH, MODEL_PATH, METRICS_PATH
from src.data_generator import generate_transactions

NUMERIC = ["amount", "hour", "old_balance_origin", "new_balance_origin",
           "old_balance_destination", "new_balance_destination"]
CATEGORICAL = ["transaction_type"]
FEATURES = NUMERIC + CATEGORICAL

def main():
    for folder in (DATA_DIR, MODEL_DIR, REPORT_DIR):
        folder.mkdir(parents=True, exist_ok=True)

    data = generate_transactions()
    data.to_csv(DATA_PATH, index=False)
    X, y = data[FEATURES], data["is_fraud"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    preprocessor = ColumnTransformer([
        ("numeric", Pipeline([("imputer", SimpleImputer(strategy="median")),
                              ("scaler", StandardScaler())]), NUMERIC),
        ("category", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])

    candidates = {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "Random Forest": RandomForestClassifier(
            n_estimators=160, max_depth=10, min_samples_leaf=3,
            class_weight="balanced", random_state=42, n_jobs=-1
        ),
    }

    results = {}
    best_name, best_score, best_pipeline = None, -1.0, None
    for name, estimator in candidates.items():
        pipeline = Pipeline([("preprocessor", preprocessor), ("model", estimator)])
        pipeline.fit(X_train, y_train)
        probabilities = pipeline.predict_proba(X_test)[:, 1]
        predictions = (probabilities >= 0.5).astype(int)
        metrics = {
            "precision": round(float(precision_score(y_test, predictions, zero_division=0)), 4),
            "recall": round(float(recall_score(y_test, predictions, zero_division=0)), 4),
            "f1": round(float(f1_score(y_test, predictions, zero_division=0)), 4),
            "pr_auc_average_precision": round(float(average_precision_score(y_test, probabilities)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, probabilities)), 4),
        }
        results[name] = metrics
        if metrics["pr_auc_average_precision"] > best_score:
            best_name, best_score, best_pipeline = name, metrics["pr_auc_average_precision"], pipeline

    dump(best_pipeline, MODEL_PATH)
    report = {
        "data_type": "synthetic_demo",
        "rows": int(len(data)),
        "fraud_rate": round(float(y.mean()), 4),
        "selected_model": best_name,
        "selection_metric": "PR-AUC (average precision)",
        "models": results,
        "note": "Synthetic demonstration metrics; not real-world banking performance."
    }
    METRICS_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Dataset saved: {DATA_PATH}")
    print(f"Best model: {best_name}")
    print(json.dumps(report, indent=2))
    print(f"Model saved: {MODEL_PATH}")

if __name__ == "__main__":
    main()
