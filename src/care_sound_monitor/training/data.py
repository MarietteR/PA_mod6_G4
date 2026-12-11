"""Data access for training: the folds, with a lock on the test fold, and the Keras adapter."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import keras
import numpy as np
import pandas as pd

from care_sound_monitor.config import N_FOLDS
from care_sound_monitor.features import load_features
from care_sound_monitor.preprocessing import LogMelBatchGenerator

#: Official test fold. Only the final evaluation can use it.
TEST_FOLD: int = 5


class LockedFoldError(RuntimeError):
    """The code asked for the test fold without permission."""


@dataclass
class FoldData:
    """One feature for some folds. Row ``i`` of the three parts is the same clip."""

    X: np.ndarray
    y: np.ndarray
    table: pd.DataFrame


def load_folds(feature: str, folds: Sequence[int], allow_test: bool = False) -> FoldData:
    """Load one feature (``"F1"`` to ``"F4"``) for some folds, without the excluded clips.

    Raises :class:`LockedFoldError` for the test fold. Only ``scripts/evaluation/main.py``
    sets ``allow_test=True``, after the winner is locked.
    """
    if TEST_FOLD in folds and not allow_test:
        raise LockedFoldError(f"Fold {TEST_FOLD} is the test fold. Only the final evaluation can use it.")
    x, table = load_features(feature)
    rows = np.flatnonzero(table["fold"].isin(list(folds)) & (table["split"] != "excluded"))
    part = table.iloc[rows].reset_index(drop=True)
    return FoldData(np.asarray(x[rows]), part["target"].to_numpy(), part)


def cv_split(k: int) -> tuple[list[int], int, int]:
    """Cross-validation split ``k``: ``(training folds, validation fold, test fold)``.

    The test fold is ``k``. The validation fold is ``k - 1``, or 5 when ``k`` is 1.
    ``k = 5`` gives the official split.
    """
    if not 1 <= k <= N_FOLDS:
        raise ValueError(f"k must be between 1 and {N_FOLDS}, not {k}")
    val = k - 1 or N_FOLDS
    return [f for f in range(1, N_FOLDS + 1) if f not in (k, val)], val, k


class KerasBatches(keras.utils.PyDataset):
    """Adapter: :class:`LogMelBatchGenerator` -> Keras. ``model.fit`` does not accept the generator."""

    def __init__(self, generator: LogMelBatchGenerator) -> None:
        super().__init__()
        self.generator = generator

    def __len__(self) -> int:
        return len(self.generator)

    def __getitem__(self, i: int):
        return self.generator[i]

    def on_epoch_end(self) -> None:
        self.generator.on_epoch_end()
