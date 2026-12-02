# Résultats de recette QA

## Vérifications réalisées

- `pip check` : aucune dépendance cassée détectée dans l'environnement local.
- `pytest` : 15 tests réussis localement, comprenant validation des entrées, absence de modèle, prédiction et journalisation, comparaison de données stables et décalées, et intégration du vrai modèle avec 30 prédictions et le monitoring.
- GitHub Actions : téléchargement vérifié, entraînement, 15 tests, construction Docker et prédiction dans le conteneur réussissent sur Linux. [Voir l'exécution](https://github.com/montassar1234/projet-mlops-churn/actions/runs/46524178473).
- DVC : `dvc status` confirme que les données locales suivies sont à jour.
- Réentraînement dans un dossier temporaire indépendant : deux modèles entraînés, modèle retenu enregistré dans MLflow, F1 test 0,5295858 et ROC-AUC 0,8326991. Les probabilités calculées sur la référence sont identiques au modèle local existant (différence maximale 0).
- Docker : l'image allégée a été construite et une prédiction HTTP a réussi dans GitHub Actions. Le 2 décembre 2026, l'image a aussi été reconstruite localement et le conteneur a répondu correctement à `/health` et `/predict`. Le démarrage de Docker Desktop a été rétabli en désactivant son composant Model Runner, non utilisé par ce projet.

## Limites de la recette

- Les tests ne prouvent pas un fonctionnement parfait dans tous les cas et ne constituent pas une validation de sécurité ou de performance en production.
- Le stockage distant DVC n'est pas configuré ; les données sont récupérables via le script de téléchargement.
- Le test d'intégration utilise un modèle réel, mais des requêtes simulées. La CI réentraîne ce modèle avant les tests.
- Le rapport Evidently du projet simule une dérive ; les performances en production ne sont pas mesurées faute d'étiquettes réelles. Le mode sur logs a été vérifié avec 30 requêtes simulées, pas avec du trafic réel.
- Des avertissements de dépréciation apparaissent dans des dépendances ; ils ne font pas échouer les tests actuels.

