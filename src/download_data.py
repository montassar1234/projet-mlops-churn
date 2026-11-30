from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
URL = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"

if __name__ == "__main__":
    response = requests.get(URL, timeout=60)
    response.raise_for_status()
    path = ROOT / "data" / "churn.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)
    print(f"Données enregistrées : {path}")

