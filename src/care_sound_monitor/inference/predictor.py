"""From audio to a prediction: read, check, clean, YAMNet feature, model, result.

The :class:`Predictor` receives its parts (feature function, model, labels and settings), so the
tests can give small fake parts. :meth:`Predictor.from_bundle` makes the real parts from the
serving bundle (``models/serving/``). This module does not import TensorFlow or MLflow.
"""

from __future__ import annotations

import io
import os
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Literal

import numpy as np
import soundfile as sf

from care_sound_monitor import config
from care_sound_monitor.preprocessing.audio import AudioConfig, preprocess_clip

SERVING_DIR: Path = config.PROJECT_ROOT / "models" / "serving"
#: Environment variable with the bundle folder of :func:`default_predictor`.
BUNDLE_ENV: str = "CSM_BUNDLE_DIR"
#: Noise seed name of the audio that has no file name (see ``preprocess_clip``).
DEFAULT_NAME: str = "inference"

AudioInput = str | Path | bytes | np.ndarray


class AudioError(ValueError):
    """The input is not audio that the model can use. ``kind`` tells why.

    ``"decode"``: the data is not audio. ``"invalid"``: it is audio, but too short, too long or silent.
    """

    def __init__(self, message: str, kind: Literal["decode", "invalid"]) -> None:
        super().__init__(message)
        self.kind = kind


@dataclass(frozen=True)
class ClassScore:
    class_id: int
    label: str
    probability: float


@dataclass(frozen=True)
class Prediction:
    """Result of one clip. ``top`` is sorted by probability, highest first."""

    top: list[ClassScore]
    use_group: str
    alert: bool
    audio_seconds: float
    model: dict[str, str]

    @property
    def label(self) -> str:
        return self.top[0].label

    @property
    def class_id(self) -> int:
        return self.top[0].class_id

    @property
    def probability(self) -> float:
        return self.top[0].probability

    def pairs(self) -> list[tuple[str, float]]:
        """``[(label, probability), ...]``: the format of the Phase 3 inference interface."""
        return [(s.label, s.probability) for s in self.top]


# --------------------------------------------------------------------------- #
# Reading and checks
# --------------------------------------------------------------------------- #
def read_audio(audio: AudioInput, sr: int | None = None, min_seconds: float = 0.0,
               max_seconds: float = float("inf")) -> tuple[np.ndarray, int]:
    """Mono ``float32`` wave and its sample rate. Raises :class:`AudioError`.

    ``audio`` is a file path, the bytes of a file (WAV, FLAC, OGG), or a wave (then ``sr`` is required).
    """
    if isinstance(audio, np.ndarray):
        if sr is None or sr <= 0:
            raise AudioError("A wave needs its sample rate (sr)", "invalid")
        y = np.asarray(audio, dtype=np.float32)
        if y.ndim == 2:  # (samples, channels), as soundfile gives it
            y = y.mean(axis=1)
        if y.ndim != 1:
            raise AudioError(f"A wave must have 1 or 2 dimensions, not {y.ndim}", "invalid")
    else:
        if isinstance(audio, str | Path) and not Path(audio).is_file():
            raise AudioError(f"File not found: {audio}", "decode")
        source = io.BytesIO(audio) if isinstance(audio, bytes | bytearray) else str(audio)
        try:
            data, sr = sf.read(source, dtype="float32", always_2d=True)
        except (RuntimeError, ValueError, TypeError, OSError) as e:  # sf.LibsndfileError is a RuntimeError
            raise AudioError(f"The data is not a readable audio file (WAV, FLAC or OGG): {e}", "decode") from e
        y = data.mean(axis=1) if data.shape[1] > 1 else data[:, 0]

    y = np.ascontiguousarray(y, dtype=np.float32)
    seconds = len(y) / sr
    if not np.isfinite(y).all():
        raise AudioError("The audio has values that are not finite", "invalid")
    if seconds < min_seconds:
        raise AudioError(f"The audio is too short: {seconds:.2f} s (minimum {min_seconds} s)", "invalid")
    if seconds > max_seconds:
        raise AudioError(f"The audio is too long: {seconds:.1f} s (maximum {max_seconds} s)", "invalid")
    if not np.any(y):
        raise AudioError("The audio is silent (all samples are zero)", "invalid")
    return y, int(sr)


# --------------------------------------------------------------------------- #
# Predictor
# --------------------------------------------------------------------------- #
class Predictor:
    """Audio -> :class:`Prediction`, with the same cleaning and feature as the training.

    ``embed`` changes a clean 16 kHz wave into the model feature (2048 values for F4).
    ``model`` has ``predict_proba``. ``labels`` has one ``{"class_id", "label", "use_group"}``
    for each class, ordered by ``class_id``. ``settings`` is the content of ``serving_config.json``.
    """

    def __init__(self, embed: Callable[[np.ndarray], np.ndarray], model, labels: list[dict],
                 settings: dict) -> None:
        if [item["class_id"] for item in labels] != list(range(len(labels))):
            raise ValueError("labels must be ordered by class_id, from 0")
        self.embed, self.model, self.labels, self.settings = embed, model, labels, settings
        self.cfg = AudioConfig(**settings["audio"])
        self.serving = settings["serving"]

    @classmethod
    def from_bundle(cls, path: Path = SERVING_DIR, warm_up: bool = True) -> Predictor:
        """Load the bundle one time (YAMNet and the model). ``warm_up`` does one prediction on silence."""
        from care_sound_monitor.inference.bundle import load_bundle

        model, embed, labels, settings = load_bundle(path)
        predictor = cls(embed, model, labels, settings)
        if warm_up:
            predictor._probabilities(np.zeros(predictor.cfg.n_samples, dtype=np.float32))
        return predictor

    @property
    def info(self) -> dict:
        """The origin of the model and the serving values (``serving_config.json`` without ``audio``)."""
        return {k: v for k, v in self.settings.items() if k != "audio"}

    def _probabilities(self, wave_16k: np.ndarray) -> np.ndarray:
        x = np.asarray(self.embed(wave_16k), dtype=np.float32)[None, :]
        proba = np.asarray(self.model.predict_proba(x), dtype=np.float64)[0]
        if proba.shape != (len(self.labels),):
            raise RuntimeError(f"The model gave {proba.shape} probabilities for {len(self.labels)} labels")
        return proba

    def predict(self, audio: AudioInput, sr: int | None = None, top_k: int | None = None,
                name: str | None = None) -> Prediction:
        """Classify one clip. Only its first 5 seconds (after the silence is trimmed) are used.

        ``name`` sets the seed of the pink noise of ``preprocess_clip``. By default it is the
        file name of a path, or ``"inference"``. The same input and name give the same result.
        """
        top_k = self.serving["top_k"] if top_k is None else top_k
        if not 1 <= top_k <= len(self.labels):
            raise ValueError(f"top_k must be between 1 and {len(self.labels)}, not {top_k}")
        if name is None:
            name = Path(audio).name if isinstance(audio, str | Path) else DEFAULT_NAME

        y, rate = read_audio(audio, sr, self.serving["min_seconds"], self.serving["max_seconds"])
        wave, _ = preprocess_clip(y, rate, name, self.cfg)
        proba = self._probabilities(wave)

        order = np.argsort(-proba, kind="stable")[:top_k]
        top = [ClassScore(int(i), self.labels[i]["label"], float(proba[i])) for i in order]
        group = self.labels[top[0].class_id]["use_group"]
        alert = (group in self.serving["alert_groups"]
                 and top[0].probability >= self.serving["alert_min_probability"])
        return Prediction(top=top, use_group=group, alert=bool(alert), audio_seconds=round(len(y) / rate, 3),
                          model={"name": str(self.settings["model_name"]),
                                 "version": str(self.settings["registry_version"])})


@cache
def default_predictor() -> Predictor:
    """The predictor of the bundle in ``$CSM_BUNDLE_DIR`` (default ``models/serving/``), loaded one time."""
    return Predictor.from_bundle(Path(os.environ.get(BUNDLE_ENV, SERVING_DIR)))


def predict(audio: AudioInput, sr: int | None = None, top_k: int | None = None,
            name: str | None = None) -> Prediction:
    """:meth:`Predictor.predict` of :func:`default_predictor`. The bundle loads at the first call only."""
    return default_predictor().predict(audio, sr, top_k, name)
