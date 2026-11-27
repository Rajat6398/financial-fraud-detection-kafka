$ErrorActionPreference = "Stop"

Write-Host "1/4 Generating data and training ML models..." -ForegroundColor Cyan
python -m src.train_model

Write-Host "2/4 Initializing SQLite..." -ForegroundColor Cyan
python -m src.init_db

Write-Host "3/4 Running automated tests..." -ForegroundColor Cyan
python -m pytest -q

Write-Host "4/4 Batch setup complete." -ForegroundColor Green
Write-Host "Next: start Kafka, then run the consumer and producer as described in README.md."
