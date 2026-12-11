"""Five-fold evaluation with the official ESC-50 folds."""

from __future__ import annotations

import time
from collections.abc import Callable

import pandas as pd

from care_sound_monitor.config import N_FOLDS
from care_sound_monitor.evaluation.metrics import in_top_k
from care_sound_monitor.models import SoundClassifier, build_model
from care_sound_monitor.training.data import cv_split, load_folds

COLUMNS: list[str] = ["idx", "filename", "src_file", "fold", "use_group", "target", "model", "pred", "in_top5"]


def run_cv(model_name: str, params: dict, seed: int, allow_test: bool = False,
           on_fold: Callable[[int, SoundClassifier, float], None] | None = None) -> pd.DataFrame:
    """Train a new model for each fold and predict the clips of that fold; one row for each clip.

    ``on_fold(k, model, seconds)`` receives each trained model. The five folds include the
    test fold, so the caller must set ``allow_test=True``.
    """
    parts = []
    for k in range(1, N_FOLDS + 1):
        model = build_model(model_name, params)
        train, val, test = (load_folds(model.feature, folds, allow_test)
                            for folds in (cv_split(k)[0], [cv_split(k)[1]], [k]))
        start = time.perf_counter()
        model.fit(train.X, train.y, val.X, val.y, seed=seed)
        seconds = time.perf_counter() - start

        proba = model.predict_proba(test.X)
        parts.append(test.table.assign(model=model_name, pred=proba.argmax(axis=1),
                                       in_top5=in_top_k(test.y, proba))[COLUMNS])
        if on_fold:
            on_fold(k, model, seconds)
    return pd.concat(parts, ignore_index=True)
