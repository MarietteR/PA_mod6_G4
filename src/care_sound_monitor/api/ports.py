"""The port of the API: what the web layer needs from the inference core, and nothing more.

:class:`care_sound_monitor.inference.Predictor` implements this protocol. The tests use a fake.
"""

from __future__ import annotations

from typing import Protocol

# The core types. Importing them does not import TensorFlow, so the API tests can use a fake predictor.
from care_sound_monitor.inference.predictor import AudioError, ClassScore, Prediction

__all__ = ["AudioError", "ClassScore", "Prediction", "SoundPredictor"]


class SoundPredictor(Protocol):
    def predict(self, audio: bytes, top_k: int | None = None, name: str | None = None) -> Prediction:
        """Classify the bytes of one audio file. Raises :class:`AudioError` if they are not usable."""

    @property
    def info(self) -> dict:
        """The origin of the model: at least ``model_name`` and ``registry_version``."""
