"""Serve the Phase 3 champion without MLflow: export the serving bundle, predict files, check parity.

Usage (from the repository root, inside the project environment):

    python scripts/inference/main.py export                 # write models/serving/
    python scripts/inference/main.py predict a.wav b.wav    # top classes of each file
    python scripts/inference/main.py check                  # parity with the Phase 3 fold 5 predictions

Inputs:
    mlruns.db, mlartifacts/                 export: model esc50-classifier@champion (scripts/evaluation/main.py)
    data/external/yamnet/model/             export: YAMNet SavedModel (scripts/feature_extraction/main.py)
    data/raw/ESC-50-master/                 export: class names; check: the fold 5 WAV files
    params.yaml                             export: sections "features" and "serving"
    reports/modeling/cv_predictions.csv     check: the Phase 3 predictions
    models/serving/                         predict and check: the serving bundle

Outputs:
    models/serving/                         export: model, YAMNet, labels.json, serving_config.json
    reports/deployment/parity.json          check: agreement with the Phase 3 predictions

Exit code is 1 if an input is missing, a file is not usable, or the parity check fails.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from care_sound_monitor import config
from care_sound_monitor.database import class_names, load_metadata
from care_sound_monitor.inference import SERVING_DIR, AudioError, BundleError, Predictor, export_bundle
from care_sound_monitor.inference.bundle import YAMNET_SOURCE
from care_sound_monitor.params import PARAMS_FILE, load_params

log = logging.getLogger("inference")

#: A4.2: minimum agreement with the Phase 3 fold 5 predictions.
MIN_AGREEMENT: float = 0.995
TEST_FOLD: int = 5


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="command", required=True)

    e = sub.add_parser("export", help="Write the serving bundle from the MLflow champion")
    e.add_argument("--out", type=Path, default=SERVING_DIR, help="Bundle folder (default: %(default)s)")
    e.add_argument("--params", type=Path, default=PARAMS_FILE, help="Parameter file (default: %(default)s)")
    e.add_argument("--dataset-dir", type=Path, default=config.DATASET_DIR,
                   help="Extracted ESC-50 folder, for the class names (default: %(default)s)")
    e.add_argument("--yamnet-dir", type=Path, default=YAMNET_SOURCE,
                   help="YAMNet SavedModel folder (default: %(default)s)")

    pr = sub.add_parser("predict", help="Print the top classes of audio files")
    pr.add_argument("files", nargs="+", type=Path, help="Audio files (WAV, FLAC or OGG)")
    pr.add_argument("--top-k", type=int, default=None, help="Number of classes (default: bundle value)")
    pr.add_argument("--bundle", type=Path, default=SERVING_DIR, help="Bundle folder (default: %(default)s)")

    c = sub.add_parser("check", help="Compare the bundle with the Phase 3 fold 5 predictions (A4.2)")
    c.add_argument("--bundle", type=Path, default=SERVING_DIR, help="Bundle folder (default: %(default)s)")
    c.add_argument("--dataset-dir", type=Path, default=config.DATASET_DIR,
                   help="Extracted ESC-50 folder (default: %(default)s)")
    c.add_argument("--predictions", type=Path,
                   default=config.PROJECT_ROOT / "reports" / "modeling" / "cv_predictions.csv",
                   help="Phase 3 predictions (default: %(default)s)")
    c.add_argument("--report", type=Path,
                   default=config.PROJECT_ROOT / "reports" / "deployment" / "parity.json",
                   help="Where to write the result (default: %(default)s)")
    c.add_argument("--limit", type=int, default=None, help="Check only the first N clips (for a quick test)")
    return p.parse_args(argv)


def run_export(args: argparse.Namespace) -> int:
    params = load_params(args.params)
    names = class_names(load_metadata(args.dataset_dir))
    out = export_bundle(args.out, params, names, args.yamnet_dir)
    settings = json.loads((out / "serving_config.json").read_text(encoding="utf-8"))
    log.info("Bundle written to %s: %s, registry version %s, run %s", out, settings["model_name"],
             settings["registry_version"], settings["run_id"])
    return 0


def run_predict(args: argparse.Namespace) -> int:
    predictor = Predictor.from_bundle(args.bundle)
    failed = 0
    for path in args.files:
        try:
            p = predictor.predict(path, top_k=args.top_k)
        except AudioError as e:
            log.error("%s: %s", path, e)
            failed += 1
            continue
        print(f"{path.name}: {p.label} ({p.probability:.3f}), group {p.use_group}, "
              f"alert {'YES' if p.alert else 'no'}, {p.audio_seconds:.2f} s")
        for s in p.top[1:]:
            print(f"    {s.label:<20} {s.probability:.3f}")
    return 1 if failed else 0


def parity(predictor: Predictor, rows: pd.DataFrame, audio_dir: Path) -> dict:
    """Predict each clip of ``rows`` from its WAV file and compare with the column ``pred``."""
    start, mismatches = time.perf_counter(), []
    for row in rows.itertuples(index=False):
        # The file name is the noise seed of preprocess_clip, as in the feature extraction (plan P7).
        p = predictor.predict(audio_dir / row.filename, name=row.filename, top_k=1)
        if p.class_id != int(row.pred):
            mismatches.append({"filename": row.filename, "phase3": int(row.pred), "bundle": p.class_id,
                               "bundle_probability": round(p.probability, 4)})
    n = len(rows)
    agreement = (n - len(mismatches)) / n if n else 0.0
    return {
        "checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "model": predictor.info["model_name"], "registry_version": predictor.info["registry_version"],
        "clips": n, "agree": n - len(mismatches), "agreement": round(agreement, 4),
        "min_agreement": MIN_AGREEMENT, "passed": bool(n) and agreement >= MIN_AGREEMENT,
        # cv_predictions.csv keeps the predicted class only, so the probabilities are not compared.
        "probabilities_compared": False,
        "seconds_per_clip": round((time.perf_counter() - start) / max(n, 1), 4),
        "mismatches": mismatches,
    }


def run_check(args: argparse.Namespace) -> int:
    if not args.predictions.exists():
        raise FileNotFoundError(f"{args.predictions} not found. Run scripts/evaluation/main.py first.")
    predictor = Predictor.from_bundle(args.bundle)
    table = pd.read_csv(args.predictions)
    rows = table[(table["model"] == predictor.info["model_name"]) & (table["fold"] == TEST_FOLD)]
    if rows.empty:
        raise ValueError(f"No fold {TEST_FOLD} rows of {predictor.info['model_name']} in {args.predictions}")
    if args.limit:
        rows = rows.head(args.limit)
    log.info("Checking %d fold %d clips of %s", len(rows), TEST_FOLD, predictor.info["model_name"])

    result = parity(predictor, rows, args.dataset_dir / config.AUDIO_RELDIR)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    log.info("Agreement %.2f%% (%d of %d clips; minimum %.1f%%), %.3f s per clip; written to %s",
             100 * result["agreement"], result["agree"], result["clips"], 100 * MIN_AGREEMENT,
             result["seconds_per_clip"], args.report)
    return 0 if result["passed"] else 1


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args(argv)
    commands = {"export": run_export, "predict": run_predict, "check": run_check}
    try:
        return commands[args.command](args)
    # Missing files, no champion, a model that the export does not accept, an incorrect bundle.
    except (OSError, ValueError, RuntimeError, BundleError) as e:
        log.error("%s failed: %s", args.command, e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
