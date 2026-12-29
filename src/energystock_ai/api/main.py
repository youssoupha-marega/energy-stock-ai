"""API : dernière estimation du modèle, avec sa marge d'erreur."""

from __future__ import annotations

import os
import pickle
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="EnergyStock AI",
    description="Projet de démonstration. Ne constitue pas un conseil d'investissement.",
)


class Estimate(BaseModel):
    ticker: str
    date: str
    horizon_jours: int
    rendement_estime: float
    marge_80: list[float]
    modele: str


@lru_cache
def load_bundle(path: str) -> dict:
    return pickle.loads(Path(path).read_bytes())


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/estimate", response_model=Estimate)
def estimate() -> Estimate:
    path = os.environ.get("MODEL_PATH", "data/04_models/model.pkl")
    if not Path(path).exists():
        raise HTTPException(503, "Modèle absent : lancez d'abord `kedro run`.")
    bundle = load_bundle(path)
    row = bundle["derniere_ligne"]
    value = float(bundle["modele"].predict(row[bundle["colonnes"]])[0])
    low, high = bundle["marge_80"]
    return Estimate(
        ticker=bundle["ticker"],
        date=str(row["date"].iloc[0].date()),
        horizon_jours=bundle["horizon"],
        rendement_estime=value,
        marge_80=[value + low, value + high],
        modele=bundle["nom"],
    )
