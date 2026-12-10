"""Feature F4: embeddings from YAMNet, a network pretrained on AudioSet.

YAMNet takes a 16 kHz waveform and returns one 1,024-value embedding for each
0.96 s window, every 0.48 s: 10 frames for a 5 s clip. :func:`pool_frames` joins
the frames into one vector per clip.

The model is loaded with ``tf.saved_model.load``, because ``tensorflow-hub``
does not import with recent ``setuptools`` versions.
"""

from __future__ import annotations

import os
import shutil
import tarfile
import tempfile
from collections.abc import Iterable
from pathlib import Path

import numpy as np

from care_sound_monitor.database import download_archive
from care_sound_monitor.preprocessing import AudioConfig, preprocess_clip, read_mono, resample

EMBEDDING_SIZE: int = 1024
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


def pool_frames(frames: np.ndarray, method: str = "mean_max") -> np.ndarray:
    """Join frames over time: ``(..., n_frames, 1024)`` -> ``(..., 1024)`` or ``(..., 2048)``."""
    if method not in POOLING_METHODS:
        raise ValueError(f"Unknown pooling {method!r}; use one of: {', '.join(POOLING_METHODS)}")
    parts = {"mean": np.mean, "max": np.max, "std": np.std}
    pooled = [parts[p](frames, axis=-2) for p in method.split("_")]
    return np.concatenate(pooled, axis=-1).astype(np.float32)


def embed_clip(model, wave_16k: np.ndarray, method: str = "mean_max") -> np.ndarray:
    """Pooled embedding of one 16 kHz clip: ``(2048,)`` with the default pooling."""
    return pool_frames(embed_frames(model, wave_16k), method)


def embed_files(model, paths: Iterable[str], filenames: Iterable[str], cfg: AudioConfig,
                clean: bool = True) -> np.ndarray:
    """Frame embeddings of many WAV files, in order: ``(n, n_frames, 1024)``.

    ``clean=True`` applies the Phase 2 cleaning (:func:`preprocess_clip`), as the
    final features do; ``clean=False`` only resamples, for comparison.
    """
    out = []
    for path, filename in zip(paths, filenames, strict=True):
        y, sr, _ = read_mono(path)
        wave = preprocess_clip(y, sr, filename, cfg)[0] if clean else resample(y, sr, cfg.sr)
        out.append(embed_frames(model, wave))
    return np.stack(out)
