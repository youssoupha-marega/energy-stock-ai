import numpy as np
import pandas as pd

from energystock_ai.pipelines.features.nodes import build_features
from energystock_ai.pipelines.training.nodes import backtest, fit_final, score

FOREST = {"n_estimators": 10, "max_depth": 3}


def make_features(prices):
    return build_features(prices, "NEE", 5, [5, 14], 5)


def test_backtest_and_final_model(prices):
    features = make_features(prices)
    predictions = backtest(features, 5, 3, FOREST, 0)
    metrics = score(predictions, 20, 100, 0)
    bundle = fit_final(features, predictions, metrics, "NEE", 5, FOREST, 0)
    assert predictions["date"].is_monotonic_increasing and predictions["date"].is_unique
    assert set(metrics["modeles"]) == {
        "aucun_changement",
        "moyenne_passee",
        "regression_lineaire",
        "foret_aleatoire",
    }
    assert bundle["derniere_ligne"]["date"].iloc[0] == prices["date"].max()
    assert bundle["marge_80"][0] < bundle["marge_80"][1]


def test_score_recognizes_a_perfect_and_a_useless_model():
    rng = np.random.default_rng(0)
    actual = rng.normal(0, 0.02, 500)
    predictions = pd.DataFrame(
        {
            "date": pd.bdate_range("2020-01-01", periods=500),
            "periode": 1,
            "reel": actual,
            "aucun_changement": 0.0,
            "parfait": actual,
            "bruit": rng.normal(0, 0.02, 500),
        }
    )
    models = score(predictions, 20, 200, 0)["modeles"]
    assert models["parfait"]["gain_vs_reference"] == 1
    assert models["bruit"]["gain_ic95"][1] < 0


def test_past_only_training(prices):
    """Modifier la dernière période ne change pas les prévisions précédentes."""
    features = make_features(prices)
    altered = features.copy()
    first = backtest(features, 5, 3, FOREST, 0)
    last_start = first.loc[first["periode"] == 3, "date"].min()
    altered.loc[altered["date"] >= last_start, "target"] *= 10
    second = backtest(altered, 5, 3, FOREST, 0)
    cols = ["regression_lineaire", "foret_aleatoire"]
    pd.testing.assert_frame_equal(
        first.loc[first["periode"] < 3, cols], second.loc[second["periode"] < 3, cols]
    )
