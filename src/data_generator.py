from pathlib import Path
import numpy as np
import pandas as pd

def generate_transactions(n: int = 12000, seed: int = 42, include_label: bool = True) -> pd.DataFrame:
    """Generate clearly synthetic transactions for project practice."""
    rng = np.random.default_rng(seed)
    types = rng.choice(["PAYMENT", "TRANSFER", "CASH_OUT", "CASH_IN", "DEBIT"], n,
                       p=[0.35, 0.20, 0.20, 0.15, 0.10])
    amount = np.round(rng.lognormal(mean=7.0, sigma=1.0, size=n), 2)
    hour = rng.integers(0, 24, n)
    old_org = np.round(rng.uniform(0, 150000, n), 2)
    old_dest = np.round(rng.uniform(0, 200000, n), 2)
    new_org = np.maximum(0, old_org - amount)
    new_dest = old_dest + amount

    # Synthetic label logic: deliberately creates a learnable demo pattern.
    risk_score = (
        (types == "TRANSFER").astype(int) * 1.0
        + (types == "CASH_OUT").astype(int) * 1.2
        + (amount > 80000).astype(int) * 1.5
        + ((hour <= 4) | (hour >= 23)).astype(int) * 0.8
        + ((old_org < amount) & (types == "TRANSFER")).astype(int) * 1.0
    )
    probability = 1 / (1 + np.exp(-(risk_score - 4.0)))
    fraud = (rng.random(n) < probability).astype(int)

    frame = pd.DataFrame({
        "transaction_type": types,
        "amount": amount,
        "hour": hour,
        "old_balance_origin": old_org,
        "new_balance_origin": new_org,
        "old_balance_destination": old_dest,
        "new_balance_destination": new_dest,
    })
    if include_label:
        frame["is_fraud"] = fraud
    return frame
