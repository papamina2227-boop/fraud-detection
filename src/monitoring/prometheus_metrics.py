"""
Exposition des métriques de détection de fraude
et de Data Drift avec Prometheus.
"""

from prometheus_client import start_http_server, Gauge, Counter
import time


# ============================================================
# 1. DEFINITION DES METRIQUES
# ============================================================

transactions_total = Counter(
    "fraud_transactions_total",
    "Nombre total de transactions analysées"
)

fraud_alerts_total = Counter(
    "fraud_alerts_total",
    "Nombre total de fraudes détectées"
)

data_drift_detected = Gauge(
    "fraud_data_drift_detected",
    "Indique si une dérive des données a été détectée"
)

drifted_columns = Gauge(
    "fraud_drifted_columns",
    "Nombre de colonnes présentant une dérive"
)

drift_share = Gauge(
    "fraud_drift_share",
    "Proportion de colonnes présentant une dérive"
)


# ============================================================
# 2. INITIALISATION DES METRIQUES
# ============================================================

# Résultats de notre dernière analyse Evidently
transactions_total.inc(20000)
fraud_alerts_total.inc(612)

data_drift_detected.set(1)
drifted_columns.set(2)
drift_share.set(0.5)


# ============================================================
# 3. DEMARRAGE DU SERVEUR PROMETHEUS
# ============================================================

if __name__ == "__main__":

    start_http_server(8000)

    print("Serveur de métriques Prometheus démarré.")
    print("Adresse : http://localhost:8000/metrics")

    while True:
        time.sleep(5)