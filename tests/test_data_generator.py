from src.data_generator import generate_transactions

def test_generated_data_has_expected_columns():
    data = generate_transactions(n=100, seed=1)
    expected = {
        "transaction_type", "amount", "hour", "old_balance_origin",
        "new_balance_origin", "old_balance_destination",
        "new_balance_destination", "is_fraud"
    }
    assert expected.issubset(data.columns)
    assert len(data) == 100
    assert set(data["is_fraud"].unique()).issubset({0, 1})

def test_stream_events_have_no_target_label():
    data = generate_transactions(n=10, seed=2, include_label=False)
    assert "is_fraud" not in data.columns
