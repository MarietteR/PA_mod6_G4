"""The common part of the Keras models M1 and M2: training rules, save and load."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import keras
import numpy as np

from care_sound_monitor.training.data import KerasBatches

MODEL_FILE = "model.keras"
SETTINGS_FILE = "settings.json"


def compile_model(net: keras.Model, learning_rate: float) -> keras.Model:
    """Compile with the settings that M1 and M2 share."""
    net.compile(optimizer=keras.optimizers.Adam(learning_rate),
                loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return net


class KerasClassifier:
    """Base class. A subclass gives ``name``, ``feature``, :meth:`build`, and its data preparation."""

    name: str
    feature: str

    def __init__(self, params: dict, training: dict) -> None:
        self.params = dict(params)        # section "models" of params.yaml
        self.training = dict(training)    # section "keras" of params.yaml
        self.net: keras.Model | None = None
        self.history: dict[str, list[float]] = {}

    # What a subclass defines ------------------------------------------------ #
    def build(self) -> keras.Model:
        """A new untrained network."""
        raise NotImplementedError

    def _learn_scaling(self, X: np.ndarray) -> None:
        """Learn the scaling from the training data, if the model needs one."""

    def _batches(self, X, y, seed: int) -> KerasBatches | None:
        """Training batches, or ``None`` to give the arrays to Keras."""
        return None

    def _prepare(self, X: np.ndarray) -> np.ndarray:
        """Network input for validation and prediction."""
        return np.asarray(X, dtype=np.float32)

    # Interface --------------------------------------------------------------- #
    def fit(self, X, y, X_val, y_val, seed: int) -> None:
        """Train with early stopping on ``val_loss``; keeps the weights of the best epoch."""
        keras.utils.set_random_seed(seed)
        self._learn_scaling(X)
        net = self.build()
        options: dict[str, Any] = {
            "epochs": self.training["max_epochs"],
            "validation_data": (self._prepare(X_val), np.asarray(y_val)),
            "callbacks": [keras.callbacks.EarlyStopping(
                monitor="val_loss", patience=self.training["patience"], restore_best_weights=True)],
            "verbose": 0,
        }
        batches = self._batches(X, y, seed)
        if batches is None:
            result = net.fit(self._prepare(X), np.asarray(y), batch_size=self.training["batch_size"],
                             shuffle=True, **options)
        else:
            result = net.fit(batches, shuffle=False, **options)  # the generator shuffles the clips
        self.net = net
        self.history = {k: [float(v) for v in values] for k, values in result.history.items()}

    def predict_proba(self, X) -> np.ndarray:
        if self.net is None:
            raise RuntimeError(f"{self.name} is not trained: call fit() first")
        return self.net.predict(self._prepare(X), batch_size=64, verbose=0)

    def n_trained_params(self) -> int:
        net = self.net or self.build()
        return int(sum(np.prod(w.shape) for w in net.trainable_weights))

    # Save and load ------------------------------------------------------------ #
    def _extra_settings(self) -> dict:
        """Values that the model needs besides its weights."""
        return {}

    def _restore_settings(self, settings: dict) -> None:
        """Inverse of :meth:`_extra_settings`."""

    def save(self, path: Path) -> None:
        if self.net is None:
            raise RuntimeError(f"{self.name} is not trained: call fit() first")
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        self.net.save(path / MODEL_FILE)
        settings = {"name": self.name, "params": self.params, "training": self.training,
                    **self._extra_settings()}
        (path / SETTINGS_FILE).write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> KerasClassifier:
        path = Path(path)
        settings = json.loads((path / SETTINGS_FILE).read_text(encoding="utf-8"))
        if settings["name"] != cls.name:
            raise ValueError(f"{path} has the model {settings['name']}, not {cls.name}")
        model = cls(settings["params"], settings["training"])
        model._restore_settings(settings)
        model.net = keras.models.load_model(path / MODEL_FILE)
        return model
