# Détection de fraude bancaire en temps réel

## 1. Présentation du projet

Ce projet consiste à concevoir et à développer un système intelligent de détection de transactions bancaires frauduleuses en temps réel.

L'objectif est d'identifier les transactions suspectes en moins de deux secondes grâce à une architecture Big Data combinant le traitement de flux, le Machine Learning et le monitoring.

## 2. Objectifs

- Générer des transactions bancaires synthétiques de manière reproductible.
- Détecter les transactions potentiellement frauduleuses.
- Comparer plusieurs modèles de Machine Learning.
- Gérer le déséquilibre entre les transactions normales et frauduleuses.
- Versionner les données et les modèles.
- Déployer le modèle validé pour effectuer des prédictions en temps réel.
- Détecter les dérives de données (Data Drift).
- Visualiser les alertes et les performances du système.

## 3. Architecture technique

Le projet repose sur une architecture Lambda composée de deux couches :

### Speed Layer
- Kafka : réception des transactions en temps réel.
- Spark Structured Streaming : traitement des flux.
- MLflow Model Registry : récupération du modèle de production.
- MySQL : stockage des transactions et des alertes.

### Batch Layer
- Génération et préparation des données.
- Validation des données avec Pandera.
- Entraînement et comparaison des modèles.
- Optimisation des hyperparamètres avec Optuna.
- Suivi des expériences et gestion des modèles avec MLflow.
- Versionnement des données avec DVC.

### Orchestration et monitoring
- Apache Airflow : orchestration des traitements et du réentraînement.
- Evidently : surveillance de la dérive des données.
- Prometheus : collecte des métriques.
- Grafana : visualisation des indicateurs et des alertes.

## 4. Technologies utilisées

- Python
- Apache Kafka
- Apache Spark
- Scikit-learn
- Pandera
- Optuna
- MLflow
- DVC
- Apache Airflow
- MySQL
- Evidently
- Prometheus
- Grafana
- Docker

## 5. Organisation du projet

```text
fraud-detection/
├── configs/
├── dags/
├── data/
│   ├── raw/
│   └── processed/
├── docker/
├── grafana/
│   └── provisioning/
│       └── dashboards/
├── models/
├── reports/
├── scripts/
├── src/
│   ├── data/
│   ├── features/
│   ├── monitoring/
│   ├── streaming/
│   ├── training/
│   └── validation/
├── tests/
├── .gitignore
└── README.md
```

## 6. Reproductibilité

Les expériences seront réalisées avec des paramètres contrôlés et des graines aléatoires fixes afin de garantir la reproductibilité des résultats.

Les données seront versionnées avec DVC et le code source avec Git.

## 7. Indicateurs d'évaluation

Les modèles seront évalués notamment avec :

- Precision
- Recall
- F1-score
- PR-AUC
- Matrice de confusion

Une règle de validation (Quality Gate) permettra de contrôler la qualité minimale d'un modèle avant sa promotion en production.

## 8. État du projet

Projet en cours de développement.