# Projet MLOps — Prédiction du churn

[![CI](https://github.com/montassar1234/projet-mlops-churn/actions/workflows/ci.yml/badge.svg)](https://github.com/montassar1234/projet-mlops-churn/actions/workflows/ci.yml)

Projet étudiant de fin de module MLOps réalisé par **Montassar Zouaghi**. Il transforme un modèle de scoring en service reproductible : versionnement des données, suivi des expériences, API, conteneurisation, tests et monitoring.

Le projet compare une régression logistique et une forêt aléatoire sur le jeu public IBM Telco Customer Churn. Le meilleur modèle est enregistré avec MLflow, exposé par FastAPI et exécuté dans Docker. Evidently produit un rapport de dérive à partir de données simulées.

## Résultats

La régression logistique a été retenue sur la validation avec un F1 de **0,563**. Sur le jeu de test séparé, elle obtient une accuracy de **0,774**, un F1 de **0,530** et une ROC-AUC de **0,833**.

## Architecture

```text
CSV → DVC → entraînement scikit-learn → MLflow / registre
                                      ↓
                              modèle.joblib → FastAPI → Docker
                                                        ↓
                                               logs → Evidently
```

## Installation et lancement

Prérequis : Python 3.11 ou 3.12, Git et Docker. Depuis ce dossier, avec un environnement virtuel activé, exécuter :

```bash
pip install -r requirements.txt
python src/download_data.py
python src/train.py
python -m uvicorn api.main:app --reload
```

Ouvrir http://127.0.0.1:8000/docs puis tester `/predict` avec :

```json
{"tenure": 12, "MonthlyCharges": 70, "Contract": "Month-to-month", "InternetService": "Fiber optic"}
```

## Organisation du dépôt

`src/` contient le téléchargement, l'entraînement, le monitoring et l'export MLflow. `api/` contient le service FastAPI. `tests/` contient les tests unitaires et d'intégration. `data/`, `models/`, `reports/` et `preuves/` contiennent les artefacts nécessaires à la démonstration.

## Versionnement des données

Le fichier `data/churn.csv.dvc` décrit la version des données. Le script de téléchargement vérifie son empreinte avant de l'enregistrer ; il ne remplace pas le fichier existant si la source a changé. Un stockage distant DVC reste nécessaire pour partager le cache via `dvc push` et `dvc pull`.

## Suivi, tests et démonstration

- `mlflow ui --backend-store-uri ./mlruns` : expériences et registre local.
- `python src/monitor.py` : crée `reports/drift.html` à ouvrir dans un navigateur. Le rapport compare les données d'entraînement à un échantillon artificiellement décalé.
- `python src/monitor.py --logs` : compare les prédictions enregistrées par l'API à la référence après au moins 30 requêtes ; interpréter prudemment les petits échantillons.
- `python src/export_results.py` : exporte les expériences MLflow en CSV dans `preuves/`.
- `python -m pytest -q` : tests de l'API.
- La CI télécharge les données vérifiées, entraîne le modèle, exécute les 15 tests, construit l'image Docker et vérifie une prédiction dans le conteneur.
- Après entraînement : `docker build -t churn-api .` puis `docker run -p 8000:8000 churn-api`.

Les prédictions sont enregistrées dans `reports/predictions.csv`. Dans Docker, utiliser un volume pour conserver ces logs. Le suivi local et les fichiers générés ne sont pas envoyés automatiquement sur GitHub. Ce projet pédagogique ne dispose pas de vérités terrain en production : il mesure une dérive de données simulée, pas une baisse réelle des performances.

## Limites connues

Les données sont versionnées avec DVC et vérifiées par empreinte, mais aucun stockage DVC distant n'est configuré. Le monitoring simule une dérive et ne mesure pas une baisse de performance en production, car aucune vérité terrain différée n'est disponible.

## Rapport technique

Le rapport complet est disponible dans `Rapport_technique_MLOps.pdf`.

