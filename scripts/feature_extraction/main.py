"""Extract the model features: processed data v2 -> features F2 and F4.

Usage (from the repository root, inside the project environment):

    python scripts/feature_extraction/main.py

Inputs:
    data/processed/                      processed data (run scripts/preprocessing/main.py first)
    data/raw/ESC-50-master/audio/        original clips, cleaned again in memory for YAMNet
    params.yaml                          section "features"

Outputs:
    data/external/yamnet/                YAMNet model (downloaded once, checksum verified)
    data/features/logmel_stats.npy       F2: (2000, 360) float32 log-mel statistics
    data/features/yamnet_meanmax.npy     F4: (2000, 2048) float32 YAMNet embeddings
    reports/feature_report.json          shapes, checksums, time and library versions

Exit code is 1 if an input is missing, a checksum is wrong or a check fails.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from care_sound_monitor import config
from care_sound_monitor.database import load_metadata, sha256sum
from care_sound_monitor.features import (
    FEATURES_DIR,
    embed_files,
    fetch_yamnet,
    load_yamnet,
    logmel_statistics,
    loud_frames,
    pool_frames,
    save_features,
    verify_features,
)
from care_sound_monitor.params import PARAMS_FILE, load_params
from care_sound_monitor.preprocessing import AudioConfig, load_processed, verify_processed

log = logging.getLogger("feature_extraction")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--params", type=Path, default=PARAMS_FILE, help="Parameter file (default: %(default)s)")
    p.add_argument("--dataset-dir", type=Path, default=config.DATASET_DIR,
                   help="Extracted ESC-50 folder (default: %(default)s)")
    p.add_argument("--processed-dir", type=Path, default=config.PROJECT_ROOT / "data" / "processed",
                   help="Processed data v2 (default: %(default)s)")
    p.add_argument("--yamnet-dir", type=Path, default=config.DOWNLOAD_DIR / "yamnet",
                   help="Cache folder of the YAMNet model (default: %(default)s)")
    p.add_argument("--out-dir", type=Path, default=FEATURES_DIR,
                   help="Destination of the features (default: %(default)s)")
    p.add_argument("--report", type=Path, default=config.PROJECT_ROOT / "reports" / "feature_report.json",
                   help="Where to write the JSON report (default: %(default)s)")
    return p.parse_args(argv)


def extract(args: argparse.Namespace) -> dict:
    """Run the extraction and return the report."""
    start = time.perf_counter()
    params, cfg = load_params(args.params)["features"], AudioConfig()

    log.info("Processed data verified: %s", verify_processed(args.processed_dir, cfg))
    logmel, mfcc, table = load_processed(args.processed_dir)
    meta = load_metadata(args.dataset_dir)
    if meta["filename"].tolist() != table["filename"].tolist():
        raise ValueError("The raw metadata and the processed metadata have a different clip order")

    stats = logmel_statistics(logmel, mfcc)
    log.info("F2 ready: %s", stats.shape)

    model = load_yamnet(fetch_yamnet(params["yamnet_url"], params["yamnet_sha256"], args.yamnet_dir))
    log.info("YAMNet loaded; computing the embeddings of %d clips", len(meta))
    frames, levels = embed_files(model, meta["path"], meta["filename"], cfg)
    keep = loud_frames(levels, params["yamnet_min_level_dbfs"])
    yamnet = pool_frames(frames, params["yamnet_pooling"], keep)
    silent = {"frames": int((~keep).sum()), "clips": int((~keep).any(axis=1).sum())}
    log.info("F4 ready: %s; %d silent frames ignored in %d clips", yamnet.shape, *silent.values())

    paths = save_features(stats, yamnet, args.out_dir)
    shapes = verify_features(args.out_dir, args.processed_dir)
    return {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "features": {name: {"file": path.name, "shape": shapes[name], "sha256": sha256sum(path)}
                     for name, path in paths.items()},
        "silent_ignored": silent,
        "parameters": params,
        "seconds": round(time.perf_counter() - start, 1),
        "versions": {p: version(p) for p in ("numpy", "librosa", "tensorflow")},
    }


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args(argv)
    try:
        report = extract(args)
    # Missing files, failed downloads, wrong checksums and failed checks.
    except (OSError, ValueError, AssertionError, RuntimeError) as e:
        log.error("Feature extraction failed: %s", e)
        return 1

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log.info("Features verified in %.0f s; report written to %s", report["seconds"], args.report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
