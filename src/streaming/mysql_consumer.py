"""
Consommateur Kafka pour le stockage des alertes
de fraude bancaire dans MySQL.

Architecture :
Kafka (fraud-alerts) -> Python -> MySQL
"""

import json
import logging
from datetime import datetime

import mysql.connector
from kafka import KafkaConsumer
from mysql.connector import IntegrityError


# ============================================================
# 1. CONFIGURATION
# ============================================================

BOOTSTRAP_SERVERS = "localhost:9092"
ALERT_TOPIC = "fraud-alerts"

DB_CONFIG = {
    "host": "localhost",
    "user": "fraud_user",
    "password": "FraudProject2026!",
    "database": "fraud_detection"
}


# ============================================================
# 2. CONFIGURATION DES LOGS
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ============================================================
# 3. CONNEXION A MYSQL
# ============================================================

def connect_to_mysql():

    connection = mysql.connector.connect(**DB_CONFIG)

    logging.info("Connexion à MySQL réussie.")

    return connection


# ============================================================
# 4. INSERTION DES ALERTES
# ============================================================

def save_alert(connection, alert):

    cursor = connection.cursor()

    query = """
        INSERT INTO fraud_alerts (
            transaction_id,
            detection_timestamp,
            amount,
            merchant,
            country,
            fraud_probability,
            prediction,
            ground_truth
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        alert["transaction_id"],
        datetime.fromisoformat(alert["timestamp"]).replace(tzinfo=None),
        alert["amount"],
        alert["merchant"],
        alert["country"],
        alert["fraud_probability"],
        alert["prediction"],
        alert["ground_truth"]
    )

    try:

        cursor.execute(query, values)
        connection.commit()

        logging.info(
            "Alerte enregistrée : %s",
            alert["transaction_id"]
        )

    except IntegrityError:

        connection.rollback()

        logging.warning(
            "Alerte déjà enregistrée : %s",
            alert["transaction_id"]
        )

    finally:

        cursor.close()


# ============================================================
# 5. CONSOMMATEUR KAFKA
# ============================================================

consumer = KafkaConsumer(
    ALERT_TOPIC,
    bootstrap_servers=BOOTSTRAP_SERVERS,
    value_deserializer=lambda value: json.loads(
        value.decode("utf-8")
    ),
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="mysql-alert-consumer"
)


# ============================================================
# 6. TRAITEMENT DES ALERTES
# ============================================================

def main():

    connection = connect_to_mysql()

    logging.info("En attente des alertes Kafka...")

    try:

        for message in consumer:

            alert = message.value

            logging.info(
                "Alerte reçue : %s",
                alert["transaction_id"]
            )

            save_alert(connection, alert)

    except KeyboardInterrupt:

        logging.info("Arrêt demandé par l'utilisateur.")

    finally:

        consumer.close()
        connection.close()

        logging.info("Consommateur Kafka et connexion MySQL fermés.")


# ============================================================
# 7. EXECUTION
# ============================================================

if __name__ == "__main__":
    main()