"""
Détection de Data Drift avec Evidently.

Comparaison :
Données de référence -> Nouvelles données avec dérive.
"""

import json
from pathlib import Path

import pandas as pd

from evidently.report import Report
from evidently.metric_preset import DataDriftPreset
from evidently.pipeline.column_mapping import ColumnMapping


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REFERENCE_FILE = (
    PROJECT_ROOT / "data/reference/reference_transactions.csv"
)

DRIFT_FILE = (
    PROJECT_ROOT / "data/drift/drift_transactions.csv"
)

REPORT_DIR = PROJECT_ROOT / "reports"

HTML_REPORT = REPORT_DIR / "data_drift_report.html"
JSON_REPORT = REPORT_DIR / "data_drift_report.json"


# ============================================================
# 2. CHARGEMENT DES DONNEES
# ============================================================

def detect_drift():

    print("\n========== DETECTION DE DATA DRIFT ==========")

    reference_data = pd.read_csv(REFERENCE_FILE)
    current_data = pd.read_csv(DRIFT_FILE)

    print(f"Données de référence : {len(reference_data)} lignes")
    print(f"Nouvelles données : {len(current_data)} lignes")


    # ========================================================
    # 3. CONFIGURATION DES VARIABLES
    # ========================================================

    column_mapping = ColumnMapping()

    column_mapping.numerical_features = [
        "amount",
        "hour"
    ]

    column_mapping.categorical_features = [
        "merchant",
        "country"
    ]


    # ========================================================
    # 4. COMPARAISON AVEC EVIDENTLY
    # ========================================================

    report = Report(
        metrics=[
            DataDriftPreset()
        ]
    )

    report.run(
        reference_data=reference_data,
        current_data=current_data,
        column_mapping=column_mapping
    )


    # ========================================================
    # 5. SAUVEGARDE DES RAPPORTS
    # ========================================================

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report.save_html(str(HTML_REPORT))

    report_results = report.as_dict()

    with open(JSON_REPORT, "w", encoding="utf-8") as file:
        json.dump(
            report_results,
            file,
            indent=4,
            ensure_ascii=False,
            default=str
        )


    # ========================================================
    # 6. AFFICHAGE DES RESULTATS
    # ========================================================

    def find_value(data, key):

        if isinstance(data, dict):

            if key in data:
                return data[key]

            for value in data.values():
                result = find_value(value, key)

                if result is not None:
                    return result

        elif isinstance(data, list):

            for item in data:
                result = find_value(item, key)

                if result is not None:
                    return result

        return None

    dataset_drift = find_value(
        report_results,
        "dataset_drift"
    )

    drifted_columns = find_value(
        report_results,
        "number_of_drifted_columns"
    )

    drift_share = find_value(
        report_results,
        "share_of_drifted_columns"
    )

    print("\n========== RESULTATS ==========")

    print(f"Dérive globale détectée : {dataset_drift}")
    print(f"Nombre de colonnes dérivées : {drifted_columns}")
    print(f"Part des colonnes dérivées : {drift_share}")

    print("\nRapports générés :")
    print(HTML_REPORT)
    print(JSON_REPORT)


# ============================================================
# 7. EXECUTION
# ============================================================

if __name__ == "__main__":
    detect_drift()