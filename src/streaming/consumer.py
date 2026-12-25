"""
Consommateur Spark Structured Streaming pour la détection
de fraude bancaire en temps réel.

Architecture :
Kafka (transactions) -> Spark -> Modèle MLflow -> Kafka (alertes)
"""

import json
import os
from datetime import datetime, timezone

import mlflow
import mlflow.sklearn
import pandas as pd

from kafka import KafkaProducer
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    DoubleType,
    IntegerType
)


# ============================================================
# 1. CONFIGURATION
# ============================================================

BOOTSTRAP_SERVERS = "localhost:9092"
INPUT_TOPIC = "bank-transactions"
ALERT_TOPIC = "fraud-alerts"

MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
MODEL_URI = "models:/FraudDetection@production"

CONFIDENCE_THRESHOLD = 0.50

CHECKPOINT_DIR = "file:///home/nata/fraud-detection/checkpoints/fraud-stream"


# ============================================================
# 2. STRUCTURE DES TRANSACTIONS JSON
# ============================================================

schema = StructType([
    StructField("transaction_id", StringType(), True),
    StructField("timestamp", StringType(), True),
    StructField("amount", DoubleType(), True),
    StructField("merchant", StringType(), True),
    StructField("country", StringType(), True),
    StructField("hour", IntegerType(), True),
    StructField("is_fraud", IntegerType(), True)
])


# ============================================================
# 3. CHARGEMENT DU MODELE MLflow
# ============================================================

print("Connexion à MLflow...")

mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)

model = mlflow.sklearn.load_model(MODEL_URI)

print("Modèle de production chargé avec succès.")


# ============================================================
# 4. INITIALISATION DU PRODUCTEUR D'ALERTES
# ============================================================

alert_producer = KafkaProducer(
    bootstrap_servers=BOOTSTRAP_SERVERS,
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),
    acks="all",
    retries=3
)


# ============================================================
# 5. TRAITEMENT DE CHAQUE MICRO-BATCH SPARK
# ============================================================

def process_batch(batch_df, batch_id):
    """
    Analyse les transactions reçues dans un micro-batch.
    Calcule leur probabilité de fraude et publie les alertes.
    """

    if batch_df.isEmpty():
        return

    # Conversion du micro-batch en DataFrame Pandas
    transactions = batch_df.toPandas()

    # Variables utilisées par le modèle
    features = transactions[
        ["amount", "hour", "merchant", "country"]
    ]

    # Calcul des probabilités de fraude
    probabilities = model.predict_proba(features)[:, 1]

    # Parcours des résultats
    for index, probability in enumerate(probabilities):

        transaction = transactions.iloc[index]

        if probability >= CONFIDENCE_THRESHOLD:

            alert = {
                "transaction_id": transaction["transaction_id"],
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "amount": float(transaction["amount"]),
                "merchant": transaction["merchant"],
                "country": transaction["country"],
                "fraud_probability": float(probability),
                "prediction": 1,
                "ground_truth": int(transaction["is_fraud"])
            }

            # Publication de l'alerte dans Kafka
            alert_producer.send(ALERT_TOPIC, value=alert)

            print(
                f"ALERTE FRAUDE | "
                f"Transaction : {alert['transaction_id']} | "
                f"Probabilité : {probability:.2%}"
            )

    alert_producer.flush()

    print(
        f"Micro-batch {batch_id} traité : "
        f"{len(transactions)} transactions."
    )


# ============================================================
# 6. INITIALISATION DE SPARK STRUCTURED STREAMING
# ============================================================

spark = (
    SparkSession.builder
    .appName("BankFraudDetectionStreaming")
    .config("spark.sql.shuffle.partitions", "2")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

print("Connexion au topic Kafka :", INPUT_TOPIC)


# ============================================================
# 7. LECTURE DU FLUX KAFKA
# ============================================================

raw_stream = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", BOOTSTRAP_SERVERS)
    .option("subscribe", INPUT_TOPIC)
    .option("startingOffsets", "earliest")
    .load()
)


# ============================================================
# 8. CONVERSION JSON
# ============================================================

transactions_stream = (
    raw_stream
    .select(
        from_json(
            col("value").cast("string"),
            schema
        ).alias("transaction")
    )
    .select("transaction.*")
    .filter(
        col("transaction_id").isNotNull()
        & col("amount").isNotNull()
        & col("hour").isNotNull()
        & col("merchant").isNotNull()
        & col("country").isNotNull()
    )
)


# ============================================================
# 9. DEMARRAGE DU TRAITEMENT CONTINU
# ============================================================

query = (
    transactions_stream.writeStream
    .foreachBatch(process_batch)
    .option("checkpointLocation", CHECKPOINT_DIR)
    .trigger(processingTime="5 seconds")
    .start()
)

print("Streaming démarré. En attente de transactions...")

try:
    query.awaitTermination()

except KeyboardInterrupt:
    print("Arrêt demandé par l'utilisateur.")

finally:
    query.stop()
    alert_producer.close()
    spark.stop()
    print("Streaming arrêté proprement.")
