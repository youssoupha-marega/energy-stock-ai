"""Pipeline de collecte."""

from kedro.pipeline import Pipeline, node

from .nodes import download_stock_data, filter_missing_tickers


def create_pipeline(**kwargs) -> Pipeline:
    return Pipeline(
        [
            node(
                download_stock_data,
                ["params:ingestion.tickers", "params:ingestion.start_date"],
                "prices_raw",
            ),
            node(
                filter_missing_tickers,
                ["prices_raw", "params:ingestion.max_missing_pct"],
                "prices",
            ),
        ]
    )
