# Préparation de la soutenance — 10 à 15 minutes

## Pitch de 30 secondes

Notre entreprise fictive souhaite identifier les clients susceptibles de partir. Nous avons construit une chaîne qui entraîne et compare deux modèles, enregistre les expériences, expose le modèle retenu par une API et simule une dérive des données. Le but est de rendre le cycle de vie reproductible et surveillable.

## Déroulement proposé

1. **Contexte et données — 2 min :** expliquer le churn, les 7 043 clients, les quatre variables et le déséquilibre des classes.
2. **Entraînement — 3 min :** présenter les trois jeux, les deux modèles et le F1 de validation. Montrer les runs récents dans MLflow et le registre.
3. **API — 3 min :** ouvrir `/docs`, envoyer l'exemple du README, puis montrer qu'une ancienneté négative est rejetée.
4. **Monitoring — 2 min :** lancer le script de dérive, ouvrir le rapport HTML et expliquer le décalage artificiel des charges mensuelles.
5. **Reproductibilité et limites — 2 à 3 min :** expliquer Git/DVC, les tests, Docker et les étapes encore non vérifiées. Conclure sur l'absence de vérités terrain en production.

## Préparation de la démonstration

Depuis le dossier du projet, dans l'environnement virtuel :

```bash
python src/download_data.py
python src/train.py
mlflow ui --backend-store-uri ./mlruns
```

Dans un second terminal, lancer `uvicorn api.main:app --reload`, puis ouvrir `http://127.0.0.1:8000/docs`. Dans un troisième terminal, lancer `python src/monitor.py` et ouvrir `reports/drift.html`. Préparer des captures de l'interface MLflow et du rapport comme solution de secours en cas de problème de réseau ou d'exécution.

## Questions possibles

**Pourquoi ne pas choisir le modèle avec la meilleure accuracy ?** Les classes sont déséquilibrées. Le F1 prend en compte la précision et le rappel sur les départs ; il aide à évaluer la capacité à identifier les clients qui partent.

**Pourquoi un jeu de validation et un jeu de test ?** La validation sert à choisir le modèle. Le test est gardé de côté pour estimer ses performances après ce choix, sans utiliser les mêmes exemples pour décider et pour évaluer.

**Une dérive détectée signifie-t-elle qu'il faut réentraîner immédiatement ?** Non. Une distribution différente est un signal d'enquête. Il faut vérifier les données et, si possible, mesurer les performances avec des résultats réels avant de décider.

**À quoi servent Git, DVC et MLflow ?** Git suit le code et les métadonnées ; DVC identifie la version des données et peut les synchroniser vers un stockage configuré ; MLflow conserve les expériences et les versions de modèles.

**Que manque-t-il pour une vraie production ?** Des tests plus complets, un stockage partagé, une API sécurisée, des données réellement collectées, des étiquettes différées et un monitoring automatisé. La CI entraîne le modèle et lance les tests ; elle ne remplace pas une validation complète en production.

