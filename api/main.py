from datetime import datetime, timezone
from pathlib import Path
import csv
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="Prédiction du churn")


class Client(BaseModel):
    tenure: int = Field(ge=0, le=72)
    MonthlyCharges: float = Field(ge=0, le=200)
    Contract: Literal["Month-to-month", "One year", "Two year"]
    InternetService: Literal["DSL", "Fiber optic", "No"]


@app.get("/health")
def health():
    return {"model_available": (ROOT / "models" / "model.joblib").exists()}


@app.post("/predict")
def predict(client: Client):
    path = ROOT / "models" / "model.joblib"
    if not path.exists():
        raise HTTPException(status_code=503, detail="Entraînez le modèle avant de lancer les prédictions.")
    model = joblib.load(path)
    values = client.model_dump()
    probability = float(model.predict_proba(pd.DataFrame([values]))[0, 1])
    prediction = int(probability >= 0.5)
    log_path = ROOT / "reports" / "predictions.csv"
    log_path.parent.mkdir(exist_ok=True)
    row = {"timestamp": datetime.now(timezone.utc).isoformat(), **values,
           "prediction": prediction, "probability": probability}
    with log_path.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=row.keys())
        if stream.tell() == 0:
            writer.writeheader()
        writer.writerow(row)
    return {"churn": prediction, "probability": probability}

