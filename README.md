# Détection de fraude bancaire en temps réel

## 1. Présentation du projet

Ce projet consiste à concevoir et développer un système intelligent de détection de transactions bancaires potentiellement frauduleuses en temps réel.

Il repose sur une architecture Big Data associant le traitement de flux, le Machine Learning et les outils MLOps.

L'objectif est d'analyser les transactions, d'estimer leur probabilité de fraude et de générer automatiquement des alertes lorsqu'une transaction est considérée comme suspecte.

Le projet utilise des données synthétiques et constitue une simulation académique d'un système de détection de fraude bancaire.

## 2. Objectifs du projet

- Générer des transactions bancaires synthétiques de manière reproductible.
- Valider la qualité des données avec Pandera.
- Comparer plusieurs modèles de Machine Learning.
- Optimiser les hyperparamètres avec Optuna.
- Versionner les données avec DVC.
- Suivre les expériences et gérer les modèles avec MLflow.
- Détecter les transactions suspectes en temps réel.
- Stocker les alertes dans MySQL.
- Orchestrer le réentraînement avec Apache Airflow.
- Détecter les dérives de données avec Evidently.
- Surveiller les indicateurs avec Prometheus et Grafana.
- Automatiser les tests avec Pytest.

## 3. Architecture technique

Le système repose sur une architecture Lambda composée de deux couches principales.

### 3.1. Batch Layer

Cette couche est consacrée à la préparation des données et à l'entraînement des modèles.

Principaux traitements :

- Génération des transactions synthétiques.
- Validation des données avec Pandera.
- Préparation des variables.
- Entraînement et comparaison des modèles.
- Optimisation des hyperparamètres avec Optuna.
- Suivi des expériences avec MLflow.
- Versionnement des données avec DVC.

### 3.2. Speed Layer

Cette couche permet de traiter les transactions en temps réel.

Flux de traitement :

1. Kafka reçoit les transactions.
2. Spark Structured Streaming consomme les événements.
3. Le modèle enregistré dans MLflow effectue les prédictions.
4. Les transactions suspectes sont transformées en alertes.
5. Les alertes sont envoyées dans Kafka.
6. Un consommateur Kafka les enregistre dans MySQL.

### 3.3. Orchestration et monitoring

- Apache Airflow : orchestration de la validation, de l'entraînement et du suivi MLflow.
- Evidently : détection des dérives entre les données de référence et les nouvelles données.
- Prometheus : collecte des métriques.
- Grafana : visualisation des indicateurs dans un tableau de bord.

## 4. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Développement |
| Apache Kafka | Gestion des flux de transactions |
| Apache Spark | Traitement en streaming |
| Scikit-learn | Machine Learning |
| Pandera | Validation des données |
| Optuna | Optimisation des hyperparamètres |
| MLflow | Suivi des expériences et gestion des modèles |
| DVC | Versionnement des données |
| Apache Airflow | Orchestration |
| MySQL | Stockage des alertes |
| Evidently | Détection du Data Drift |
| Prometheus | Collecte des métriques |
| Grafana | Visualisation |
| Docker | Conteneurisation |
| Pytest | Tests automatisés |

## 5. Organisation du projet

```text
fraud-detection/
│
├── configs/
│   └── config.json
│
├── dags/
│   └── fraud_retraining_dag.py
│
├── data/
│   ├── raw/
│   ├── reference/
│   ├── drift/
│   └── processed/
│
├── models/
│
├── monitoring/
│   └── prometheus/
│       └── prometheus.yml
│
├── reports/
│   ├── model_comparison.json
│   ├── best_model.json
│   ├── data_drift_report.html
│   └── data_drift_report.json
│
├── src/
│   ├── data/
│   ├── features/
│   ├── monitoring/
│   │   ├── detect_drift.py
│   │   └── prometheus_metrics.py
│   ├── streaming/
│   │   ├── producer.py
│   │   ├── consumer.py
│   │   └── mysql_consumer.py
│   ├── training/
│   └── validation/
│
├── tests/
│   ├── test_validation.py
│   ├── test_generation.py
│   ├── test_models.py
│   └── test_drift.py
│
├── .gitignore
├── dvc.yaml
└── README.md
```

## 6. Installation et environnement

Le projet a été développé sous Ubuntu 24.04 avec Python 3.12.

### Cloner le dépôt

```bash
git clone https://github.com/papamina2227-boop/fraud-detection.git
cd fraud-detection
```

### Créer un environnement virtuel

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Installer les dépendances

Installer les bibliothèques nécessaires à partir du fichier de dépendances du projet, si celui-ci est disponible.

Les services Kafka, Spark, MySQL, MLflow, Airflow, Prometheus et Grafana doivent également être configurés avant l'exécution complète du système.

## 7. Exécution des principaux traitements

### Génération des transactions

```bash
python src/data/generate_transactions.py
```

La génération est contrôlée par le fichier `configs/config.json`.

Le paramètre `drift_mode` permet d'activer ou de désactiver la simulation d'une dérive des données.

### Validation des données

```bash
python src/validation/validate_data.py
```

### Entraînement des modèles

```bash
python src/training/train_models.py
```

Deux modèles sont notamment comparés :

- Random Forest
- Gradient Boosting

### Détection du Data Drift

```bash
python src/monitoring/detect_drift.py
```

Les rapports sont générés aux formats HTML et JSON dans le dossier `reports/`.

### Lancement des métriques Prometheus

```bash
python src/monitoring/prometheus_metrics.py
```

Les métriques sont accessibles sur :

`http://localhost:8000/metrics`

### Exécution des tests

```bash
python -m pytest -v
```

## 8. Résultats obtenus

### 8.1. Comparaison des modèles

Les modèles ont été évalués à l'aide de plusieurs métriques adaptées à la classification déséquilibrée.

| Métrique | Random Forest | Gradient Boosting |
|---|---:|---:|
| PR-AUC | 0.3153 | 0.3814 |
| ROC-AUC | 0.9493 | 0.9519 |
| Precision | 0.2619 | 0.1817 |
| Recall | 0.6311 | 0.9426 |
| F1-score | 0.3702 | 0.3046 |

Le Gradient Boosting obtient le meilleur PR-AUC et présente un meilleur rappel.

Il a donc été retenu comme modèle de référence pour le suivi dans MLflow.

### 8.2. Traitement en temps réel

Le pipeline Kafka et Spark Structured Streaming a permis de traiter un lot de 30 transactions.

Deux alertes ont été générées et enregistrées dans MySQL.

### 8.3. Détection de Data Drift

Une comparaison entre les données de référence et les données simulant une dérive a été effectuée avec Evidently.

Résultats :

- 20 000 transactions de référence.
- 20 000 nouvelles transactions.
- 2 variables présentant une dérive.
- Part des variables dérivées : 50 %.
- Variables concernées : `amount` et `country`.

### 8.4. Monitoring

Un tableau de bord Grafana permet de visualiser cinq indicateurs :

- Nombre de transactions analysées.
- Nombre de fraudes détectées.
- État de la détection de dérive.
- Nombre de variables affectées.
- Proportion de variables affectées.

Les métriques actuellement exposées sont issues de la simulation et ne constituent pas encore des compteurs dynamiques alimentés directement par le streaming.

## 9. Orchestration avec Airflow

Un DAG nommé `fraud_detection_retraining` a été développé.

Il comporte trois tâches exécutées successivement :

1. Validation des données.
2. Entraînement des modèles.
3. Suivi et enregistrement dans MLflow.

Le DAG est actuellement déclenché manuellement depuis l'interface Airflow.

## 10. Tests automatisés

Le projet dispose de 24 tests automatisés exécutés avec Pytest.

Ils couvrent notamment :

- La validation des transactions.
- La génération des données.
- Le chargement des modèles.
- Les prédictions et probabilités.
- La présence et la validité des rapports de Data Drift.

Commande :

```bash
python -m pytest -v
```

Résultat obtenu : **24 tests réussis.**

## 11. Versionnement et reproductibilité

Le projet utilise :

- Git et GitHub pour le versionnement du code source.
- DVC pour le versionnement des données.
- MLflow pour le suivi des expériences et la gestion des versions des modèles.

Le projet est organisé de manière à faciliter la reproductibilité des expérimentations.

## 12. Limites et perspectives

Plusieurs améliorations peuvent être envisagées :

- Intégrer les métriques Prometheus directement au traitement Kafka et Spark.
- Automatiser périodiquement la détection de Data Drift.
- Intégrer la détection de dérive au DAG Airflow.
- Ajouter une interface utilisateur pour consulter les transactions et les alertes.
- Améliorer la précision du modèle et réduire les faux positifs.
- Mettre en place un déploiement automatisé avec une pipeline CI/CD.

## 13. Auteur

Projet académique réalisé dans le cadre d'un travail pratique en Big Data et MLOps.

Dépôt GitHub :

https://github.com/papamina2227-boop/fraud-detection