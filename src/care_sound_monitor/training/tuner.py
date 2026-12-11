"""Training of one model, and the parameter search of M1, M2 and M3."""

from __future__ import annotations

import hashlib
import itertools
import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import keras
import keras_tuner
import mlflow
import numpy as np
import pandas as pd

from care_sound_monitor import config
from care_sound_monitor.evaluation.metrics import classification_metrics
from care_sound_monitor.models import build_model
from care_sound_monitor.models.yamnet_head import build_head
from care_sound_monitor.training.data import FoldData
from care_sound_monitor.training.tracking import experiment_of, tracked_run

TUNER_DIR: Path = config.PROJECT_ROOT / "data" / "interim" / "tuner"


@dataclass
class FitResult:
    """One trained model and its results on the validation fold."""

    model: Any
    metrics: dict[str, float]
    history: dict[str, list[float]]
    trained_params: int
    seconds: float


def fit_and_score(name: str, model_params: dict, params: dict, train: FoldData, val: FoldData, seed: int,
                  run_name: str | None = None) -> FitResult:
    """Train model ``name`` with ``model_params`` and measure it on ``val``.

    ``params`` is the full content of ``params.yaml``. With a ``run_name``, MLflow records the run.
    """
    def fit() -> FitResult:
        model = build_model(name, params | {"models": params["models"] | {name: model_params}})
        start = time.perf_counter()
        model.fit(train.X, train.y, val.X, val.y, seed=seed)
        seconds = time.perf_counter() - start
        return FitResult(model, classification_metrics(val.y, model.predict_proba(val.X)),
                         getattr(model, "history", {}), model.n_trained_params(), seconds)

    if run_name is None:
        return fit()
    with tracked_run(experiment_of(name), run_name, {"model": name, "seed": seed, **model_params}):
        result = fit()
        mlflow.log_metrics({f"val_{k}": v for k, v in result.metrics.items()}
                           | {"trained_params": result.trained_params, "train_seconds": result.seconds})
        for epoch, loss in enumerate(result.history.get("val_loss", []), start=1):
            mlflow.log_metric("epoch_val_loss", loss, step=epoch)
            mlflow.log_metric("epoch_loss", result.history["loss"][epoch - 1], step=epoch)
    return result


def search_grid(name: str, grid: dict[str, list], params: dict, train: FoldData, val: FoldData, seed: int,
                fit: Callable[..., FitResult] = fit_and_score, track: bool = False) -> tuple[dict, pd.DataFrame]:
    """Try all the combinations of ``grid``; the best is the highest validation macro-F1.

    Returns the full parameters of the best model, and one row for each trial.
    """
    trials, rows = [], []
    for values in itertools.product(*grid.values()):
        trial = dict(zip(grid, values, strict=True))
        run_name = f"{name}-search-" + "-".join(f"{k}={v}" for k, v in trial.items()) if track else None
        result = fit(name, params["models"][name] | trial, params, train, val, seed, run_name=run_name)
        trials.append(trial)
        rows.append({**trial, **result.metrics, "seconds": result.seconds,
                     "epochs": len(result.history.get("loss", []))})
    best = int(np.argmax([r["macro_f1"] for r in rows]))
    return params["models"][name] | trials[best], pd.DataFrame(rows)


def fingerprint(*parts: Any) -> str:
    """Short hash of arrays and JSON values."""
    h = hashlib.sha256()
    for part in parts:
        h.update(np.ascontiguousarray(part).tobytes() if isinstance(part, np.ndarray)
                 else json.dumps(part, sort_keys=True).encode())
    return h.hexdigest()[:12]


def search_head(space: dict, params: dict, train: FoldData, val: FoldData, seed: int,
                directory: Path = TUNER_DIR) -> tuple[dict, pd.DataFrame]:
    """KerasTuner random search of M2; the best has the lowest validation loss.

    The trials stay in ``directory``, in a folder for this search space and this data. A second
    call with the same inputs reads them and does not train. Raises ``RuntimeError`` if a trial
    fails, because KerasTuner itself continues without an error.
    """
    settings = params["keras"]

    def build(hp: keras_tuner.HyperParameters) -> keras.Model:
        low, high = space["learning_rate"]
        return build_head(hp.Choice("units", space["units"]), hp.Choice("dropout", space["dropout"]),
                          hp.Float("learning_rate", low, high, sampling="log"))

    tuner = keras_tuner.RandomSearch(
        build, objective="val_loss", max_trials=space["max_trials"],
        executions_per_trial=space["executions_per_trial"], seed=seed, overwrite=False,
        directory=str(directory),
        project_name="M2-" + fingerprint(space, settings, seed, train.X, train.y, val.X, val.y))
    if len(tuner.oracle.trials) < space["max_trials"]:
        keras.utils.set_random_seed(seed)
        tuner.search(train.X, train.y, validation_data=(val.X, val.y), batch_size=settings["batch_size"],
                     epochs=settings["max_epochs"], verbose=0,
                     callbacks=[keras.callbacks.EarlyStopping(monitor="val_loss", patience=settings["patience"])])

    trials = list(tuner.oracle.trials.values())
    failed = [t.trial_id for t in trials if t.status != "COMPLETED"]
    if failed or not trials:
        raise RuntimeError(f"The KerasTuner trials {failed or 'list'} are not COMPLETED; see {tuner.project_dir}")
    rows = [{"trial": t.trial_id, **t.hyperparameters.values, "val_loss": t.score} for t in trials]
    table = pd.DataFrame(rows).sort_values("val_loss", ignore_index=True)
    best = {k: table[k].iloc[0].item() for k in ("units", "dropout", "learning_rate")}
    return params["models"]["M2"] | best, table
