"""Feature F4: embeddings from YAMNet, a network pretrained on AudioSet.

YAMNet takes a 16 kHz waveform and returns one 1,024-value embedding for each
0.96 s window, every 0.48 s: 10 frames for a 5 s clip. :func:`pool_frames` joins
the frames into one vector per clip.

YAMNet gives near-silent frames embeddings up to 20 times larger than normal. The
Phase 2 cleaning fills short clips with a very quiet noise, so these frames would
show the model which clips were trimmed. :func:`loud_frames` finds them, to leave
them out of the pooling.

The model is loaded with ``tf.saved_model.load``, because ``tensorflow-hub``
does not import with recent ``setuptools`` versions.
"""

from __future__ import annotations

import os
import shutil
import tarfile
import tempfile
from collections.abc import Iterable
from functools import partial
from pathlib import Path

import numpy as np

from care_sound_monitor.database import download_archive
from care_sound_monitor.preprocessing import AudioConfig, preprocess_clip, read_mono, resample

EMBEDDING_SIZE: int = 1024
WINDOW, HOP = 15_360, 7_680  # samples of one YAMNet frame and its step, at 16 kHz
POOLING_METHODS: tuple[str, ...] = ("mean", "max", "mean_max", "mean_std")


# --------------------------------------------------------------------------- #
# Model
# --------------------------------------------------------------------------- #
def fetch_yamnet(url: str, sha256: str, dest: Path) -> Path:
    """Download and extract YAMNet into ``dest``; returns the SavedModel folder.

    The checksum is verified before extraction, also for a cached archive. A
    wrong checksum raises :class:`~care_sound_monitor.database.acquisition.ChecksumError`.
    """
    dest = Path(dest)
    archive = download_archive(url, dest / "yamnet.tar.gz", expected_sha256=sha256)
    model_dir = dest / "model"
    if not (model_dir / "saved_model.pb").exists():
        # Extract to a temporary folder first: an interrupted run leaves no partial model.
        with tempfile.TemporaryDirectory(dir=dest, prefix=".extract-") as tmp:
            with tarfile.open(archive) as tar:
                tar.extractall(Path(tmp) / "model", filter="data")
            shutil.rmtree(model_dir, ignore_errors=True)
            (Path(tmp) / "model").rename(model_dir)
    return model_dir


def load_yamnet(path: Path):
    """Load the YAMNet SavedModel (imports TensorFlow)."""
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    import tensorflow as tf

    return tf.saved_model.load(str(path))


# --------------------------------------------------------------------------- #
# Embeddings
# --------------------------------------------------------------------------- #
def embed_frames(model, wave_16k: np.ndarray) -> np.ndarray:
    """Embeddings of one 16 kHz clip, shape ``(n_frames, 1024)`` (10 frames for 5 s)."""
    _scores, embeddings, _spectrogram = model(np.asarray(wave_16k, dtype=np.float32))
    return np.asarray(embeddings, dtype=np.float32)


def frame_levels(wave_16k: np.ndarray) -> np.ndarray:
    """RMS level (dBFS) of each window that YAMNet sees: ``(n_frames,)``, in the order of :func:`embed_frames`."""
    wave = np.asarray(wave_16k, dtype=np.float64)
    n_frames = 1 + max(0, int(np.ceil((len(wave) - WINDOW) / HOP)))  # YAMNet pads the last window
    power = [np.mean(wave[i * HOP:i * HOP + WINDOW] ** 2) for i in range(n_frames)]
    return 10.0 * np.log10(np.maximum(power, 1e-20))


def loud_frames(levels: np.ndarray, min_level: float) -> np.ndarray:
    """Mask of the frames at ``min_level`` dBFS or more: ``(..., n_frames)`` booleans.

    If all the frames of a clip are below the limit, only its loudest frame stays.
    """
    levels = np.asarray(levels)
    keep = levels >= min_level
    return np.where(keep.any(axis=-1, keepdims=True), keep, levels == levels.max(axis=-1, keepdims=True))


def pool_frames(frames: np.ndarray, method: str = "mean_max", keep: np.ndarray | None = None) -> np.ndarray:
    """Join frames over time: ``(..., n_frames, 1024)`` -> ``(..., 1024)`` or ``(..., 2048)``.

    ``keep`` is a ``(..., n_frames)`` mask, e.g. from :func:`loud_frames`; the other frames do not count.
    """
    if method not in POOLING_METHODS:
        raise ValueError(f"Unknown pooling {method!r}; use one of: {', '.join(POOLING_METHODS)}")
    mask = np.ones(frames.shape[:-1], dtype=bool) if keep is None else np.asarray(keep, dtype=bool)
    where = np.broadcast_to(mask[..., None], frames.shape)
    parts = {"mean": partial(np.mean, where=where), "std": partial(np.std, where=where),
             "max": partial(np.max, where=where, initial=-np.inf)}
    pooled = [parts[p](frames, axis=-2) for p in method.split("_")]
    return np.concatenate(pooled, axis=-1).astype(np.float32)


def embed_clip(model, wave_16k: np.ndarray, method: str = "mean_max",
               min_level: float | None = None) -> np.ndarray:
    """Pooled embedding of one 16 kHz clip: ``(2048,)`` with the default pooling.

    ``min_level`` (dBFS) ignores the silent frames. Use the value of ``params.yaml``.
    """
    keep = None if min_level is None else loud_frames(frame_levels(wave_16k), min_level)
    return pool_frames(embed_frames(model, wave_16k), method, keep)


def embed_files(model, paths: Iterable[str], filenames: Iterable[str], cfg: AudioConfig,
                clean: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """Embeddings and levels of the frames of many WAV files, in order.

    Returns ``(frames, levels)`` with the shapes ``(n, n_frames, 1024)`` and ``(n, n_frames)``.
    ``clean=True`` applies the Phase 2 cleaning (:func:`preprocess_clip`), as the
    final features do; ``clean=False`` only resamples, for comparison.
    """
    frames, levels = [], []
    for path, filename in zip(paths, filenames, strict=True):
        y, sr, _ = read_mono(path)
        wave = preprocess_clip(y, sr, filename, cfg)[0] if clean else resample(y, sr, cfg.sr)
        frames.append(embed_frames(model, wave))
        levels.append(frame_levels(wave))
    return np.stack(frames), np.stack(levels)
