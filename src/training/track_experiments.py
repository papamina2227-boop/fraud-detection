import json
import os
import joblib
import mlflow
import mlflow.sklearn

import pandas as pd

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score
)
from mlflow.tracking import MlflowClient


# --------------------------------------------------
# 1. Configuration MLflow
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[2]

mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("Bank-Fraud-Detection")

client = MlflowClient()

# --------------------------------------------------
# 2. Chargement des données
# --------------------------------------------------

data_path = Path(
    os.getenv(
        "FRAUD_DATA_PATH",
        str(ROOT_DIR / "data/raw/transactions.csv")
    )
)

df = pd.read_csv(data_path)

X = df[["amount", "hour", "merchant", "country"]]
y = df["is_fraud"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# --------------------------------------------------
# 3. Chargement des modèles entraînés
# --------------------------------------------------

models = {
    "Random Forest": ROOT_DIR / "models/random_forest.joblib",
    "Gradient Boosting": ROOT_DIR / "models/gradient_boosting.joblib"
}

results = {}

# --------------------------------------------------
# 4. Enregistrement des expériences
# --------------------------------------------------

for model_name, model_path in models.items():

    print(f"\nÉvaluation : {model_name}")

    model = joblib.load(model_path)

    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    metrics = {
        "pr_auc": average_precision_score(y_test, y_proba),
        "roc_auc": roc_auc_score(y_test, y_proba),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall": recall_score(y_test, y_pred, zero_division=0),
        "f1_score": f1_score(y_test, y_pred, zero_division=0)
    }

    with mlflow.start_run(run_name=model_name) as run:

        mlflow.log_param("model_name", model_name)
        mlflow.log_param("test_size", 0.20)
        mlflow.log_param("random_state", 42)

        mlflow.log_metrics(metrics)

        mlflow.sklearn.log_model(
            sk_model=model,
            artifact_path="model"
        )

        mlflow.set_tag("project", "Bank Fraud Detection")

        results[model_name] = {
            "run_id": run.info.run_id,
            "pr_auc": metrics["pr_auc"]
        }

    print("Métriques :", metrics)

# --------------------------------------------------
# 5. Sélection du meilleur modèle
# --------------------------------------------------

best_model_name = max(
    results,
    key=lambda name: results[name]["pr_auc"]
)

best_model = results[best_model_name]

print("\nMeilleur modèle :", best_model_name)
print("PR-AUC :", round(best_model["pr_auc"], 4))

# --------------------------------------------------
# 6. Quality Gate
# --------------------------------------------------

minimum_pr_auc = 0.30

print("\nSeuil minimal PR-AUC :", minimum_pr_auc)

if best_model["pr_auc"] >= minimum_pr_auc:

    print("Quality Gate : VALIDÉ")

    model_name = "FraudDetection"

    # Enregistrement dans le Model Registry
    model_uri = f"runs:/{best_model['run_id']}/model"

    registered_model = mlflow.register_model(
        model_uri=model_uri,
        name=model_name
    )

    # Attribution de l'alias production
    client.set_registered_model_alias(
        name=model_name,
        alias="production",
        version=registered_model.version
    )

    print("\nModèle enregistré :", model_name)
    print("Version :", registered_model.version)
    print("Alias : production")

else:

    print("Quality Gate : REFUSÉ")
    print("Aucun modèle ne sera promu en production.")

# --------------------------------------------------
# 7. Résumé final
# --------------------------------------------------

print("\n========== RÉSUMÉ MLflow ==========")

for name, result in results.items():
    print(
        f"{name} : PR-AUC = {result['pr_auc']:.4f}"
    )

print("\nExpérience : Bank-Fraud-Detection")
print("Suivi MLflow : http://127.0.0.1:5000")
