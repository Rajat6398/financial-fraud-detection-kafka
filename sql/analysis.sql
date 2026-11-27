-- 1. Count predicted fraud vs legitimate transactions
SELECT predicted_fraud, COUNT(*) AS transaction_count
FROM transaction_predictions
GROUP BY predicted_fraud;

-- 2. Average predicted fraud probability by transaction type
SELECT transaction_type,
       COUNT(*) AS total_transactions,
       ROUND(AVG(fraud_probability), 3) AS avg_fraud_probability
FROM transaction_predictions
GROUP BY transaction_type
ORDER BY avg_fraud_probability DESC;

-- 3. Highest-risk transactions
SELECT transaction_id, transaction_type, amount, fraud_probability
FROM transaction_predictions
WHERE predicted_fraud = 1
ORDER BY fraud_probability DESC
LIMIT 10;

-- 4. Rank transactions by risk within each transaction type (window function)
SELECT transaction_id, transaction_type, amount, fraud_probability,
       ROW_NUMBER() OVER (
           PARTITION BY transaction_type ORDER BY fraud_probability DESC
       ) AS risk_rank
FROM transaction_predictions;
