from pathlib import Path
import json
import pandas as pd
import mlflow
import mlflow.sklearn
from sklearn.compose import ColumnTransformer
from sklearn.base import clone
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["tenure", "MonthlyCharges", "Contract", "InternetService"]


def main():
    data = pd.read_csv(ROOT / "data" / "churn.csv")
    X = data[FEATURES]
    y = (data["Churn"] == "Yes").astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    # Le jeu de test reste à part pour évaluer le modèle choisi une seule fois.
    X_train, X_val, y_train, y_val = train_test_split(
        X_train, y_train, test_size=0.25, stratify=y_train, random_state=42
    )
    numeric = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    categorical = Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                            ("encode", OneHotEncoder(handle_unknown="ignore"))])
    preprocessing = ColumnTransformer([("num", numeric, FEATURES[:2]),
                                       ("cat", categorical, FEATURES[2:])])
    mlflow.set_tracking_uri((ROOT / "mlruns").as_uri())
    mlflow.set_experiment("churn")
    best_f1, best_model, best_run = -1, None, None
    candidates = {"logistic_regression": LogisticRegression(max_iter=1000, random_state=42),
                  "random_forest": RandomForestClassifier(n_estimators=100, random_state=42)}
    for name, classifier in candidates.items():
        model = Pipeline([("preprocessing", clone(preprocessing)), ("classifier", classifier)])
        with mlflow.start_run(run_name=name) as run:
            model.fit(X_train, y_train)
            predictions = model.predict(X_val)
            metrics = {"accuracy": accuracy_score(y_val, predictions),
                       "f1": f1_score(y_val, predictions),
                       "roc_auc": roc_auc_score(y_val, model.predict_proba(X_val)[:, 1])}
            mlflow.log_param("model", name)
            mlflow.log_param("random_state", 42)
            mlflow.log_metrics(metrics)
            mlflow.sklearn.log_model(model, "model", input_example=X_train.head(2))
            print(name, metrics)
            if metrics["f1"] > best_f1:
                best_f1, best_model, best_run = metrics["f1"], model, run.info.run_id
    test_predictions = best_model.predict(X_test)
    test_metrics = {"test_accuracy": accuracy_score(y_test, test_predictions),
                    "test_f1": f1_score(y_test, test_predictions),
                    "test_roc_auc": roc_auc_score(y_test, best_model.predict_proba(X_test)[:, 1])}
    with mlflow.start_run(run_id=best_run):
        mlflow.log_metrics(test_metrics)
    print("Résultats sur le jeu de test :", test_metrics)
    mlflow.register_model(f"runs:/{best_run}/model", "churn-model")
    import joblib
    (ROOT / "models").mkdir(exist_ok=True)
    joblib.dump(best_model, ROOT / "models" / "model.joblib")
    (ROOT / "data").mkdir(exist_ok=True)
    X_train.to_csv(ROOT / "data" / "reference.csv", index=False)
    (ROOT / "models" / "selection.json").write_text(json.dumps({"run_id": best_run, "f1": best_f1}), encoding="utf-8")
    print("Meilleur modèle enregistré ; F1 :", best_f1)


if __name__ == "__main__":
    main()

