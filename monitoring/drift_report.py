"""Compare les données récentes à l'historique et écrit un rapport HTML."""

from pathlib import Path

import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset


def generate_drift_report(
    features_path: str = "data/02_intermediate/features.parquet",
    output: str = "monitoring/reports/drift.html",
    recent_days: int = 250,
) -> Path:
    data = pd.read_parquet(features_path).drop(columns=["date", "target"])
    history, recent = data.iloc[:-recent_days], data.iloc[-recent_days:]
    result = Report([DataDriftPreset()]).run(recent, history)
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    result.save_html(str(path))
    return path


if __name__ == "__main__":
    print(f"Rapport écrit : {generate_drift_report()}")
