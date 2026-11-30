from pathlib import Path
import hashlib
import requests

ROOT = Path(__file__).resolve().parents[1]
URL = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
EXPECTED_MD5 = "3b0bfab28a8101b4e4fdd08025a5c235"  # Empreinte de la version suivie avec DVC.

if __name__ == "__main__":
    response = requests.get(URL, timeout=60)
    response.raise_for_status()
    if hashlib.md5(response.content).hexdigest() != EXPECTED_MD5:
        raise SystemExit("Les données téléchargées ne correspondent pas à la version suivie par DVC.")
    path = ROOT / "data" / "churn.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)
    print(f"Données enregistrées : {path}")

