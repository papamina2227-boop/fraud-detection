"""
Producteur Kafka pour la détection de fraude bancaire.

Ce script lit les transactions synthétiques et les envoie
progressivement vers le topic Kafka bank-transactions.
"""

import json
import time
import uuid
from datetime import datetime, timezone

import pandas as pd
from kafka import KafkaProducer


# Configuration Kafka
BOOTSTRAP_SERVERS = "localhost:9092"
TOPIC = "bank-transactions"

# Fichier contenant les transactions synthétiques
DATA_FILE = "data/raw/transactions.csv"

# Nombre de transactions à envoyer
N_TRANSACTIONS = 30

# Délai entre deux transactions (en secondes)
DELAY = 1


def create_producer():
    """Initialise le producteur Kafka."""
    return KafkaProducer(
        bootstrap_servers=BOOTSTRAP_SERVERS,
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        acks="all",
        retries=3
    )


def main():
    """Lit les données et envoie les transactions à Kafka."""

    print("Chargement des transactions...")
    data = pd.read_csv(DATA_FILE)

    producer = create_producer()

    print(f"Envoi de {N_TRANSACTIONS} transactions vers Kafka...")
    print(f"Topic : {TOPIC}")

    try:
        # Sélectionner les transactions à envoyer
        transactions = data.sample(
            n=min(N_TRANSACTIONS, len(data)),
            random_state=42
        )

        for _, row in transactions.iterrows():

            # Construire un événement de transaction
            transaction = {
                "transaction_id": str(uuid.uuid4()),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "amount": float(row["amount"]),
                "merchant": str(row["merchant"]),
                "country": str(row["country"]),
                "hour": int(row["hour"]),
                # Vérité terrain conservée pour l'évaluation,
                # mais elle ne sera pas utilisée comme variable du modèle.
                "is_fraud": int(row["is_fraud"])
            }

            # Envoyer la transaction vers Kafka
            producer.send(TOPIC, value=transaction)
            producer.flush()

            print(
                f"Transaction envoyée : "
                f"{transaction['transaction_id']} | "
                f"Montant : {transaction['amount']:.2f} | "
                f"Pays : {transaction['country']}"
            )

            time.sleep(DELAY)

    finally:
        producer.close()
        print("\nEnvoi terminé. Producteur Kafka fermé.")


if __name__ == "__main__":
    main()
