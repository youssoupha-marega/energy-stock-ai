import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def prices() -> pd.DataFrame:
    """Cours simulés pour trois titres."""
    rng = np.random.default_rng(0)
    dates = pd.bdate_range("2020-01-01", periods=400)
    return pd.concat(
        [
            pd.DataFrame(
                {
                    "date": dates,
                    "ticker": ticker,
                    "adj_close": 100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(dates)))),
                    "volume": rng.integers(1_000, 5_000, len(dates)).astype(float),
                }
            )
            for ticker in ("NEE", "DUK", "SO")
        ],
        ignore_index=True,
    )
