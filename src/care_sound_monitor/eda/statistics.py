"""Descriptive statistics of the ESC-50 metadata and of the acoustic descriptors.

All functions take the tables produced by
:func:`care_sound_monitor.database.load_metadata` and
:func:`care_sound_monitor.preprocessing.audit_dataset` and return pandas
objects or plain dictionaries, so the notebook and ``scripts/eda/main.py``
report the same numbers.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

#: Acoustic descriptors computed by ``analyze_clip`` (plus ``padding_s``), in report order.
DESCRIPTORS: tuple[str, ...] = (
    "rms_dbfs", "peak", "crest_db", "clip_frac", "zero_frac", "padding_s",
    "active_s", "bw_99", "centroid_hz", "zcr", "dc_offset",
)


def dataset_overview(meta: pd.DataFrame) -> dict:
    """Size, types, missing values and duplicates of the metadata table."""
    original = ["filename", "fold", "target", "category", "esc10", "src_file", "take"]
    return {
        "n_clips": len(meta),
        "n_original_columns": len(original),
        "n_columns_after_loading": int(meta.shape[1]),
        "dtypes": {c: str(t) for c, t in meta.dtypes.items()},
        "missing_values": {c: int(v) for c, v in meta.isna().sum().items()},
        "duplicate_filenames": int(meta["filename"].duplicated().sum()),
        "duplicate_rows": int(meta[original].duplicated().sum()),
        "n_classes": int(meta["target"].nunique()),
        "n_major_categories": int(meta["major_category"].nunique()),
        "n_folds": int(meta["fold"].nunique()),
        "n_source_recordings": int(meta["src_file"].nunique()),
        "clips_per_class": {"min": int(meta.groupby("target").size().min()),
                            "max": int(meta.groupby("target").size().max())},
        "clips_per_use_group": {str(k): int(v) for k, v in
                                meta.groupby("use_group", observed=True).size().items()},
        "classes_per_use_group": {str(k): int(v) for k, v in
                                  meta.groupby("use_group", observed=True)["target"].nunique().items()},
    }


def source_recording_summary(meta: pd.DataFrame) -> dict:
    """How many clips come from each Freesound recording, and how that varies by class."""
    per_src = meta.groupby("src_file").size()
    src_per_class = meta.groupby("category", observed=True)["src_file"].nunique().sort_values()
    return {
        "clips_per_source": {int(k): int(v) for k, v in per_src.value_counts().sort_index().items()},
        "sources_with_one_clip_pct": float((per_src == 1).mean() * 100),
        "sources_per_class": {"min": int(src_per_class.min()), "median": float(src_per_class.median()),
                              "max": int(src_per_class.max())},
        "classes_fewest_sources": {str(k): int(v) for k, v in src_per_class.head(5).items()},
        "takes": {str(k): int(v) for k, v in meta["take"].value_counts().sort_index().items()},
    }


def with_padding(audit: pd.DataFrame) -> pd.DataFrame:
    """Copy of ``audit`` with ``padding_s`` = leading + trailing digital silence."""
    out = audit.copy()
    out["padding_s"] = out["lead_zero_s"] + out["tail_zero_s"]
    return out


def describe_descriptors(audit: pd.DataFrame, cols: tuple[str, ...] = DESCRIPTORS) -> pd.DataFrame:
    """``describe()`` plus skewness and kurtosis, one row per descriptor."""
    df = with_padding(audit)[list(cols)]
    out = df.describe().T
    out["skew"] = df.skew()
    out["kurtosis"] = df.kurt()
    return out


def association_with_target(audit: pd.DataFrame, cols: tuple[str, ...] = DESCRIPTORS,
                            by: str = "target") -> pd.DataFrame:
    """Kruskal-Wallis test of each descriptor across classes, with epsilon-squared effect size.

    Epsilon-squared ``H / (n - 1)`` is in [0, 1]: the share of rank variance explained
    by the class. Non-parametric because most descriptors are far from normal.
    """
    from scipy.stats import kruskal

    df = with_padding(audit)
    n = len(df)
    rows = []
    for c in cols:
        groups = [g[c].to_numpy() for _, g in df.groupby(by, observed=True)]
        if np.ptp(df[c].to_numpy()) == 0:
            rows.append({"descriptor": c, "H": 0.0, "p_value": 1.0, "epsilon_sq": 0.0})
            continue
        h, p = kruskal(*groups)
        rows.append({"descriptor": c, "H": float(h), "p_value": float(p), "epsilon_sq": float(h / (n - 1))})
    return pd.DataFrame(rows).set_index("descriptor").sort_values("epsilon_sq", ascending=False)


def mutual_information_ranking(features: pd.DataFrame, target: pd.Series, seed: int = 42) -> pd.Series:
    """Mutual information (nats) between each feature column and the class, highest first."""
    from sklearn.feature_selection import mutual_info_classif

    mi = mutual_info_classif(features.to_numpy(np.float64), target.to_numpy(), random_state=seed)
    return pd.Series(mi, index=features.columns, name="mutual_information").sort_values(ascending=False)


def redundant_pairs(corr: pd.DataFrame, threshold: float = 0.7) -> pd.Series:
    """Descriptor pairs whose absolute correlation exceeds ``threshold``, strongest first."""
    upper = corr.where(np.triu(np.ones(corr.shape, dtype=bool), k=1)).stack()
    strong = upper[upper.abs() > threshold]
    return strong.reindex(strong.abs().sort_values(ascending=False).index)
