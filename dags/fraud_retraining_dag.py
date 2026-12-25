"""
DAG Airflow : Réentraînement du modèle de détection de fraude.

Pipeline :
Validation Pandera -> Entraînement -> Suivi MLflow
"""

from datetime import datetime, timedelta, timezone

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


# ============================================================
# 1. CONFIGURATION DU PROJET
# ============================================================

PROJECT_DIR = "/home/nata/fraud-detection"
VENV_PYTHON = f"{PROJECT_DIR}/.venv/bin/python"


# ============================================================
# 2. CONFIGURATION DU DAG
# ============================================================

with DAG(
    dag_id="fraud_detection_retraining",

    description="Validation des données et réentraînement des modèles",

    start_date=datetime(2026, 12, 25, tzinfo=timezone.utc),

    schedule=None,

    catchup=False,

    default_args={
        "owner": "fraud-detection",
        "retries": 1,
        "retry_delay": timedelta(minutes=2),
    },

    tags=["fraud", "machine-learning", "mlops"],

) as dag:

    # ========================================================
    # 3. VALIDATION DES DONNEES
    # ========================================================

    validate_data = BashOperator(
        task_id="validate_data",

        bash_command=(
            f"cd {PROJECT_DIR} && "
            f"{VENV_PYTHON} src/validation/validate_data.py"
        ),
    )

    # ========================================================
    # 4. ENTRAINEMENT DES MODELES
    # ========================================================

    train_models = BashOperator(
        task_id="train_models",

        bash_command=(
            f"cd {PROJECT_DIR} && "
            f"{VENV_PYTHON} src/training/train_models.py"
        ),
    )

    # ========================================================
    # 5. SUIVI ET ENREGISTREMENT MLFLOW
    # ========================================================

    track_mlflow = BashOperator(
        task_id="track_mlflow",

        bash_command=(
            f"cd {PROJECT_DIR} && "
            f"{VENV_PYTHON} src/training/track_experiments.py"
        ),
    )

    # ========================================================
    # 6. ORDRE D'EXECUTION
    # ========================================================

    validate_data >> train_models >> track_mlflow