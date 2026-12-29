"""Collecte des cours depuis Yahoo Finance."""

from __future__ import annotations

import pandas as pd
import yfinance as yf


def download_stock_data(tickers: list[str], start_date: str) -> pd.DataFrame:
    """Télécharge clôture ajustée et volume, au format long."""
    raw = yf.download(
        tickers=tickers,
        start=start_date,
        progress=False,
        group_by="ticker",
        auto_adjust=False,
    )
    available = raw.columns.get_level_values(0)
    frames = [
        pd.DataFrame(
            {
                "date": pd.to_datetime(raw.index),
                "ticker": ticker,
                "adj_close": raw[ticker]["Adj Close"].to_numpy(dtype=float),
                "volume": raw[ticker]["Volume"].to_numpy(dtype=float),
            }
        )
        for ticker in tickers
        if ticker in available
    ]
    if not frames or all(f["adj_close"].isna().all() for f in frames):
        raise RuntimeError("Yahoo Finance n'a renvoyé aucune donnée.")
    prices = pd.concat(frames, ignore_index=True)
    # Le cours du jour n'est pas définitif avant la clôture
    return prices[prices["date"] < pd.Timestamp.today().normalize()].reset_index(drop=True)


def filter_missing_tickers(prices: pd.DataFrame, max_missing_pct: float) -> pd.DataFrame:
    """Écarte les titres dont l'historique est trop incomplet."""
    missing = prices.groupby("ticker")["adj_close"].apply(lambda s: s.isna().mean())
    keep = missing[missing <= max_missing_pct].index
    return prices[prices["ticker"].isin(keep)].reset_index(drop=True)
