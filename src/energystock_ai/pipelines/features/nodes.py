"""Construction des variables.

Règle : une ligne datée du jour t n'utilise que des informations connues à la
clôture de t. Seule la colonne `target` regarde le futur.
"""

from __future__ import annotations

import pandas as pd

TARGET = "target"


def rsi(price: pd.Series, window: int) -> pd.Series:
    delta = price.diff()
    gain = delta.clip(lower=0).rolling(window).mean()
    loss = (-delta.clip(upper=0)).rolling(window).mean()
    return 100 * gain / (gain + loss)


def build_features(
    prices: pd.DataFrame,
    target_ticker: str,
    horizon: int,
    windows: list[int],
    volume_window: int,
) -> pd.DataFrame:
    """Renvoie une ligne par jour de bourse pour le titre étudié.

    `target` est le rendement cumulé entre la clôture de t et celle de
    t + horizon. Il est vide pour les derniers jours, dont le futur est inconnu.
    """
    close = prices.pivot(index="date", columns="ticker", values="adj_close").sort_index()
    volume = prices.pivot(index="date", columns="ticker", values="volume").sort_index()
    close = close[close[target_ticker].notna()].ffill()
    volume = volume.loc[close.index, target_ticker]
    price = close[target_ticker]

    past = close.pct_change(horizon, fill_method=None).add_prefix(f"ret_{horizon}j_")
    columns = {}
    for w in windows:
        columns[f"sma_{w}"] = price.rolling(w).mean() / price - 1
        columns[f"ema_{w}"] = price.ewm(span=w, adjust=False).mean() / price - 1
        columns[f"rsi_{w}"] = rsi(price, w)
    columns["volume_relatif"] = volume / volume.rolling(volume_window).mean()
    columns["jour_semaine"] = pd.Series(close.index.day_of_week, index=close.index)

    features = pd.concat([past, pd.DataFrame(columns)], axis=1).dropna()
    features[TARGET] = price.shift(-horizon) / price - 1
    return features.reset_index()
