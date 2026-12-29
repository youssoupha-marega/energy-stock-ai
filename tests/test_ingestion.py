import pandas as pd
import pytest

from energystock_ai.pipelines.ingestion import nodes


def fake_yahoo(values):
    dates = pd.date_range("2020-01-01", periods=3)
    data = pd.DataFrame(values, index=dates)
    data.columns = pd.MultiIndex.from_tuples(data.columns)
    return lambda **kwargs: data


def test_download_returns_long_format(monkeypatch):
    values = {
        ("NEE", "Adj Close"): [100, 101, 102],
        ("NEE", "Volume"): [1000, 1100, 1200],
        ("D", "Adj Close"): [50, None, 52],
        ("D", "Volume"): [500, 600, 550],
    }
    monkeypatch.setattr(nodes.yf, "download", fake_yahoo(values))
    df = nodes.download_stock_data(["NEE", "D", "ABSENT"], "2020-01-01")
    assert list(df.columns) == ["date", "ticker", "adj_close", "volume"]
    assert df.groupby("ticker").size().to_dict() == {"NEE": 3, "D": 3}


def test_download_fails_clearly_without_data(monkeypatch):
    values = {("NEE", "Adj Close"): [None] * 3, ("NEE", "Volume"): [None] * 3}
    monkeypatch.setattr(nodes.yf, "download", fake_yahoo(values))
    with pytest.raises(RuntimeError):
        nodes.download_stock_data(["NEE"], "2020-01-01")


def test_filter_drops_incomplete_ticker():
    df = pd.DataFrame(
        {"ticker": ["A"] * 3 + ["B"] * 3, "adj_close": [1, None, 3, 1, 2, 3], "volume": 1.0}
    )
    assert set(nodes.filter_missing_tickers(df, 0.1)["ticker"]) == {"B"}
