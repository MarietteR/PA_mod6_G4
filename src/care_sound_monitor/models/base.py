"""The interface that every model follows, so training and evaluation use the same code for all."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

import numpy as np

from care_sound_monitor.config import N_CLASSES

__all__ = ["N_CLASSES", "SoundClassifier", "check_proba"]


class SoundClassifier(Protocol):
    """A model that receives one feature (F1 to F4) and gives one probability for each class.

    Each model learns its own scaling inside :meth:`fit`, from the training data only.
    """

    name: str
    feature: str  # "F1", "F2", "F3" or "F4"

    def fit(self, X: np.ndarray, y: np.ndarray, X_val: np.ndarray, y_val: np.ndarray, seed: int) -> None:
        """Train on ``(X, y)``. Keras models use the validation data for early stopping only."""

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Probabilities, shape ``(n, 50)``. Column ``i`` is class ``i``."""

    def n_trained_params(self) -> int:
        """Weights that the optimizer or the logistic regression learns (no YAMNet, PCA or scalers)."""

    def save(self, path: Path) -> None:
        """Write the model into the folder ``path``."""

    @classmethod
    def load(cls, path: Path) -> SoundClassifier:
        """Read a model written by :meth:`save`."""


def check_proba(p: np.ndarray, n: int) -> None:
    """Raise ``ValueError`` if ``p`` is not a correct output of :meth:`SoundClassifier.predict_proba`."""
    p = np.asarray(p)
    if p.shape != (n, N_CLASSES):
        raise ValueError(f"Incorrect shape {p.shape}, expected {(n, N_CLASSES)}")
    if not np.isfinite(p).all():
        raise ValueError("Some probabilities are not finite")
    if (p < 0).any():
        raise ValueError("Some probabilities are negative")
    if not np.allclose(p.sum(axis=1), 1.0, atol=1e-4):
        raise ValueError("The sum of some rows is not 1")
