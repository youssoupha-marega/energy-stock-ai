"""Pipeline de construction des variables."""

from kedro.pipeline import Pipeline, node

from .nodes import build_features


def create_pipeline(**kwargs) -> Pipeline:
    return Pipeline(
        [
            node(
                build_features,
                [
                    "prices",
                    "params:ingestion.target_ticker",
                    "params:features.horizon",
                    "params:features.windows",
                    "params:features.volume_window",
                ],
                "features",
            )
        ]
    )
