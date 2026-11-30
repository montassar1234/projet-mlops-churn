from pathlib import Path
import shutil
import pytest
from fastapi.testclient import TestClient
import api.main as api_module
from src.monitor import generate_report

ROOT = Path(__file__).resolve().parents[1]


def test_real_model_api_and_monitoring(tmp_path, monkeypatch):
    model = ROOT / "models" / "model.joblib"
    reference = ROOT / "data" / "reference.csv"
    if not model.exists() or not reference.exists():
        pytest.skip("Lancer l'entraînement avant ce test d'intégration.")
    (tmp_path / "models").mkdir()
    (tmp_path / "data").mkdir()
    shutil.copyfile(model, tmp_path / "models" / "model.joblib")
    shutil.copyfile(reference, tmp_path / "data" / "reference.csv")
    monkeypatch.setattr(api_module, "ROOT", tmp_path)
    client = TestClient(api_module.app)
    for i in range(30):
        response = client.post("/predict", json={"tenure": i, "MonthlyCharges": 60 + i,
                                               "Contract": "Month-to-month", "InternetService": "DSL"})
        assert response.status_code == 200
        assert 0 <= response.json()["probability"] <= 1
    generate_report(root=tmp_path, use_logs=True)
    assert (tmp_path / "reports" / "drift.html").stat().st_size > 1000

