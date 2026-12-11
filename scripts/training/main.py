"""Train the models, choose the winner on fold 4 and lock the choice. It never reads fold 5.

Usage (from the repository root, inside the project environment; about 30-60 min):

    python scripts/training/main.py

Inputs:
    data/processed/, data/features/            features F1 to F4
    params.yaml                                all the parameters

Outputs:
    models/selection.json                      winner, best parameters of all the models, scores
    reports/modeling/validation_results.json   fold 4 metrics of all the models
    reports/modeling/training_history.csv      loss and accuracy of each epoch of M1 and M2
    mlruns.db                                  one MLflow run for each training

Exit code is 1 if an input is missing, a search trial fails, or the fold 5 test was already done
for another winner (``--force`` overrides this).
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

from care_sound_monitor import config
from care_sound_monitor.models import MODEL_NAMES, build_model
from care_sound_monitor.params import PARAMS_FILE, load_params
from care_sound_monitor.training.data import load_folds
from care_sound_monitor.training.selection import choose_winner
from care_sound_monitor.training.tracking import tracked_run
from care_sound_monitor.training.tuner import TUNER_DIR, fit_and_score, search_grid, search_head

log = logging.getLogger("training")

CANDIDATES = ("M1", "M2", "M3")
REPEATED = ("M1", "M2")  # their result changes with the seed


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--params", type=Path, default=PARAMS_FILE, help="Parameter file (default: %(default)s)")
    p.add_argument("--models-dir", type=Path, default=config.PROJECT_ROOT / "models",
                   help="Where to write selection.json (default: %(default)s)")
    p.add_argument("--reports-dir", type=Path, default=config.PROJECT_ROOT / "reports" / "modeling",
                   help="Where to write the results (default: %(default)s)")
    p.add_argument("--tuner-dir", type=Path, default=TUNER_DIR,
                   help="Saved KerasTuner trials (default: %(default)s)")
    p.add_argument("--force", action="store_true", help="Change the winner after the fold 5 test")
    return p.parse_args(argv)


def search_all(params: dict, data: dict, tuner_dir: Path) -> dict[str, dict]:
    """Best parameters of all the models, from the searches of M1, M2 and M3."""
    seed, space, best = params["seed"], params["search"], dict(params["models"])
    for name in ("M3", "M1"):
        best[name], trials = search_grid(name, space[name], params, *data["F4" if name == "M3" else "F3"],
                                         seed=seed, track=True)
        log.info("Search of %s:\n%s", name, trials.round(4).to_string(index=False))
    best["M2"], trials = search_head(space["M2"], params, *data["F4"], seed=seed, directory=tuner_dir)
    for row in trials.to_dict("records"):  # KerasTuner does not know MLflow
        score = row.pop("val_loss")
        with tracked_run("esc50-yamnet", f"M2-search-{row.pop('trial')}", {"model": "M2", **row}):
            mlflow.log_metric("val_loss", score)
    log.info("Search of M2:\n%s", trials.round(4).to_string(index=False))
    return best


def train(args: argparse.Namespace) -> tuple[dict, dict, pd.DataFrame]:
    """Returns the selection, the fold 4 results and the training history."""
    params = load_params(args.params)
    split = params["split"]
    features = {build_model(m, params).feature for m in MODEL_NAMES}
    data = {f: (load_folds(f, split["train_folds"]), load_folds(f, [split["val_fold"]])) for f in features}
    best = search_all(params, data, args.tuner_dir)

    results, history = {}, []
    for name in MODEL_NAMES:
        runs = []
        for seed in params["repeat_seeds"] if name in REPEATED else [params["seed"]]:
            feature = build_model(name, params).feature
            fit = fit_and_score(name, best[name], params, *data[feature], seed=seed, run_name=f"{name}-seed{seed}")
            runs.append({"seed": seed, **fit.metrics, "seconds": round(fit.seconds, 1)})
            if fit.history:
                epochs = pd.DataFrame(fit.history)
                epochs.insert(0, "epoch", np.arange(1, len(epochs) + 1))
                epochs.insert(0, "seed", seed)
                epochs.insert(0, "model", name)
                history.append(epochs)
        scores = [r["macro_f1"] for r in runs]
        results[name] = {k: float(np.mean([r[k] for r in runs])) for k in ("accuracy", "top5", "macro_f1")}
        results[name] |= {"macro_f1_std": float(np.std(scores, ddof=1)) if len(runs) > 1 else None,
                          "trained_params": fit.trained_params, "params": best[name], "runs": runs}
        log.info("%-8s fold 4 macro-F1 %.4f (%d run(s))", name, results[name]["macro_f1"], len(runs))

    choice = choose_winner({m: results[m] for m in CANDIDATES}, params["selection"]["tie_margin"])
    selection = {**choice, "scores": {m: results[m]["macro_f1"] for m in CANDIDATES}, "params": best,
                 "keras": params["keras"], "seed": params["seed"],
                 "date": datetime.now(UTC).isoformat(timespec="seconds")}
    return selection, results, pd.concat(history, ignore_index=True)


def check_lock(args: argparse.Namespace, winner: str) -> None:
    """Stop if the fold 5 test already used another winner."""
    metrics = args.reports_dir / "metrics.json"
    if metrics.exists() and not args.force:
        tested = json.loads(metrics.read_text(encoding="utf-8"))["winner"]
        if tested != winner:
            raise ValueError(f"The fold 5 test is done, and its winner is {tested}. The new winner is {winner}. "
                             "A second choice is not honest. Use --force to do it anyway.")


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args(argv)
    start = time.perf_counter()
    try:
        selection, results, history = train(args)
        check_lock(args, selection["winner"])
    except (OSError, ValueError, KeyError, RuntimeError) as e:
        log.error("Training failed: %s", e)
        return 1

    for folder in (args.models_dir, args.reports_dir):
        folder.mkdir(parents=True, exist_ok=True)
    (args.reports_dir / "validation_results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    history.to_csv(args.reports_dir / "training_history.csv", index=False, float_format="%.6g")
    (args.models_dir / "selection.json").write_text(json.dumps(selection, indent=2) + "\n", encoding="utf-8")
    log.info("Winner: %s (tied: %s). The choice is locked in %s. Time: %.0f min", selection["winner"],
             ", ".join(selection["tied"]), args.models_dir / "selection.json", (time.perf_counter() - start) / 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
