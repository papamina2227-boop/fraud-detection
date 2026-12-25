import pandas as pd
import pytest
import pandera as pa

from src.validation.schema import transaction_schema


# Données de test valides
@pytest.fixture
def valid_transactions():
    return pd.DataFrame({
        "transaction_id": ["TX001", "TX002"],
        "timestamp": ["2026-12-25 10:00:00", "2026-12-25 11:00:00"],
        "amount": [150.50, 250.75],
        "merchant": ["Amazon", "Uber"],
        "country": ["Morocco", "France"],
        "hour": [10, 11],
        "is_fraud": [0, 1]
    })


# Test 1 : accepter des transactions valides
def test_valid_transactions(valid_transactions):
    result = transaction_schema.validate(valid_transactions)
    assert len(result) == 2


# Test 2 : refuser un montant négatif
def test_negative_amount(valid_transactions):
    valid_transactions.loc[0, "amount"] = -50
    with pytest.raises(pa.errors.SchemaError):
        transaction_schema.validate(valid_transactions)


# Test 3 : refuser une heure invalide
def test_invalid_hour(valid_transactions):
    valid_transactions.loc[0, "hour"] = 25
    with pytest.raises(pa.errors.SchemaError):
        transaction_schema.validate(valid_transactions)


# Test 4 : refuser une valeur de fraude invalide
def test_invalid_fraud_value(valid_transactions):
    valid_transactions.loc[0, "is_fraud"] = 2
    with pytest.raises(pa.errors.SchemaError):
        transaction_schema.validate(valid_transactions)


# Test 5 : refuser les identifiants dupliqués
def test_duplicate_transaction_id(valid_transactions):
    valid_transactions.loc[1, "transaction_id"] = "TX001"
    with pytest.raises(pa.errors.SchemaError):
        transaction_schema.validate(valid_transactions)


# Test 6 : refuser une colonne supplémentaire
def test_unexpected_column(valid_transactions):
    valid_transactions["unexpected_column"] = [1, 2]
    with pytest.raises(pa.errors.SchemaError):
        transaction_schema.validate(valid_transactions)