"""Dataset-level preprocessing of ESC-50 (raw data v1 -> processed data v2).

``process_dataset`` reads every clip once, measures it before and after
cleaning, and extracts log-mel spectrograms and MFCC statistics.
``save_processed`` / ``verify_processed`` write and check the artefacts in
``data/processed``. The functions take the metadata table from
:func:`care_sound_monitor.database.load_metadata`.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from care_sound_monitor.preprocessing.audio import (
    AudioConfig,
    analyze_clip,
    extract_logmel,
    extract_mfcc_stats,
    preprocess_clip,
    read_mono,
)

#: Low-level descriptors that say nothing about *what* the sound is.
#: A classifier that predicts the class from these alone is learning recording artefacts.
ARTIFACT_FEATURES: tuple[str, ...] = (
    "rms_dbfs", "peak", "zero_frac", "lead_zero_s", "tail_zero_s", "active_s", "bw_99",
)
#: Subset that only describes where the digital-silence padding is (what the cleaning removes).
PADDING_FEATURES: tuple[str, ...] = ("lead_zero_s", "tail_zero_s")

LOGMEL_FILE = "logmel_features.npy"
MFCC_FILE = "mfcc_stats.npy"
METADATA_FILE = "metadata_processed.csv"
CONFIG_FILE = "preprocessing_config.json"

#: Default parameters (data version v2).
DEFAULT_CONFIG = AudioConfig()

_ID_COLUMNS = ["filename", "fold", "target", "category", "major_category", "use_group", "esc10", "src_file", "take"]


# --------------------------------------------------------------------------- #
# Audit and quality flags
# --------------------------------------------------------------------------- #
def _audit_one(path: str, cfg: AudioConfig) -> dict:
    y, sr, n_channels = read_mono(path)
    return {"sr": sr, "channels": n_channels, **analyze_clip(y, sr, cfg)}


def audit_dataset(meta: pd.DataFrame, cfg: AudioConfig = DEFAULT_CONFIG, n_jobs: int = -1) -> pd.DataFrame:
    """Acoustic descriptors of every raw clip, one row per row of ``meta`` (same order)."""
    rows = Parallel(n_jobs=n_jobs)(delayed(_audit_one)(p, cfg) for p in meta["path"])
    stats = pd.DataFrame(rows, index=meta.index)
    out = pd.concat([meta[[c for c in _ID_COLUMNS if c in meta.columns]], stats], axis=1)
    return add_quality_flags(out, cfg)


def add_quality_flags(audit: pd.DataFrame, cfg: AudioConfig = DEFAULT_CONFIG) -> pd.DataFrame:
    """Boolean quality flags derived from the descriptors of :func:`audit_dataset`."""
    audit = audit.copy()
    audit["is_silent"] = audit["rms_dbfs"] < cfg.silence_dbfs
    audit["is_clipped"] = audit["clip_frac"] > cfg.clipping_fraction
    audit["is_padded"] = (audit["lead_zero_s"] + audit["tail_zero_s"]) > 0.05
    audit["is_short_event"] = audit["active_s"] < 1.0
    # More than 1 % of the energy lies above 8 kHz and is removed by resampling to 16 kHz.
    audit["is_hf_rich"] = audit["bw_99"] > cfg.sr / 2
    return audit


# --------------------------------------------------------------------------- #
# Splits
# --------------------------------------------------------------------------- #
def assign_splits(meta: pd.DataFrame, cfg: AudioConfig = DEFAULT_CONFIG) -> pd.DataFrame:
    """Add ``split_official`` (fold -> train/val/test), ``cross_fold_src`` and ``split``.

    ``split`` equals ``split_official`` except for clips whose source recording
    appears in more than one fold (a known ESC-50 quirk, 9 clips): those are
    marked ``"excluded"`` so no recording is shared between train, val and test.
    """
    out = meta.copy()
    out["split_official"] = out["fold"].map(cfg.split_by_fold)
    folds_per_src = out.groupby("src_file", observed=True)["fold"].transform("nunique")
    out["cross_fold_src"] = folds_per_src > 1
    out["split"] = out["split_official"].where(~out["cross_fold_src"], "excluded")
    return out


# --------------------------------------------------------------------------- #
# Leakage probe
# --------------------------------------------------------------------------- #
def leakage_probe(df: pd.DataFrame, features: tuple[str, ...] | list[str], seed: int = 42) -> dict:
    """Accuracy of a random forest that sees only ``features``, with the 5 predefined folds as CV.

    Accuracy well above chance (1/50) means those features identify the class
    without describing the sound, i.e. a model could take that shortcut.
    """
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import PredefinedSplit, cross_val_score

    if df["fold"].nunique() < 2:
        return {"mean_acc": float("nan"), "std_acc": float("nan"), "chance": 1.0 / df["target"].nunique()}
    clf = RandomForestClassifier(n_estimators=300, random_state=seed, n_jobs=-1)
    scores = cross_val_score(clf, df[list(features)].to_numpy(np.float64), df["target"].to_numpy(),
                             cv=PredefinedSplit(df["fold"].to_numpy()), scoring="accuracy")
    return {"features": list(features), "mean_acc": float(scores.mean()), "std_acc": float(scores.std()),
            "per_fold": [float(s) for s in scores], "chance": 1.0 / df["target"].nunique()}


# --------------------------------------------------------------------------- #
# Processing
# --------------------------------------------------------------------------- #
@dataclass
class ProcessedDataset:
    """Output of :func:`process_dataset`. Row ``i`` of every array matches row ``i`` of ``table``."""

    logmel: np.ndarray          #: (n_clips, n_mels, n_frames) float32, dB
    mfcc: np.ndarray            #: (n_clips, 2 * n_mfcc) float32
    table: pd.DataFrame         #: ids, splits, cleaning info and post-cleaning descriptors
    raw_audit: pd.DataFrame     #: descriptors of the original clips (with quality flags)


def _process_one(path: str, filename: str, cfg: AudioConfig) -> tuple[dict, dict, np.ndarray, np.ndarray]:
    y_raw, sr_raw, n_channels = read_mono(path)
    raw_stats = {"sr": sr_raw, "channels": n_channels, **analyze_clip(y_raw, sr_raw, cfg)}
    y_clean, info = preprocess_clip(y_raw, sr_raw, filename, cfg)
    post_stats = analyze_clip(y_clean, cfg.sr, cfg)
    mel = extract_logmel(y_clean, cfg)
    return raw_stats, {**info, **post_stats}, mel, extract_mfcc_stats(mel, cfg)


def process_dataset(meta: pd.DataFrame, cfg: AudioConfig = DEFAULT_CONFIG,
                    n_jobs: int = -1) -> ProcessedDataset:
    """Clean every clip of ``meta`` and extract its features (one read per file)."""
    meta = assign_splits(meta.reset_index(drop=True), cfg)
    results = Parallel(n_jobs=n_jobs)(
        delayed(_process_one)(p, f, cfg) for p, f in zip(meta["path"], meta["filename"], strict=True)
    )
    raw_rows, post_rows, mels, mfccs = zip(*results, strict=True)

    logmel = np.stack(mels).astype(np.float32)
    expected = (len(meta), cfg.n_mels, cfg.n_frames)
    if logmel.shape != expected:
        raise RuntimeError(f"Unexpected log-mel shape {logmel.shape}, expected {expected}")

    ids = meta[[c for c in _ID_COLUMNS if c in meta.columns]
               + ["split_official", "cross_fold_src", "split"]]
    raw_audit = add_quality_flags(pd.concat([ids, pd.DataFrame(raw_rows)], axis=1), cfg)
    table = pd.concat([ids, pd.DataFrame(post_rows)], axis=1)
    table.insert(0, "idx", np.arange(len(table)))
    return ProcessedDataset(logmel, np.stack(mfccs).astype(np.float32), table, raw_audit)


# --------------------------------------------------------------------------- #
# Persistence
# --------------------------------------------------------------------------- #
def save_processed(data: ProcessedDataset, out_dir: Path, cfg: AudioConfig) -> dict[str, Path]:
    """Write arrays, metadata and the configuration used to ``out_dir``."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {name: out_dir / name for name in (LOGMEL_FILE, MFCC_FILE, METADATA_FILE, CONFIG_FILE)}
    np.save(paths[LOGMEL_FILE], data.logmel)
    np.save(paths[MFCC_FILE], data.mfcc)
    data.table.to_csv(paths[METADATA_FILE], index=False)
    cfg_dict = asdict(cfg) | {"n_samples": cfg.n_samples, "n_frames": cfg.n_frames}
    paths[CONFIG_FILE].write_text(json.dumps(cfg_dict, indent=2) + "\n", encoding="utf-8")
    return paths


def load_processed(out_dir: Path, mmap: bool = True) -> tuple[np.ndarray, np.ndarray, pd.DataFrame]:
    """Load ``(logmel, mfcc, table)`` written by :func:`save_processed`."""
    out_dir = Path(out_dir)
    logmel = np.load(out_dir / LOGMEL_FILE, mmap_mode="r" if mmap else None)
    mfcc = np.load(out_dir / MFCC_FILE)
    table = pd.read_csv(out_dir / METADATA_FILE, dtype={"src_file": "string", "filename": "string"})
    return logmel, mfcc, table


def verify_processed(out_dir: Path, cfg: AudioConfig) -> dict:
    """Re-load the artefacts and check shapes, order, finiteness and split isolation.

    Raises ``AssertionError`` on the first failed check; returns split sizes otherwise.
    """
    logmel, mfcc, table = load_processed(out_dir)
    n = len(table)
    assert logmel.shape == (n, cfg.n_mels, cfg.n_frames), f"log-mel shape {logmel.shape}"
    assert mfcc.shape == (n, 2 * cfg.n_mfcc), f"MFCC shape {mfcc.shape}"
    assert (table["idx"].to_numpy() == np.arange(n)).all(), "idx does not follow the array order"
    assert np.isfinite(logmel).all() and np.isfinite(mfcc).all(), "NaN or inf in the features"
    assert set(table["split"]) <= {"train", "val", "test", "excluded"}, "unknown split label"
    # Trimmed clips must not keep digital-silence padding: the noise bed replaces it.
    # (Untrimmed clips keep their own content, which may contain very quiet passages.)
    trimmed = table["event_s"] < cfg.clip_seconds - 1.0 / cfg.sr
    pad = table["lead_zero_s"] + table["tail_zero_s"]
    assert (pad[trimmed] < 0.01).all(), "trimmed clips still start or end with digital silence"
    src = {s: set(table.loc[table["split"] == s, "src_file"]) for s in ("train", "val", "test")}
    assert not (src["train"] & src["val"] or src["train"] & src["test"] or src["val"] & src["test"]), \
        "a source recording is shared between splits"
    return {k: int(v) for k, v in table["split"].value_counts().items()}
