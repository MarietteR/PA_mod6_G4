"""Model features F1-F4 (TDSP stage: modeling, feature extraction).

Importing this package does not import TensorFlow; only :func:`load_yamnet` does.
"""

from care_sound_monitor.features.embeddings import (
    embed_clip,
    embed_files,
    embed_frames,
    fetch_yamnet,
    load_yamnet,
    pool_frames,
)
from care_sound_monitor.features.statistics import logmel_statistics
from care_sound_monitor.features.store import FEATURES_DIR, load_features, save_features, verify_features

__all__ = [
    "FEATURES_DIR",
    "embed_clip",
    "embed_files",
    "embed_frames",
    "fetch_yamnet",
    "load_features",
    "load_yamnet",
    "logmel_statistics",
    "pool_frames",
    "save_features",
    "verify_features",
]
