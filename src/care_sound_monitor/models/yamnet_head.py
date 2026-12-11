"""Model M2: a small Keras head on the YAMNet embeddings (F4). YAMNet itself does not train."""

from __future__ import annotations

import keras
from keras import layers

from care_sound_monitor.models.base import N_CLASSES
from care_sound_monitor.models.keras_base import KerasClassifier, compile_model

INPUT_SHAPE: tuple[int] = (2048,)


def build_head(units: int = 0, dropout: float = 0.3, learning_rate: float = 0.001) -> keras.Model:
    """BatchNorm, dropout, [Dense ``units``, dropout] and softmax. ``units=0`` gives a linear head."""
    net = keras.Sequential(name="M2_yamnet_head")
    net.add(keras.Input(INPUT_SHAPE))
    net.add(layers.BatchNormalization())
    net.add(layers.Dropout(dropout))
    if units:
        net.add(layers.Dense(units, activation="relu"))
        net.add(layers.Dropout(dropout))
    net.add(layers.Dense(N_CLASSES, activation="softmax"))
    return compile_model(net, learning_rate)


class YamnetHead(KerasClassifier):
    """M2. Its input ``X`` is ``(n, 2048)``; BatchNorm does the scaling."""

    name = "M2"
    feature = "F4"

    def build(self) -> keras.Model:
        p = self.params
        return build_head(p["units"], p["dropout"], p["learning_rate"])
