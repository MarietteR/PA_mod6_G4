"""Metrics and intervals (TDSP stage: modeling, evaluation)."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.metrics import f1_score, precision_recall_fscore_support

from care_sound_monitor.config import N_CLASSES

LABELS = range(N_CLASSES)


def in_top_k(y: np.ndarray, proba: np.ndarray, k: int = 5) -> np.ndarray:
    """True if the correct class is one of the ``k`` most probable ones."""
    return (np.argsort(-np.asarray(proba), axis=1, kind="stable")[:, :k] == np.asarray(y)[:, None]).any(axis=1)


def prediction_metrics(y: np.ndarray, pred: np.ndarray, in_top5: np.ndarray) -> dict[str, float]:
    """Accuracy, top-5 accuracy and macro-F1 from saved predictions."""
    y, pred = np.asarray(y), np.asarray(pred)
    return {"accuracy": float((y == pred).mean()), "top5": float(np.mean(in_top5)),
            "macro_f1": float(f1_score(y, pred, labels=LABELS, average="macro", zero_division=0))}


def classification_metrics(y: np.ndarray, proba: np.ndarray) -> dict[str, float]:
    """Accuracy, top-5 accuracy and macro-F1 from probabilities."""
    return prediction_metrics(y, np.argmax(proba, axis=1), in_top_k(y, proba))


def per_class_table(y: np.ndarray, pred: np.ndarray, names: Sequence[str]) -> pd.DataFrame:
    """Precision, recall, F1 and number of clips of the 50 classes, in the order of ``names``."""
    p, r, f, n = precision_recall_fscore_support(y, pred, labels=LABELS, zero_division=0)
    return pd.DataFrame({"precision": p, "recall": r, "f1": f, "support": n}, index=list(names))


def group_f1(y: np.ndarray, pred: np.ndarray, class_groups: Sequence[str]) -> dict[str, float]:
    """Mean F1 of the classes of each use group; ``class_groups[i]`` is the group of class ``i``."""
    f1 = pd.Series(f1_score(y, pred, labels=LABELS, average=None, zero_division=0))
    return {str(g): float(v) for g, v in f1.groupby(np.asarray(class_groups)).mean().items()}


def wilson_interval(hits: int, n: int, confidence: float = 0.95) -> tuple[float, float]:
    """Wilson interval of a proportion. It is correct for small samples, such as 40 clips."""
    if n <= 0:
        raise ValueError("n must be positive")
    z = float(norm.ppf(0.5 + confidence / 2))
    p = hits / n
    center = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return max(0.0, float(center - half)), min(1.0, float(center + half))


def urgent_metrics(y: np.ndarray, pred: np.ndarray, class_id: int, confidence: float = 0.95) -> dict:
    """Detection of the urgent class: recall with its interval, precision and false alarms (clips)."""
    y, pred = np.asarray(y), np.asarray(pred)
    hits, clips = int(((y == class_id) & (pred == class_id)).sum()), int((y == class_id).sum())
    false_alarms = int(((y != class_id) & (pred == class_id)).sum())
    low, high = wilson_interval(hits, clips, confidence)
    alarms = hits + false_alarms
    return {"hits": hits, "clips": clips, "recall": hits / clips, "recall_low": low, "recall_high": high,
            "false_alarms": false_alarms, "precision": hits / alarms if alarms else 0.0}


def _weighted_macro_f1(y: np.ndarray, pred: np.ndarray, weights: np.ndarray) -> float:
    """Macro-F1 of a sample in which clip ``i`` is ``weights[i]`` times."""
    tp = np.bincount(y[y == pred], weights[y == pred], N_CLASSES)
    total = np.bincount(y, weights, N_CLASSES) + np.bincount(pred, weights, N_CLASSES)
    return float(np.divide(2 * tp, total, out=np.zeros(N_CLASSES), where=total > 0).mean())


def bootstrap_gain(y: np.ndarray, pred_a: np.ndarray, pred_b: np.ndarray, groups: np.ndarray, n: int = 1000,
                   seed: int = 42, confidence: float = 0.95) -> dict[str, float]:
    """Macro-F1 of model A minus model B, with a paired bootstrap interval.

    Each sample takes complete recordings (``groups``), because the clips of one recording
    are not independent.
    """
    y, pred_a, pred_b = (np.asarray(v, dtype=int) for v in (y, pred_a, pred_b))
    names, code = np.unique(np.asarray(groups).astype(str), return_inverse=True)
    rng = np.random.default_rng(seed)
    gains = []
    for _ in range(n):
        times = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names))
        w = times[code].astype(float)
        gains.append(_weighted_macro_f1(y, pred_a, w) - _weighted_macro_f1(y, pred_b, w))
    tail = 100 * (1 - confidence) / 2
    low, high = np.percentile(gains, [tail, 100 - tail])
    ones = np.ones(len(y))
    return {"gain": _weighted_macro_f1(y, pred_a, ones) - _weighted_macro_f1(y, pred_b, ones),
            "low": float(low), "high": float(high)}
