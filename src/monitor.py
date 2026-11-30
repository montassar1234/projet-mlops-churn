from pathlib import Path
import argparse
import pandas as pd
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["tenure", "MonthlyCharges", "Contract", "InternetService"]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Comparer les données récentes à la référence.")
    parser.add_argument("--logs", action="store_true", help="Utiliser les prédictions enregistrées par l'API")
    args = parser.parse_args()
    reference = pd.read_csv(ROOT / "data" / "reference.csv")
    if args.logs:
        log_path = ROOT / "reports" / "predictions.csv"
        if not log_path.exists():
            raise SystemExit("Aucune prédiction enregistrée : utiliser l'API avant --logs.")
        current = pd.read_csv(log_path)
        if len(current) < 30:
            raise SystemExit("Il faut au moins 30 prédictions pour une comparaison indicative.")
    else:
        # On décale artificiellement les charges pour illustrer une dérive.
        current = reference.sample(n=min(500, len(reference)), random_state=42).copy()
        current["MonthlyCharges"] += 40
    report = Report(metrics=[DataDriftPreset()])
    report.run(reference_data=reference[FEATURES], current_data=current[FEATURES])
    (ROOT / "reports").mkdir(exist_ok=True)
    report.save_html(str(ROOT / "reports" / "drift.html"))
    print("Rapport créé : reports/drift.html")

