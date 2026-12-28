import json
import os
import joblib
import pandas as pd

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.utils.class_weight import compute_sample_weight

from sklearn.metrics import (
    average_precision_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)


# Chemins du projet
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = Path(
    os.getenv(
        "FRAUD_DATA_PATH",
        str(PROJECT_ROOT / "data" / "raw" / "transactions.csv")
    )
)
MODEL_DIR = PROJECT_ROOT / "models"
REPORT_DIR = PROJECT_ROOT / "reports"

MODEL_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)


# Chargement des données
print("\n========== CHARGEMENT DES DONNEES ==========")

df = pd.read_csv(DATA_FILE)

print(f"Nombre de transactions : {len(df)}")
print(f"Nombre de fraudes : {df['is_fraud'].sum()}")
print(f"Taux de fraude : {df['is_fraud'].mean() * 100:.2f} %")


# Séparation des variables explicatives et de la cible
X = df[["amount", "hour", "merchant", "country"]]
y = df["is_fraud"]

numeric_features = ["amount", "hour"]
categorical_features = ["merchant", "country"]


# Préparation des variables
preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", StandardScaler(), numeric_features),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore", sparse_output=False),
            categorical_features
        )
    ]
)


# Séparation entraînement / test
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

sample_weights = compute_sample_weight(
    class_weight="balanced",
    y=y_train
)

print(f"\nDonnées d'entraînement : {len(X_train)}")
print(f"Données de test : {len(X_test)}")


# Modèles à comparer
models = {
    "Random Forest": RandomForestClassifier(
        n_estimators=150,
        max_depth=12,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=100,
        learning_rate=0.08,
        max_depth=3,
        random_state=42
    )
}


results = []


# Entraînement et évaluation
for model_name, classifier in models.items():

    print(f"\n========== {model_name.upper()} ==========")

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", classifier)
    ])

    pipeline.fit(
        X_train,
        y_train,
        model__sample_weight=sample_weights
    )

    # Prédictions
    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    # Métriques
    metrics = {
        "model": model_name,
        "pr_auc": average_precision_score(y_test, y_proba),
        "roc_auc": roc_auc_score(y_test, y_proba),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall": recall_score(y_test, y_pred, zero_division=0),
        "f1_score": f1_score(y_test, y_pred, zero_division=0)
    }

    for metric, value in metrics.items():
        if metric != "model":
            print(f"{metric.upper()} : {value:.4f}")

    print("\nMatrice de confusion :")
    print(confusion_matrix(y_test, y_pred))

    results.append(metrics)

    # Sauvegarde du modèle
    model_filename = model_name.lower().replace(" ", "_") + ".joblib"

    joblib.dump(
        pipeline,
        MODEL_DIR / model_filename
    )


# Comparaison des modèles
results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="pr_auc",
    ascending=False
)

print("\n========== COMPARAISON DES MODELES ==========")
print(results_df.to_string(index=False))


# Sélection du meilleur modèle
best_model_name = results_df.iloc[0]["model"]

print(f"\nMeilleur modèle : {best_model_name}")

# Sauvegarde des résultats
results_df.to_json(
    REPORT_DIR / "model_comparison.json",
    orient="records",
    indent=4
)

with open(REPORT_DIR / "best_model.json", "w") as file:
    json.dump(
        {"best_model": best_model_name},
        file,
        indent=4
    )

print("\nRésultats enregistrés dans le dossier reports/.")
print("Entraînement terminé avec succès !")