from fastapi.testclient import TestClient
import numpy as np
import pytest
from api.main import app
import api.main as api_module

client = TestClient(app)


def test_health():
    assert client.get("/health").status_code == 200


def test_invalid_client():
    response = client.post("/predict", json={"tenure": -1, "MonthlyCharges": 40,
                                              "Contract": "Month-to-month", "InternetService": "DSL"})
    assert response.status_code == 422


def test_model_missing_returns_503(tmp_path, monkeypatch):
    monkeypatch.setattr(api_module, "ROOT", tmp_path)
    response = client.post("/predict", json={"tenure": 12, "MonthlyCharges": 70,
                                              "Contract": "Month-to-month", "InternetService": "DSL"})
    assert response.status_code == 503


def test_prediction_and_log(tmp_path, monkeypatch):
    class FakeModel:
        def predict_proba(self, data):
            return np.array([[0.2, 0.8]])

    (tmp_path / "models").mkdir()
    (tmp_path / "models" / "model.joblib").touch()
    monkeypatch.setattr(api_module, "ROOT", tmp_path)
    monkeypatch.setattr(api_module.joblib, "load", lambda path: FakeModel())
    response = client.post("/predict", json={"tenure": 12, "MonthlyCharges": 70,
                                              "Contract": "Month-to-month", "InternetService": "DSL"})
    assert response.status_code == 200
    assert response.json() == {"churn": 1, "probability": 0.8}
    assert "0.8" in (tmp_path / "reports" / "predictions.csv").read_text()


@pytest.mark.parametrize("changes", [
    {"tenure": 73}, {"tenure": -1}, {"tenure": 1.5},
    {"MonthlyCharges": -0.01}, {"MonthlyCharges": 200.01},
    {"Contract": "invalid"}, {"InternetService": "invalid"},
    {"MonthlyCharges": None},
])
def test_invalid_values(changes):
    values = {"tenure": 12, "MonthlyCharges": 70, "Contract": "Month-to-month", "InternetService": "DSL"}
    values.update(changes)
    assert client.post("/predict", json=values).status_code == 422


def test_missing_field():
    assert client.post("/predict", json={"tenure": 12}).status_code == 422

