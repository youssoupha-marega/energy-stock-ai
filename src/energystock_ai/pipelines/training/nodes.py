"""Évaluation des modèles et entraînement du modèle servi par l'API."""

from __future__ import annotations

import mlflow
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from energystock_ai.pipelines.features.nodes import TARGET

REFERENCE = "aucun_changement"


def make_models(random_forest: dict, random_state: int) -> dict:
    """La normalisation fait partie du modèle : l'API applique donc la même."""
    return {
        "regression_lineaire": make_pipeline(StandardScaler(), LinearRegression()),
        "foret_aleatoire": RandomForestRegressor(
            **random_forest, random_state=random_state, n_jobs=-1
        ),
    }


def split_xy(features: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    known = features.dropna(subset=[TARGET])
    return known.drop(columns=["date", TARGET]), known[TARGET]


def backtest(
    features: pd.DataFrame,
    horizon: int,
    n_splits: int,
    random_forest: dict,
    random_state: int,
) -> pd.DataFrame:
    """Prévoit chaque période avec des modèles qui n'ont vu que le passé.

    `gap=horizon` évite que les derniers jours d'entraînement contiennent des
    cours de la période de test.
    """
    X, y = split_xy(features)
    dates = features.loc[X.index, "date"]
    folds = []
    for fold, (train, test) in enumerate(TimeSeriesSplit(n_splits, gap=horizon).split(X), 1):
        out = pd.DataFrame(
            {
                "date": dates.iloc[test],
                "periode": fold,
                "reel": y.iloc[test],
                REFERENCE: 0.0,
                "moyenne_passee": y.iloc[train].mean(),
            }
        )
        for name, model in make_models(random_forest, random_state).items():
            out[name] = model.fit(X.iloc[train], y.iloc[train]).predict(X.iloc[test])
        folds.append(out)
    return pd.concat(folds, ignore_index=True)


def gain_interval(
    gain: np.ndarray, reference: np.ndarray, block: int, n_boot: int, random_state: int
) -> tuple[float, float]:
    """Intervalle à 95 % du gain, par rééchantillonnage de blocs de jours.

    Les blocs respectent le fait que des rendements sur 5 jours se chevauchent.
    """
    rng = np.random.default_rng(random_state)
    n = len(gain)
    starts = rng.integers(0, n - block + 1, size=(n_boot, int(np.ceil(n / block))))
    idx = (starts[:, :, None] + np.arange(block)).reshape(n_boot, -1)[:, :n]
    ratios = gain[idx].mean(axis=1) / reference[idx].mean(axis=1)
    low, high = np.quantile(ratios, [0.025, 0.975])
    return float(low), float(high)


def score(predictions: pd.DataFrame, block: int, n_boot: int, random_state: int) -> dict:
    """Compare chaque modèle à la prévision « le cours ne bouge pas »."""
    actual = predictions["reel"]
    ref_sq = ((actual - predictions[REFERENCE]) ** 2).to_numpy()
    names = [c for c in predictions.columns if c not in ("date", "periode", "reel")]
    models = {}
    for name in names:
        error = actual - predictions[name]
        entry = {
            "rmse": float(np.sqrt((error**2).mean())),
            "mae": float(error.abs().mean()),
        }
        if name != REFERENCE:
            gain = ref_sq - (error**2).to_numpy()
            low, high = gain_interval(gain, ref_sq, block, n_boot, random_state)
            entry |= {
                "gain_vs_reference": float(gain.mean() / ref_sq.mean()),
                "gain_ic95": [low, high],
                "bon_sens": float((np.sign(predictions[name]) == np.sign(actual)).mean()),
            }
        models[name] = entry
    return {
        "debut": str(predictions["date"].min().date()),
        "fin": str(predictions["date"].max().date()),
        "n_jours": len(predictions),
        "part_hausses": float((actual > 0).mean()),
        "modeles": models,
    }


def track(metrics: dict, random_forest: dict, experiment: str) -> dict:
    """Enregistre les résultats dans MLflow et les renvoie tels quels."""
    mlflow.set_experiment(experiment)
    for name, values in metrics["modeles"].items():
        with mlflow.start_run(run_name=name):
            mlflow.log_params(
                {"modele": name, "debut": metrics["debut"], "fin": metrics["fin"]}
                | (random_forest if name == "foret_aleatoire" else {})
            )
            mlflow.log_metrics({k: v for k, v in values.items() if isinstance(v, float)})
    return metrics


def fit_final(
    features: pd.DataFrame,
    predictions: pd.DataFrame,
    metrics: dict,
    target_ticker: str,
    horizon: int,
    random_forest: dict,
    random_state: int,
) -> dict:
    """Entraîne le meilleur modèle sur tout l'historique, avec sa marge d'erreur."""
    models = make_models(random_forest, random_state)
    best = min(models, key=lambda name: metrics["modeles"][name]["rmse"])
    X, y = split_xy(features)
    errors = predictions["reel"] - predictions[best]
    return {
        "nom": best,
        "modele": models[best].fit(X, y),
        "colonnes": list(X.columns),
        "ticker": target_ticker,
        "horizon": horizon,
        "marge_80": [float(q) for q in errors.quantile([0.10, 0.90])],
        "derniere_ligne": features.iloc[[-1]],
    }
