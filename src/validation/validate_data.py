import pandas as pd
from pathlib import Path

from schema import transaction_schema


# ============================================================
# 1. CHEMINS DU PROJET
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = PROJECT_ROOT / "data" / "raw" / "transactions.csv"


# ============================================================
# 2. VALIDATION DES DONNEES
# ============================================================

def validate_transactions():

    print("\n========== VALIDATION DES TRANSACTIONS ==========")

    # Chargement du fichier CSV
    df = pd.read_csv(DATA_FILE)

    print(f"Nombre de transactions : {len(df)}")

    # Application du schéma Pandera
    validated_df = transaction_schema.validate(df)

    print("\nValidation Pandera réussie !")
    print("Toutes les règles de validation sont respectées.")

    return validated_df


# ============================================================
# 3. EXECUTION
# ============================================================

if __name__ == "__main__":

    validate_transactions()