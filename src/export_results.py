from pathlib import Path
import mlflow

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    mlflow.set_tracking_uri((ROOT / "mlruns").as_uri())
    runs = mlflow.search_runs(experiment_names=["churn"])
    columns = ["run_id", "start_time", "tags.mlflow.runName", "params.random_state",
               "metrics.accuracy", "metrics.f1", "metrics.roc_auc",
               "metrics.test_accuracy", "metrics.test_f1", "metrics.test_roc_auc"]
    destination = ROOT / "preuves"
    destination.mkdir(exist_ok=True)
    runs.reindex(columns=columns).to_csv(destination / "experiences_mlflow.csv", index=False)
    print("Export créé : preuves/experiences_mlflow.csv")

