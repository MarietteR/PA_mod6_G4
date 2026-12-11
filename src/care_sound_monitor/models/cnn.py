"""Model M1: a small CNN on the log-mel image (F3), trained from zero."""

from __future__ import annotations

import keras
import numpy as np
import pandas as pd
from keras import layers

from care_sound_monitor.models.base import N_CLASSES
from care_sound_monitor.models.keras_base import KerasClassifier, compile_model
from care_sound_monitor.preprocessing import LogMelBatchGenerator, train_statistics
from care_sound_monitor.training.data import KerasBatches

INPUT_SHAPE: tuple[int, int, int] = (64, 251, 1)
FILTERS: tuple[int, ...] = (32, 64, 128, 256, 256)


def build_cnn(blocks: int = 4, dropout: float = 0.4, learning_rate: float = 0.001,
              bn_momentum: float = 0.9) -> keras.Model:
    """``blocks`` x [Conv2D 3x3, BatchNorm, ReLU, MaxPool 2x2], global average, dropout and softmax.

    ``bn_momentum``: with the Keras default (0.99) and only 38 batches for each epoch, the BatchNorm
    averages need about 9 epochs to become stable. Until then ``val_loss`` has no meaning, and early
    stopping can end the training before the model learns.
    """
    if not 1 <= blocks <= len(FILTERS):
        raise ValueError(f"blocks must be between 1 and {len(FILTERS)}, not {blocks}")
    net = keras.Sequential(name="M1_small_cnn")
    net.add(keras.Input(INPUT_SHAPE))
    for filters in FILTERS[:blocks]:
        # The convolution has no bias, because BatchNorm has its own.
        net.add(layers.Conv2D(filters, 3, padding="same", use_bias=False))
        net.add(layers.BatchNormalization(momentum=bn_momentum))
        net.add(layers.ReLU())
        net.add(layers.MaxPooling2D(2))
    net.add(layers.GlobalAveragePooling2D())
    net.add(layers.Dropout(dropout))
    net.add(layers.Dense(N_CLASSES, activation="softmax"))
    return compile_model(net, learning_rate)


class CnnModel(KerasClassifier):
    """M1. Its input ``X`` is ``(n, 64, 251)`` in dB; the model standardises it."""

    name = "M1"
    feature = "F3"

    def __init__(self, params: dict, training: dict) -> None:
        super().__init__(params, training)
        self.stats: tuple[float, float] | None = None  # mean and deviation of the training data

    def build(self) -> keras.Model:
        p = self.params
        return build_cnn(p["blocks"], p["dropout"], p["learning_rate"], p["bn_momentum"])

    def _learn_scaling(self, X) -> None:
        self.stats = train_statistics(X, np.arange(len(X)))

    def _batches(self, X, y, seed: int) -> KerasBatches:
        table = pd.DataFrame({"idx": np.arange(len(X)), "target": np.asarray(y)})
        return KerasBatches(LogMelBatchGenerator(
            X, table, self.stats, batch_size=self.training["batch_size"],
            shuffle=True, augment=self.params["augment"], seed=seed))

    def _prepare(self, X) -> np.ndarray:
        mean, std = self.stats
        return ((np.asarray(X, dtype=np.float32) - mean) / std)[..., np.newaxis]

    def _extra_settings(self) -> dict:
        return {"mean": self.stats[0], "std": self.stats[1]}

    def _restore_settings(self, settings: dict) -> None:
        self.stats = (settings["mean"], settings["std"])
