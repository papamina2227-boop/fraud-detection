import json
import numpy as np
import pandas as pd

from pathlib import Path


# ============================================================
# 1. CHARGEMENT DE LA CONFIGURATION
# ============================================================

# Récupération du dossier principal du projet
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Lecture du fichier de configuration
CONFIG_PATH = PROJECT_ROOT / "configs" / "config.json"

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    config = json.load(file)


# ============================================================
# 2. PARAMETRES DE GENERATION
# ============================================================

SEED = config["project"]["random_seed"]
N_TRANSACTIONS = config["data"]["n_transactions"]
FRAUD_RATE = config["data"]["fraud_rate"]
OUTPUT_FILE = PROJECT_ROOT / config["data"]["output_file"]

# Générateur aléatoire reproductible
rng = np.random.default_rng(SEED)


# ============================================================
# 3. GENERATION DES TRANSACTIONS
# ============================================================

def generate_transactions(n_transactions, fraud_rate, drift_mode=False):
    """
    Génère des transactions bancaires synthétiques.

    Chaque transaction possède :
    - un identifiant ;
    - une date ;
    - un montant ;
    - un commerçant ;
    - un pays ;
    - une heure ;
    - une étiquette indiquant si elle est frauduleuse.
    """

    # Liste des commerçants et des pays
    merchants = [
        "Amazon",
        "Carrefour",
        "Netflix",
        "Apple",
        "Walmart",
        "Uber",
        "Booking",
        "Steam"
    ]

    countries = [
        "Senegal",
        "France",
        "Morocco",
        "Germany",
        "Spain",
        "United States"
    ]

    # Génération des montants
    amounts = rng.lognormal(
        mean=3.5,
        sigma=1.0,
        size=n_transactions
    )

    # Génération des heures de transaction
    hours = rng.integers(0, 24, size=n_transactions)

    # Attribution des commerçants et des pays
    merchant_values = rng.choice(merchants, size=n_transactions)
    country_values = rng.choice(countries, size=n_transactions)

    # Génération des dates
    dates = pd.date_range(
        start="2025-01-01",
        periods=n_transactions,
        freq="min"
    )

    # Détermination des transactions frauduleuses
    fraud_labels = rng.binomial(
        n=1,
        p=fraud_rate,
        size=n_transactions
    )

    # Les transactions frauduleuses présentent davantage
    # de montants élevés et d'horaires inhabituels.
    fraud_indices = np.where(fraud_labels == 1)[0]

    amounts[fraud_indices] *= rng.uniform(
        2.0,
        5.0,
        size=len(fraud_indices)
    )

    hours[fraud_indices] = rng.choice(
        [0, 1, 2, 3, 4],
        size=len(fraud_indices)
    )

    # Simulation d'une dérive des données
    if drift_mode:

        # Introduction de nouveaux pays
        country_values = rng.choice(
            countries + ["Nigeria", "China", "Russia"],
            size=n_transactions
        )

        # Augmentation générale des montants
        amounts *= rng.uniform(
            1.5,
            3.0,
            size=n_transactions
        )

    # Construction du DataFrame
    transactions = pd.DataFrame({
        "transaction_id": [
            f"TXN_{i:06d}" for i in range(1, n_transactions + 1)
        ],
        "timestamp": dates,
        "amount": amounts.round(2),
        "merchant": merchant_values,
        "country": country_values,
        "hour": hours,
        "is_fraud": fraud_labels
    })

    return transactions


# ============================================================
# 4. EXECUTION DU GENERATEUR
# ============================================================

if __name__ == "__main__":

    # Lecture du mode de génération dans la configuration
    drift_mode = config["data"]["drift_mode"]

    # Génération des transactions
    df = generate_transactions(
        n_transactions=N_TRANSACTIONS,
        fraud_rate=FRAUD_RATE,
        drift_mode=drift_mode
    )

    # Création du dossier de sortie si nécessaire
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Enregistrement des transactions
    df.to_csv(OUTPUT_FILE, index=False)

    # Affichage des résultats
    print("\n========== GENERATION TERMINEE ==========")

    print(f"Nombre de transactions : {len(df)}")

    print(f"Nombre de fraudes : {df['is_fraud'].sum()}")

    print(
        f"Taux de fraude : "
        f"{df['is_fraud'].mean() * 100:.2f}%"
    )

    print(f"Mode Data Drift : {drift_mode}")

    print(f"Fichier généré : {OUTPUT_FILE}")

    print("\nAperçu des transactions :")
    print(df.head())

    print("\nRépartition des classes :")
    print(df["is_fraud"].value_counts())