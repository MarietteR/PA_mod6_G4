"""Build every model and check that it accepts our data. It does not train the final models.

Usage (from the repository root, inside the project environment):

    python scripts/modeling/main.py

Inputs (training folds only):
    data/processed/, data/features/      features F1 to F4 (run scripts/feature_extraction/main.py first)
    params.yaml                          sections "models" and "keras"

Output:
    reports/modeling/model_specs.json    feature, input shape, layers and size of each model

Exit code is 1 if an input is missing or a model gives an incorrect output.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path

import numpy as np

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

from care_sound_monitor import config
from care_sound_monitor.features import FEATURES_DIR, load_features
from care_sound_monitor.models import MODEL_NAMES, build_model, check_proba
from care_sound_monitor.params import PARAMS_FILE, load_params

log = logging.getLogger("modeling")

CLIPS_PER_CLASS = 8   # sample for the scikit-learn models
BATCH_SIZE = 8        # sample for the Keras models


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--params", type=Path, default=PARAMS_FILE, help="Parameter file (default: %(default)s)")
    p.add_argument("--features-dir", type=Path, default=FEATURES_DIR,
                   help="Features F2 and F4 (default: %(default)s)")
    p.add_argument("--processed-dir", type=Path, default=config.PROJECT_ROOT / "data" / "processed",
                   help="Processed data v2 (default: %(default)s)")
    p.add_argument("--report", type=Path,
                   default=config.PROJECT_ROOT / "reports" / "modeling" / "model_specs.json",
                   help="Where to write the JSON report (default: %(default)s)")
    return p.parse_args(argv)


def check_classical(model, x: np.ndarray, y: np.ndarray, seed: int) -> dict:
    """Fit on a small sample, to make sure that the pipeline runs."""
    model.fit(x, y, None, None, seed=seed)
    check_proba(model.predict_proba(x), len(x))
    return {"input_shape": list(x.shape[1:]),
            "layers": [type(step).__name__ for _, step in model.pipeline.steps]}


def check_keras(model, x: np.ndarray) -> dict:
    """Send one batch through the untrained network."""
    net = model.build()
    if x.ndim == 3:  # log-mel image: standardise it and add the channel
        x = ((x - x.mean()) / x.std())[..., np.newaxis]
    check_proba(net.predict(x, verbose=0), len(x))
    return {"input_shape": list(net.input_shape[1:]),
            "layers": [type(layer).__name__ for layer in net.layers]}


def check_models(args: argparse.Namespace) -> dict:
    """Build and check all the models; returns the report."""
    params = load_params(args.params)
    missing = [m for m in MODEL_NAMES if m not in params.get("models", {})]
    if missing or "keras" not in params:
        raise ValueError(f"Incomplete parameter file. Missing models: {missing}; "
                         f"section 'keras' present: {'keras' in params}")
    seed, data, specs = params["seed"], {}, {}
    for name in MODEL_NAMES:
        model = build_model(name, params)
        if model.feature not in data:
            data[model.feature] = load_features(model.feature, args.features_dir, args.processed_dir)
        x, table = data[model.feature]
        train = table[table["split"] == "train"]

        if hasattr(model, "build"):
            rows = train.index[:BATCH_SIZE].to_numpy()
            spec = check_keras(model, np.asarray(x[rows], dtype=np.float32))
        else:
            rows = train.groupby("target").head(CLIPS_PER_CLASS).index.to_numpy()
            spec = check_classical(model, x[rows], train.loc[rows, "target"].to_numpy(), seed)
        specs[name] = {"feature": model.feature, **spec, "trained_params": model.n_trained_params(),
                       "output_check": "passed"}
        log.info("%-8s passed: input %s, %d trained parameters", name, spec["input_shape"],
                 specs[name]["trained_params"])
    return specs


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args(argv)
    start = time.perf_counter()
    try:
        specs = check_models(args)
    except (OSError, ValueError) as e:  # missing files, incorrect parameters and failed checks
        log.error("Model check failed: %s", e)
        return 1

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(specs, indent=2) + "\n", encoding="utf-8")
    log.info("%d models checked in %.0f s; report written to %s", len(specs), time.perf_counter() - start,
             args.report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
