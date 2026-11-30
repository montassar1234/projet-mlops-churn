# Rapport technique — Pipeline MLOps de prédiction du churn

**Étudiant :** Montassar Zouaghi  
**Module :** MLOps  
**Sujet :** Projet 1 — Pipeline MLOps pour un modèle de scoring  
**Date de rédaction :** 30 novembre 2026

## 1. Contexte et objectif

Le churn désigne le départ d'un client. Dans ce projet, une entreprise fictive souhaite repérer les clients susceptibles de partir, afin de mieux cibler ses actions de fidélisation. La prédiction est une aide à la décision : elle ne prouve pas qu'un client partira et ne remplace pas l'analyse métier.

L'objectif principal du module est de construire une chaîne MLOps reproductible, au-delà de l'entraînement d'un modèle. La solution couvre le suivi des données et des expériences, l'enregistrement du modèle, une API de prédiction, un conteneur Docker, des tests et une simulation de dérive des données.

## 2. Données et exploration

Le projet utilise le jeu public IBM Telco Customer Churn, téléchargé par `src/download_data.py` depuis le dépôt IBM. Il comprend 7 043 lignes et 21 colonnes. La cible `Churn` vaut `Yes` pour 1 869 clients (26,5 %) et `No` pour 5 174 clients (73,5 %). Cette répartition déséquilibrée motive l'utilisation du F1 en complément de l'accuracy : prédire systématiquement « pas de départ » donnerait déjà environ 73,5 % d'accuracy, sans identifier de client à risque.

Pour garder une API simple à expliquer et à utiliser, quatre variables sont retenues : l'ancienneté du client (`tenure`), le montant mensuel (`MonthlyCharges`), le type de contrat (`Contract`) et le type d'accès Internet (`InternetService`). Dans ce jeu de données, ces quatre colonnes ne comportent pas de valeur manquante. Le pipeline prévoit néanmoins une imputation pour gérer d'éventuelles valeurs manquantes lors d'autres entraînements. Les identifiants clients ne sont pas utilisés.

Le fichier est suivi avec DVC : `data/churn.csv.dvc` stocke son empreinte et sa taille, tandis que les données sont conservées dans le cache local DVC. Un stockage distant doit encore être choisi et configuré pour partager ce cache entre machines ; le script de téléchargement permet aussi de récupérer les données. Le dépôt GitHub public suit le code et le fichier de métadonnées DVC : https://github.com/montassar1234/projet-mlops-churn.

Source : https://github.com/IBM/telco-customer-churn-on-icp4d/tree/master/data

## 3. Architecture et choix techniques

La chaîne est volontairement constituée de scripts simples :

```text
Données CSV → DVC → préparation et entraînement scikit-learn
                         ↓                       ↓
                   expériences MLflow → registre et fichier modèle
                                                   ↓
                                             API FastAPI → logs
                                                   ↓
                         données de référence → rapport Evidently
```

- **Pandas** lit les données et sélectionne les colonnes.
- **Scikit-learn** prépare les variables et entraîne les deux modèles.
- **DVC** identifie la version du fichier de données.
- **MLflow** conserve localement les paramètres, les métriques et les artefacts, puis enregistre le modèle retenu dans son registre.
- **FastAPI** valide les entrées et expose un endpoint de prédiction documenté avec Swagger.
- **Docker** décrit l'environnement d'exécution de l'API.
- **Evidently** produit un rapport HTML de dérive sur un jeu simulé.
- **Pytest et GitHub Actions** constituent les tests et leur configuration d'intégration continue.

Le modèle et le rapport sont des fichiers générés localement, exclus de Git. Les expériences MLflow locales ne sont pas synchronisées automatiquement avec un service distant.

## 4. Préparation et entraînement

La cible est convertie en 0 ou 1. Les données sont réparties de façon stratifiée : 60 % pour l'entraînement, 20 % pour la validation et 20 % pour le test. La stratification conserve approximativement la proportion de clients partis dans chaque partie. `random_state=42` rend la séparation et les modèles reproductibles dans un même environnement.

Pour les variables numériques, le pipeline remplace les valeurs manquantes par la médiane puis les standardise. La standardisation facilite notamment l'apprentissage de la régression logistique. Les variables catégorielles sont imputées par la valeur la plus fréquente puis encodées en colonnes indicatrices ; une catégorie inconnue à l'inférence ne provoque pas d'erreur d'encodage. Les transformations sont apprises uniquement sur les données d'entraînement afin d'éviter une fuite d'information.

Deux modèles sont comparés : une régression logistique, facile à interpréter, et une forêt aléatoire, capable de représenter des relations non linéaires. Le choix se fait sur le F1 de validation. Le jeu de test, gardé à part, sert ensuite à évaluer une seule fois le modèle retenu.

## 5. Résultats observés

Résultats du lancement avec séparation entraînement/validation/test :

| Modèle | Accuracy validation | F1 validation | ROC-AUC validation |
| --- | ---: | ---: | ---: |
| Régression logistique | 0,797 | 0,563 | 0,824 |
| Forêt aléatoire | 0,756 | 0,494 | 0,777 |

La régression logistique est retenue car son F1 de validation est supérieur. Sur le jeu de test indépendant, elle obtient une accuracy de **0,774**, un F1 de **0,530** et une ROC-AUC de **0,833**. Ces résultats correspondent à un seul découpage : ils ne garantissent pas les performances sur une autre population. Une validation croisée et l'analyse du compromis précision/rappel seraient utiles avant une utilisation réelle.

Le seuil de décision de l'API est fixé à 0,5. Il pourrait être ajusté selon le coût d'un client manqué et celui d'une action de fidélisation inutile. Les scores de validation sont enregistrés dans MLflow ; le run sélectionné contient aussi les métriques de test. Des essais antérieurs utilisant une autre séparation apparaissent également dans l'historique et ne doivent pas être comparés directement aux résultats ci-dessus.

L'export `preuves/experiences_mlflow.csv` fournit les identifiants, paramètres et métriques des runs locaux. Le modèle sélectionné est aussi visible dans le registre MLflow. L'export contient également les premiers essais, réalisés avant la séparation de validation finale.

## 6. API, tests et déploiement

L'API propose `GET /health` et `POST /predict`. Une requête de prédiction contient les quatre variables retenues. Pydantic vérifie les champs, les valeurs numériques et les catégories autorisées ; une entrée invalide renvoie une erreur HTTP 422. Si le fichier modèle est absent, l'API renvoie une erreur 503. La réponse contient la classe prédite et la probabilité estimée. Chaque prédiction valide est journalisée avec son horodatage et ses caractéristiques dans `reports/predictions.csv`.

Une requête locale avec 12 mois d'ancienneté, 70 de charges mensuelles, un contrat mensuel et la fibre a retourné une réponse HTTP 200 lors d'un test. Quatre tests automatisés vérifient l'endpoint de santé, le rejet d'une entrée invalide, l'absence de modèle et une prédiction avec journalisation à l'aide d'un faux modèle. Ils passent localement et dans GitHub Actions. Une prédiction avec le vrai modèle dans la CI reste à ajouter.

Le Dockerfile décrit une image Python et lance Uvicorn. Il faut d'abord entraîner le modèle afin que le dossier `models/` existe au moment de la construction. L'image a été construite et une prédiction a été obtenue dans un conteneur local : HTTP 200, classe 1 et probabilité 0,608 pour l'exemple ci-dessus. Un volume Docker est nécessaire pour conserver les logs après suppression du conteneur. Le workflow GitHub Actions a exécuté les tests avec succès sur une machine distante.

## 7. Monitoring et dérive

Le script `src/monitor.py` utilise les données d'entraînement comme référence. Il prélève ensuite un échantillon reproductible et ajoute artificiellement 40 aux charges mensuelles. Evidently compare les distributions et génère `reports/drift.html`. Ce scénario illustre la détection d'un changement de données ; il ne représente pas un véritable flux de production.

Le mode `python src/monitor.py --logs` permet aussi de comparer les requêtes journalisées à la référence, à partir de 30 prédictions. Ce seuil permet une première démonstration, mais un petit échantillon reste peu fiable et le calcul n'est pas planifié automatiquement. Aucune vérité terrain différée n'est disponible : le projet ne mesure donc pas l'évolution réelle du F1 en production. Une évolution consisterait à ajouter les étiquettes réelles lorsqu'elles deviennent disponibles.

En cas de dérive, la réponse proposée est de vérifier d'abord la qualité et la provenance des nouvelles données, puis d'évaluer le modèle sur des données récentes étiquetées. Si une dégradation est confirmée, un réentraînement et une validation précéderaient tout remplacement du modèle. Une dérive seule ne prouve pas une baisse de performance.

## 8. Difficultés, limites et améliorations

Sur la machine de développement, une version récente de SciPy a été bloquée par une politique Windows. La version 1.14.1 a permis l'entraînement et a été fixée dans les dépendances. Une incompatibilité entre DVC et une version de `pathspec` a aussi été résolue en fixant `pathspec` à 0.12.1.

Les principales limites sont la sélection de quatre variables seulement, l'absence de validation croisée, l'absence de données réellement collectées en production et le stockage local des artefacts. Pour un usage plus avancé, il faudrait renforcer les tests, gérer les accès aux données et aux modèles, sécuriser l'API, configurer des stockages partagés et automatiser le monitoring. Les journaux de prédiction doivent être traités avec précaution s'ils contiennent des données clients réelles.

## 9. Conclusion

Le projet démontre un cycle MLOps pédagogique : version des données, entraînement reproductible, comparaison et suivi des modèles, exposition par API et simulation de dérive. La partie locale, le conteneur et la CI ont été exécutés, et le modèle a été évalué sur un jeu de test séparé. Un stockage DVC partagé et le monitoring automatisé restent des améliorations possibles.

