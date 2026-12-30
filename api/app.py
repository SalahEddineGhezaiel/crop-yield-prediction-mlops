"""API de prédiction du rendement agricole.

Usage (depuis la racine du projet) : uvicorn api.app:app --port 8000
"""
import os

import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# Même code partout (local, CI, Docker) : seules ces variables changent.
MODEL_URI = os.getenv("MODEL_URI", "api/model")
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))

# Chargé une seule fois, au démarrage : relancer l'API après un changement de modèle.
modele = mlflow.sklearn.load_model(MODEL_URI)
print(f"Modèle chargé : {MODEL_URI}", flush=True)  # flush : visible tout de suite dans les logs Docker

# Pays et cultures connus : lus dans le modèle, jamais écrits à la main.
encodeur = modele.named_steps["prep"].named_transformers_["cat"]
PAYS, CULTURES = (set(valeurs) for valeurs in encodeur.categories_)

app = FastAPI(title="Prédiction du rendement agricole")


class Demande(BaseModel):
    area: str = Field(examples=["Tunisia"])
    item: str = Field(examples=["Wheat"])
    year: int = Field(ge=1990, le=2100, examples=[2013])
    rainfall_mm: float = Field(ge=0, le=15_000, examples=[207])
    pesticides_tonnes: float = Field(ge=0, le=5_000_000, examples=[422.24])
    avg_temp: float = Field(ge=-30, le=50, examples=[20])


@app.get("/health")
def health():
    return {"status": "ko"}


@app.post("/predict")
def predict(demande: Demande):
    if demande.area not in PAYS:
        raise HTTPException(422, f"Pays inconnu : {demande.area}")
    if demande.item not in CULTURES:
        raise HTTPException(422, f"Culture inconnue : {demande.item}")
    prediction = modele.predict(pd.DataFrame([demande.model_dump()]))[0]
    return {"yield_t_ha": round(float(prediction), 2)}
