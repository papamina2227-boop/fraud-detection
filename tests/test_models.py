import joblib
import pandas as pd

from pathlib import Path


# Chemin vers les modèles sauvegardés
PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = PROJECT_ROOT / "models"


# Transaction de test
def get_test_transaction():
    return pd.DataFrame({
        "amount": [150.50],
        "hour": [14],
        "merchant": ["Amazon"],
        "country": ["Morocco"]
    })


# Test 1 : chargement du Random Forest
def test_random_forest_loading():
    model = joblib.load(MODEL_DIR / "random_forest.joblib")
    assert model is not None


# Test 2 : chargement du Gradient Boosting
def test_gradient_boosting_loading():
    model = joblib.load(MODEL_DIR / "gradient_boosting.joblib")
    assert model is not None


# Test 3 : prédiction avec Random Forest
def test_random_forest_prediction():
    model = joblib.load(MODEL_DIR / "random_forest.joblib")
    transaction = get_test_transaction()

    prediction = model.predict(transaction)

    assert len(prediction) == 1
    assert prediction[0] in [0, 1]


# Test 4 : prédiction avec Gradient Boosting
def test_gradient_boosting_prediction():
    model = joblib.load(MODEL_DIR / "gradient_boosting.joblib")
    transaction = get_test_transaction()

    prediction = model.predict(transaction)

    assert len(prediction) == 1
    assert prediction[0] in [0, 1]


# Test 5 : probabilité de fraude avec Random Forest
def test_random_forest_probability():
    model = joblib.load(MODEL_DIR / "random_forest.joblib")
    transaction = get_test_transaction()

    probability = model.predict_proba(transaction)

    assert probability.shape == (1, 2)
    assert 0 <= probability[0][1] <= 1


# Test 6 : probabilité de fraude avec Gradient Boosting
def test_gradient_boosting_probability():
    model = joblib.load(MODEL_DIR / "gradient_boosting.joblib")
    transaction = get_test_transaction()

    probability = model.predict_proba(transaction)

    assert probability.shape == (1, 2)
    assert 0 <= probability[0][1] <= 1