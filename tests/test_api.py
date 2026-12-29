import pickle

import pytest
from fastapi.testclient import TestClient

from energystock_ai.api.main import app
from energystock_ai.pipelines.features.nodes import build_features
from energystock_ai.pipelines.training.nodes import backtest, fit_final, score

client = TestClient(app)


def test_estimate_without_model(monkeypatch, tmp_path):
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "absent.pkl"))
    assert client.get("/estimate").status_code == 503


def test_estimate(monkeypatch, tmp_path, prices):
    forest = {"n_estimators": 10, "max_depth": 3}
    features = build_features(prices, "NEE", 5, [5, 14], 5)
    predictions = backtest(features, 5, 3, forest, 0)
    metrics = score(predictions, 20, 100, 0)
    bundle = fit_final(features, predictions, metrics, "NEE", 5, forest, 0)
    path = tmp_path / "model.pkl"
    path.write_bytes(pickle.dumps(bundle))
    monkeypatch.setenv("MODEL_PATH", str(path))

    body = client.get("/estimate").json()
    expected = bundle["modele"].predict(bundle["derniere_ligne"][bundle["colonnes"]])[0]
    assert body["rendement_estime"] == pytest.approx(expected)
    assert body["marge_80"][0] < body["rendement_estime"] < body["marge_80"][1]
