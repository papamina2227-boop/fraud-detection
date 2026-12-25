import pandas as pd

from src.data.generate_transactions import generate_transactions


# Test 1 : vérifier le nombre de transactions
def test_number_of_transactions():
    df = generate_transactions(100, 0.03)
    assert len(df) == 100


# Test 2 : vérifier les colonnes
def test_transaction_columns():
    df = generate_transactions(100, 0.03)

    expected_columns = [
        "transaction_id",
        "timestamp",
        "amount",
        "merchant",
        "country",
        "hour",
        "is_fraud"
    ]

    assert list(df.columns) == expected_columns


# Test 3 : vérifier l'unicité des identifiants
def test_unique_transaction_ids():
    df = generate_transactions(100, 0.03)
    assert df["transaction_id"].is_unique


# Test 4 : vérifier les montants positifs
def test_positive_amounts():
    df = generate_transactions(100, 0.03)
    assert (df["amount"] > 0).all()


# Test 5 : vérifier les étiquettes de fraude
def test_fraud_labels():
    df = generate_transactions(100, 0.03)
    assert set(df["is_fraud"].unique()).issubset({0, 1})


# Test 6 : vérifier les heures
def test_valid_hours():
    df = generate_transactions(100, 0.03)
    assert df["hour"].between(0, 23).all()


# Test 7 : vérifier le mode Data Drift
def test_drift_mode():
    df = generate_transactions(1000, 0.03, drift_mode=True)

    new_countries = {"Nigeria", "China", "Russia"}

    assert new_countries.intersection(set(df["country"].unique()))

    assert isinstance(df, pd.DataFrame)