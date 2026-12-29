import numpy as np
import pandas as pd

from energystock_ai.pipelines.features.nodes import build_features

ARGS = {"target_ticker": "NEE", "horizon": 5, "windows": [5, 14], "volume_window": 5}


def test_target_is_the_cumulative_five_day_return(prices):
    features = build_features(prices, **ARGS)
    nee = prices[prices["ticker"] == "NEE"].set_index("date")["adj_close"]
    row = features.iloc[50]
    i = nee.index.get_loc(row["date"])
    assert np.isclose(row["target"], nee.iloc[i + 5] / nee.iloc[i] - 1)
    assert features["target"].tail(5).isna().all()


def test_features_never_use_the_future(prices):
    """Changer les cours après une date ne change aucune variable avant elle."""
    cut = prices["date"].sort_values().unique()[300]
    altered = prices.copy()
    altered.loc[altered["date"] > cut, ["adj_close", "volume"]] *= 3
    before = build_features(prices, **ARGS)
    after = build_features(altered, **ARGS)
    pd.testing.assert_frame_equal(
        before[before["date"] <= cut].drop(columns="target"),
        after[after["date"] <= cut].drop(columns="target"),
    )
