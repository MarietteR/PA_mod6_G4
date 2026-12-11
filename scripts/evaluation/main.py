"""Evaluate all the models on the five folds and register the winner. This is the only use of fold 5.

Usage (from the repository root, inside the project environment; about 30 min):

    python scripts/evaluation/main.py
    python scripts/evaluation/main.py --reuse-predictions   # only metrics and figures, without training

Inputs:
    models/selection.json                 locked winner and parameters (run scripts/training/main.py first)
    data/processed/, data/features/       features F1 to F4

Outputs:
    reports/modeling/cv_predictions.csv   one prediction for each clip and model
    reports/modeling/metrics.json         all the metrics of the reports
    reports/figures/modeling/             five figures
    mlruns.db                             model esc50-classifier@champion

Exit code is 1 if an input is missing.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mlflow
import numpy as np
import pandas as pd

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

from care_sound_monitor import config
from care_sound_monitor.evaluation import metrics as m
from care_sound_monitor.evaluation.cross_validation import run_cv
from care_sound_monitor.models import MODEL_NAMES
from care_sound_monitor.params import PARAMS_FILE, load_params
from care_sound_monitor.training.data import TEST_FOLD, load_folds
from care_sound_monitor.training.tracking import experiment_of, register_champion, tracked_run
from care_sound_monitor.visualization import modeling as figures

log = logging.getLogger("evaluation")

BASELINE = "B1"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--params", type=Path, default=PARAMS_FILE, help="Parameter file (default: %(default)s)")
    p.add_argument("--selection", type=Path, default=config.PROJECT_ROOT / "models" / "selection.json",
                   help="Locked choice (default: %(default)s)")
    p.add_argument("--reports-dir", type=Path, default=config.PROJECT_ROOT / "reports" / "modeling",
                   help="Where to write the results (default: %(default)s)")
    p.add_argument("--figures-dir", type=Path, default=config.PROJECT_ROOT / "reports" / "figures" / "modeling",
                   help="Where to write the figures (default: %(default)s)")
    p.add_argument("--reuse-predictions", action="store_true",
                   help="Read the saved predictions: calculate the metrics and figures again, without training")
    return p.parse_args(argv)


def evaluate(selection: dict, params: dict) -> tuple[pd.DataFrame, dict[str, dict]]:
    """Run the five folds of each model, with the locked parameters; registers the winner."""
    locked = params | {"models": selection["params"], "keras": selection["keras"]}
    predictions, cost = [], {}
    for name in MODEL_NAMES:
        seconds, kept = [], {}

        def on_fold(k, model, s, seconds=seconds, kept=kept):
            seconds.append(s)
            if k == TEST_FOLD:
                kept["model"] = model

        run_params = {"model": name, "seed": params["seed"], **locked["models"][name]}
        with tracked_run(experiment_of(name), f"{name}-cv", run_params) as run:
            part = run_cv(name, locked, params["seed"], allow_test=True, on_fold=on_fold)
            for k, rows in part.groupby("fold"):
                fold = m.prediction_metrics(rows["target"], rows["pred"], rows["in_top5"])
                mlflow.log_metrics({f"cv_{key}": v for key, v in fold.items()}, step=int(k))
        predictions.append(part)
        cost[name] = {"trained_params": kept["model"].n_trained_params(),
                      "train_seconds": round(float(np.mean(seconds)), 2)}
        if name == selection["winner"]:
            version = register_champion(run.info.run_id, kept["model"])
            log.info("%s registered as the champion (version %s)", name, version)
        log.info("%-8s done: %.0f s of training for each fold", name, cost[name]["train_seconds"])
    return pd.concat(predictions, ignore_index=True), cost


def calculate(predictions: pd.DataFrame, cost: dict, table: pd.DataFrame, winner: str, options: dict,
              seed: int) -> dict:
    """All the metrics, from the saved predictions."""
    classes = table.drop_duplicates("target").sort_values("target")
    names, groups = classes["category"].tolist(), classes["use_group"].tolist()
    urgent = int(classes.loc[classes["use_group"] == "urgent", "target"].item())
    by_model = {name: rows.sort_values("idx") for name, rows in predictions.groupby("model")}

    def gain(a: str, b: str) -> dict:
        x, z = by_model[a], by_model[b]
        return m.bootstrap_gain(x["target"], x["pred"], z["pred"], x["src_file"], options["bootstrap_samples"],
                                seed, options["confidence"])

    models = {}
    for name, rows in by_model.items():
        folds = pd.DataFrame({k: m.prediction_metrics(r["target"], r["pred"], r["in_top5"])
                              for k, r in rows.groupby("fold")}).T
        y, pred = rows["target"].to_numpy(), rows["pred"].to_numpy()
        models[name] = {
            "test": folds.loc[TEST_FOLD].to_dict(), "cv_mean": folds.mean().to_dict(),
            "cv_std": folds.std(ddof=1).to_dict(), "folds": {str(k): v for k, v in folds.T.to_dict().items()},
            "pooled": m.prediction_metrics(y, pred, rows["in_top5"]),
            "per_class": m.per_class_table(y, pred, names).to_dict("index"),
            "use_groups": m.group_f1(y, pred, groups),
            "urgent": m.urgent_metrics(y, pred, urgent, options["confidence"]),
            "gain_vs_B1": gain(name, BASELINE), **cost[name],
        }
    return {"winner": winner, "clips": len(table),
            "winner_gain_over": {n: gain(winner, n) for n in models if n != winner}, "models": models}


def _rounded(value, digits: int = 6):
    """Round all the floats of a nested dictionary."""
    if isinstance(value, dict):
        return {k: _rounded(v, digits) for k, v in value.items()}
    return round(value, digits) if isinstance(value, float) else value


def make_figures(report: dict, predictions: pd.DataFrame, history: pd.DataFrame, out_dir: Path) -> None:
    models, winner = report["models"], report["winner"]
    per_class = pd.DataFrame(models[winner]["per_class"]).T
    rows = predictions[predictions["model"] == winner]
    label = f"{winner}, 5 folds"
    out_dir.mkdir(parents=True, exist_ok=True)
    for file, fig in {
        "01_model_comparison": figures.plot_model_comparison(models, winner),
        "02_learning_curves": figures.plot_learning_curves(history),
        "03_confusion_matrix": figures.plot_confusion_matrix(
            rows["target"], rows["pred"], list(per_class.index), f"Matriz de confusión ({label})"),
        "04_per_class_f1": figures.plot_per_class_f1(per_class, f"F1 por clase ({label})"),
        "05_use_group_f1": figures.plot_use_group_f1(models, winner),
    }.items():
        fig.savefig(out_dir / f"{file}.png", dpi=130)
        plt.close(fig)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args(argv)
    paths = {k: args.reports_dir / f for k, f in (("predictions", "cv_predictions.csv"), ("metrics", "metrics.json"),
                                                  ("history", "training_history.csv"))}
    try:
        if not args.selection.exists():
            raise FileNotFoundError(f"{args.selection} does not exist: run scripts/training/main.py first")
        selection = json.loads(args.selection.read_text(encoding="utf-8"))
        history = pd.read_csv(paths["history"])
        params = load_params(args.params)
        if args.reuse_predictions:
            predictions = pd.read_csv(paths["predictions"])
            saved = json.loads(paths["metrics"].read_text(encoding="utf-8"))
            if saved["winner"] != selection["winner"]:
                raise ValueError("The saved predictions are from another selection")
            cost = {n: {k: v[k] for k in ("trained_params", "train_seconds")} for n, v in saved["models"].items()}
        else:
            predictions, cost = evaluate(selection, params)
            args.reports_dir.mkdir(parents=True, exist_ok=True)
            predictions.to_csv(paths["predictions"], index=False)
        table = load_folds("F1", range(1, config.N_FOLDS + 1), allow_test=True).table
        report = _rounded(calculate(predictions, cost, table, selection["winner"], params["evaluation"],
                                    params["seed"]))
        make_figures(report, predictions, history, args.figures_dir)
    except (OSError, ValueError, KeyError, RuntimeError) as e:
        log.error("Evaluation failed: %s", e)
        return 1

    paths["metrics"].write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    best = report["models"][report["winner"]]
    log.info("%s: test macro-F1 %.3f; five folds %.3f ± %.3f", report["winner"], best["test"]["macro_f1"],
             best["cv_mean"]["macro_f1"], best["cv_std"]["macro_f1"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
