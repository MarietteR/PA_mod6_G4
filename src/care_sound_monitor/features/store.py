"""Save, load and check the feature arrays. Row ``i`` is always row ``i`` of the metadata table.

F1 and F3 are read from ``data/processed`` (Phase 2); F2 and F4 live in
``data/features``, because DVC deletes ``data/processed`` when it reruns Phase 2.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from care_sound_monitor import config
from care_sound_monitor.preprocessing import load_processed

FEATURES_DIR: Path = config.PROJECT_ROOT / "data" / "features"
PROCESSED_DIR: Path = config.PROJECT_ROOT / "data" / "processed"

#: Feature -> (file in ``FEATURES_DIR``, number of columns).
FEATURE_FILES: dict[str, tuple[str, int]] = {
    "F2": ("logmel_stats.npy", 360),
    "F4": ("yamnet_meanmax.npy", 2048),
}
FEATURE_NAMES: tuple[str, ...] = ("F1", "F2", "F3", "F4")


def save_features(stats: np.ndarray, yamnet: np.ndarray, out_dir: Path = FEATURES_DIR) -> dict[str, Path]:
    """Write F2 (``stats``) and F4 (``yamnet``) to ``out_dir``."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for name, array in {"F2": stats, "F4": yamnet}.items():
        paths[name] = out_dir / FEATURE_FILES[name][0]
        np.save(paths[name], array)
    return paths


def load_features(name: str, features_dir: Path = FEATURES_DIR,
                  processed_dir: Path = PROCESSED_DIR) -> tuple[np.ndarray, pd.DataFrame]:
    """Load one feature (``"F1"`` to ``"F4"``) and the metadata table."""
    if name not in FEATURE_NAMES:
        raise ValueError(f"Unknown feature {name!r}; use one of: {', '.join(FEATURE_NAMES)}")
    logmel, mfcc, table = load_processed(processed_dir)
    if name == "F1":
        x = mfcc
    elif name == "F3":
        x = logmel
    else:
        x = np.load(Path(features_dir) / FEATURE_FILES[name][0])
    if len(x) != len(table):
        raise ValueError(f"{name} has {len(x)} rows, but the metadata table has {len(table)}")
    return x, table


def verify_features(out_dir: Path = FEATURES_DIR, processed_dir: Path = PROCESSED_DIR) -> dict[str, list[int]]:
    """Check the shape and the values of the saved F2 and F4; returns their shapes."""
    shapes = {}
    for name, (_, n_columns) in FEATURE_FILES.items():
        x, table = load_features(name, out_dir, processed_dir)
        expected = (len(table), n_columns)
        if x.shape != expected:
            raise ValueError(f"{name} has the shape {x.shape}, expected {expected}")
        if not np.isfinite(x).all():
            raise ValueError(f"{name} has values that are not finite")
        shapes[name] = list(x.shape)
    return shapes
