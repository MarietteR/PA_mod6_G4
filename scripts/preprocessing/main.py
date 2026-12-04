"""Preprocess ESC-50: raw data v1 -> processed data v2 (cleaned audio features and splits).

Usage (from the repository root, inside the project environment):

    python scripts/preprocessing/main.py              # all 2,000 clips, all CPU cores
    python scripts/preprocessing/main.py --n-jobs 1   # sequential

Inputs:
    data/raw/ESC-50-master/                 raw dataset (run scripts/data_acquisition/main.py first)

Outputs:
    data/processed/logmel_features.npy      (2000, 64, 251) float32 log-mel spectrograms in dB
    data/processed/mfcc_stats.npy           (2000, 40) float32 MFCC mean and std
    data/processed/metadata_processed.csv   one row per clip: ids, split, cleaning info, descriptors
    data/processed/preprocessing_config.json parameters used
    reports/audio_audit.csv                 descriptors and quality flags of the raw clips
    reports/preprocessing_report.json       summary, leakage probe before/after, verification

Exit code is 1 if the dataset validation or the artefact verification fails.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from care_sound_monitor import config
from care_sound_monitor.database import load_metadata, validate_dataset
from care_sound_monitor.preprocessing import (
    ARTIFACT_FEATURES,
    PADDING_FEATURES,
    AudioConfig,
    leakage_probe,
    process_dataset,
    save_processed,
    verify_processed,
)

log = logging.getLogger("preprocessing")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--dataset-dir", type=Path, default=config.DATASET_DIR,
                   help="Extracted ESC-50 folder (default: %(default)s)")
    p.add_argument("--out-dir", type=Path, default=config.PROJECT_ROOT / "data" / "processed",
                   help="Destination of the processed artefacts (default: %(default)s)")
    p.add_argument("--reports-dir", type=Path, default=config.PROJECT_ROOT / "reports",
                   help="Destination of the audit and report (default: %(default)s)")
    p.add_argument("--n-jobs", type=int, default=-1, help="Parallel workers; -1 uses all cores")
    p.add_argument("--skip-probe", action="store_true", help="Skip the random-forest leakage probe")
    return p.parse_args(argv)


def _rel(path: Path) -> str:
    path = Path(path).resolve()
    return str(path.relative_to(config.PROJECT_ROOT)) if path.is_relative_to(config.PROJECT_ROOT) else str(path)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args(argv)
    cfg = AudioConfig()

    meta = load_metadata(args.dataset_dir)
    validation = validate_dataset(meta, args.dataset_dir, check_audio=False)
    if not validation.passed:
        print(validation)
        log.error("Raw dataset validation failed; not preprocessing")
        return 1
    log.info("Raw metadata valid: %d clips, %d classes", len(meta), meta["target"].nunique())

    start = time.perf_counter()
    data = process_dataset(meta, cfg, n_jobs=args.n_jobs)
    log.info("Processed %d clips in %.0f s", len(data.table), time.perf_counter() - start)

    paths = save_processed(data, args.out_dir, cfg)
    args.reports_dir.mkdir(parents=True, exist_ok=True)
    audit_path = args.reports_dir / "audio_audit.csv"
    data.raw_audit.to_csv(audit_path, index=False)

    probe = {}
    if not args.skip_probe:
        for name, cols in {"artifacts": ARTIFACT_FEATURES, "padding": PADDING_FEATURES}.items():
            probe[name] = {"before": leakage_probe(data.raw_audit, cols, cfg.seed),
                           "after": leakage_probe(data.table, cols, cfg.seed)}
            log.info("Leakage probe (%s): %.3f before -> %.3f after (chance %.3f)", name,
                     probe[name]["before"]["mean_acc"], probe[name]["after"]["mean_acc"],
                     probe[name]["before"]["chance"])

    try:
        splits = verify_processed(args.out_dir, cfg)
    except AssertionError as e:
        log.error("Artefact verification failed: %s", e)
        return 1
    log.info("Artefacts verified; split sizes %s", splits)

    flags = [c for c in data.raw_audit.columns if c.startswith("is_")]
    report = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "data_version": "v2",
        "input": _rel(args.dataset_dir),
        "config": asdict(cfg) | {"n_samples": cfg.n_samples, "n_frames": cfg.n_frames},
        "outputs": {k: _rel(v) for k, v in paths.items()} | {"audio_audit": _rel(audit_path)},
        "shapes": {"logmel_features": list(data.logmel.shape), "mfcc_stats": list(data.mfcc.shape)},
        "raw_quality_flags": {c: int(data.raw_audit[c].sum()) for c in flags},
        "cleaning": {
            "trimmed_clips": int((data.table["event_s"] < cfg.clip_seconds - 0.05).sum()),
            "gain_db_median": float(data.table["gain_db"].median()),
            "noise_floor_dbfs_median": float(data.table["noise_floor_dbfs"].median()),
        },
        "splits": splits,
        "excluded_clips": data.table.loc[data.table["split"] == "excluded", "filename"].tolist(),
        "leakage_probe": probe,
    }
    report_path = args.reports_dir / "preprocessing_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log.info("Report written to %s", report_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
