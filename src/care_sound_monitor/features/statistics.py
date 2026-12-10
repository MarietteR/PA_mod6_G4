"""Feature F2: statistics over time of the log-mel spectrogram."""

from __future__ import annotations

import numpy as np


def logmel_statistics(logmel: np.ndarray, mfcc: np.ndarray) -> np.ndarray:
    """Summarise each clip: ``(n, 64, 251)`` log-mel and ``(n, 40)`` MFCC statistics -> ``(n, 360)``.

    Columns, in this order, for each of the 64 mel bands: mean (0-63), standard
    deviation (64-127), 10th percentile (128-191), 90th percentile (192-255) and
    standard deviation of the frame-to-frame change (256-319). Columns 320-359
    are the MFCC statistics (F1).
    """
    if len(logmel) != len(mfcc):
        raise ValueError(f"Different number of rows: {len(logmel)} log-mel and {len(mfcc)} MFCC")
    x = np.asarray(logmel)
    p10, p90 = np.percentile(x, [10, 90], axis=2)
    change = np.diff(x, axis=2).std(axis=2)
    return np.hstack([x.mean(axis=2), x.std(axis=2), p10, p90, change, mfcc]).astype(np.float32)
