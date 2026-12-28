"""
DAG Airflow : Détection de fraude bancaire avec réentraînement conditionnel.

Pipeline :
Validation Pandera
    -> Détection du Data Drift avec Evidently
    -> Décision conditionnelle
    -> Réentraînement si dérive détectée
    -> Suivi et enregistrement MLflow
"""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.python import BranchPythonOperator
from airflow.providers.standard.operators.empty import EmptyOperator


# ============================================================
# 1. CONFIGURATION DU PROJET
# ============================================================

PROJECT_DIR = Path("/home/nata/fraud-detection")
VENV_PYTHON = PROJECT_DIR / ".venv/bin/python"

DRIFT_REPORT = PROJECT_DIR / "reports/data_drift_report.json"


# ============================================================
# 2. DECISION CONDITIONNELLE
# ============================================================

def choose_retraining():

    print("========== DECISION DE REENTRAINEMENT ==========")

    if not DRIFT_REPORT.exists():
        raise FileNotFoundError(
            f"Rapport Evidently introuvable : {DRIFT_REPORT}"
        )

    with DRIFT_REPORT.open(encoding="utf-8") as file:
        report = json.load(file)

    # Lecture de la métrique principale Evidently
    drift_result = None

    for metric in report.get("metrics", []):
        if metric.get("metric") == "DatasetDriftMetric":
            drift_result = metric.get("result", {})
            break

    if drift_result is None:
        raise ValueError(
            "DatasetDriftMetric introuvable dans le rapport Evidently."
        )

    dataset_drift = drift_result.get("dataset_drift")

    drifted_columns = drift_result.get(
        "number_of_drifted_columns"
    )

    drift_share = drift_result.get(
        "share_of_drifted_columns"
    )

    if not isinstance(dataset_drift, bool):
        raise ValueError(
            "La valeur dataset_drift est absente ou invalide."
        )

    print(f"Dérive globale : {dataset_drift}")
    print(f"Colonnes affectées : {drifted_columns}")
    print(f"Part des colonnes affectées : {drift_share}")

    if dataset_drift:
        print("DECISION : REENTRAINEMENT NECESSAIRE")
        return "train_models"

    print("DECISION : AUCUN REENTRAINEMENT NECESSAIRE")
    return "skip_retraining"


# ============================================================
# 3. DEFINITION DU DAG
# ============================================================

with DAG(
    dag_id="fraud_detection_retraining",

    description=(
        "Validation, détection de Data Drift "
        "et réentraînement conditionnel avec MLflow"
    ),

    start_date=datetime(2026, 12, 25, tzinfo=timezone.utc),

    schedule="@daily",

    catchup=False,

    default_args={
        "owner": "fraud-detection",
        "retries": 1,
        "retry_delay": timedelta(minutes=2),
    },

    tags=["fraud", "machine-learning", "mlops", "data-drift"],

) as dag:

    # ========================================================
    # 4. VALIDATION DES DONNEES
    # ========================================================

    validate_data = BashOperator(
        task_id="validate_data",

        bash_command=(
            f"cd {PROJECT_DIR} && "
            f"{VENV_PYTHON} src/validation/validate_data.py"
        ),
    )

    # ========================================================
    # 5. DETECTION DU DATA DRIFT
    # ========================================================

    detect_data_drift = BashOperator(
        task_id="detect_data_drift",

        bash_command=(
            f"cd {PROJECT_DIR} && "
            f"{VENV_PYTHON} src/monitoring/detect_drift.py"
        ),
    )

    # ========================================================
    # 6. DECISION CONDITIONNELLE
    # ========================================================

    decide_retraining = BranchPythonOperator(
        task_id="decide_retraining",

        python_callable=choose_retraining,
    )

    # ========================================================
    # 7. REENTRAINEMENT DES MODELES
    # ========================================================

    train_models = BashOperator(
        task_id="train_models",
        bash_command=(
            f"cd {PROJECT_DIR} && "
            f"{VENV_PYTHON} src/training/train_models.py"
        ),
        env={
            "FRAUD_DATA_PATH": str(
                PROJECT_DIR / "data" / "drift" / "drift_transactions.csv"
            )
        },
        append_env=True,
    )

    # ========================================================
    # 8. SUIVI ET ENREGISTREMENT MLFLOW
    # ========================================================

    track_mlflow = BashOperator(
        task_id="track_mlflow",
        bash_command=(
            f"cd {PROJECT_DIR} && "
            f"{VENV_PYTHON} src/training/track_experiments.py"
        ),
        env={
            "FRAUD_DATA_PATH": str(
                PROJECT_DIR / "data" / "drift" / "drift_transactions.csv"
            )
        },
        append_env=True,
    )

    # ========================================================
    # 9. BRANCHE SANS REENTRAINEMENT
    # ========================================================

    skip_retraining = EmptyOperator(
        task_id="skip_retraining"
    )

    # ========================================================
    # 10. FIN DU DAG
    # ========================================================

    finish = EmptyOperator(
        task_id="finish",
        trigger_rule="none_failed_min_one_success",
    )

    # ========================================================
    # 11. ORDRE D'EXECUTION
    # ========================================================

    validate_data >> detect_data_drift >> decide_retraining

    decide_retraining >> train_models >> track_mlflow >> finish

    decide_retraining >> skip_retraining >> finish
