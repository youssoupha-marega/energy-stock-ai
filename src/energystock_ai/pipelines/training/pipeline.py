"""Pipeline d'évaluation et d'entraînement."""

from kedro.pipeline import Pipeline, node

from .nodes import backtest, fit_final, score, track


def create_pipeline(**kwargs) -> Pipeline:
    forest, seed = "params:training.random_forest", "params:training.random_state"
    return Pipeline(
        [
            node(
                backtest,
                ["features", "params:features.horizon", "params:training.n_splits", forest, seed],
                "predictions",
            ),
            node(
                score,
                ["predictions", "params:training.block", "params:training.n_boot", seed],
                "metrics_raw",
            ),
            node(track, ["metrics_raw", forest, "params:training.experiment"], "metrics"),
            node(
                fit_final,
                [
                    "features",
                    "predictions",
                    "metrics",
                    "params:ingestion.target_ticker",
                    "params:features.horizon",
                    forest,
                    seed,
                ],
                "model",
            ),
        ]
    )
