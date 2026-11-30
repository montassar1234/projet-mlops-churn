# Projet MLOps : prédiction du churn

Le projet compare deux modèles sur les données publiques IBM Telco Customer Churn. Il suit les expériences avec MLflow, expose le modèle retenu via FastAPI et simule une dérive avec Evidently.

## Installation et lancement

Prérequis : Python 3.11 ou 3.12, Git et Docker. Depuis ce dossier, avec un environnement virtuel activé, exécuter :

```bash
pip install -r requirements.txt
python src/download_data.py && python src/train.py
uvicorn api.main:app --reload
```

Ouvrir http://127.0.0.1:8000/docs puis tester `/predict` avec :

```json
{"tenure": 12, "MonthlyCharges": 70, "Contract": "Month-to-month", "InternetService": "Fiber optic"}
```

## Versionnement des données

Le fichier `data/churn.csv.dvc` décrit la version des données. Le script de téléchargement vérifie son empreinte avant de l'enregistrer ; il ne remplace pas le fichier existant si la source a changé. Un stockage distant DVC reste nécessaire pour partager le cache via `dvc push` et `dvc pull`.

## Suivi, tests et démonstration

- `mlflow ui --backend-store-uri ./mlruns` : expériences et registre local.
- `python src/monitor.py` : crée `reports/drift.html` à ouvrir dans un navigateur. Le rapport compare les données d'entraînement à un échantillon artificiellement décalé.
- `python src/monitor.py --logs` : compare les prédictions enregistrées par l'API à la référence après au moins 30 requêtes ; interpréter prudemment les petits échantillons.
- `python src/export_results.py` : exporte les expériences MLflow en CSV dans `preuves/`.
- `python -m pytest -q` : tests de l'API.
- La CI télécharge les données vérifiées, entraîne le modèle et teste notamment 30 prédictions suivies d'un rapport de monitoring ; le test d'intégration est ignoré si le modèle n'a pas encore été entraîné localement.
- Après entraînement : `docker build -t churn-api .` puis `docker run -p 8000:8000 churn-api`.

Les prédictions sont enregistrées dans `reports/predictions.csv`. Dans Docker, utiliser un volume pour conserver ces logs. Le suivi local et les fichiers générés ne sont pas envoyés automatiquement sur GitHub. Ce projet pédagogique ne dispose pas de vérités terrain en production : il mesure une dérive de données simulée, pas une baisse réelle des performances.

## Anti-sèche pour l'oral

**Pitch :** Nous prédisons le départ de clients et suivons le cycle de vie du modèle, de l'entraînement reproductible à son déploiement et à la surveillance des données.

**Démarche :** données clients → séparation entraînement/validation/test → comparaison de deux modèles sur la validation → évaluation finale sur le test → suivi MLflow → API Docker → rapport de dérive Evidently.

1. **Pourquoi séparer les données ?** Pour mesurer les performances sur des clients non utilisés pour entraîner le modèle.
2. **Pourquoi le F1 ?** Il équilibre précision et rappel pour la classe des clients qui partent ; le seuil peut être adapté au coût métier.
3. **Une dérive signifie-t-elle que le modèle est mauvais ?** Non. Elle signale un changement des données ; il faut aussi obtenir les résultats réels pour mesurer les performances.

