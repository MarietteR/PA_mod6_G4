"""Exploratory data analysis of ESC-50: figures and statistics for docs/data/data_summary.md.

Usage (from the repository root, inside the project environment):

    python scripts/data_acquisition/main.py   # raw data v1
    python scripts/preprocessing/main.py      # processed data v2 (needed for the before/after section)
    python scripts/eda/main.py

Outputs:
    reports/figures/eda/*.png    figures referenced by docs/data/data_summary.md
    reports/eda_summary.json     every number quoted in the summary report

The interactive version of this analysis, with commentary, is
scripts/eda/exploratory_data_analysis.ipynb; both use the same package functions.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from care_sound_monitor import config
from care_sound_monitor.database import load_metadata
from care_sound_monitor.eda import (
    DESCRIPTORS,
    association_with_target,
    dataset_overview,
    describe_descriptors,
    mutual_information_ranking,
    redundant_pairs,
    source_recording_summary,
)
from care_sound_monitor.eda.statistics import with_padding
from care_sound_monitor.preprocessing import (
    ARTIFACT_FEATURES,
    AudioConfig,
    audit_dataset,
    load_processed,
    mfcc_feature_names,
    preprocess_clip,
    read_mono,
)
from care_sound_monitor.visualization import eda as viz

log = logging.getLogger("eda")

#: One class per use group for the example figure.
EXAMPLE_CLASSES = {"urgent": "glass_breaking", "health": "coughing", "activity": "door_wood_knock",
                   "ambient": "rain"}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--dataset-dir", type=Path, default=config.DATASET_DIR)
    p.add_argument("--processed-dir", type=Path, default=config.PROJECT_ROOT / "data" / "processed")
    p.add_argument("--reports-dir", type=Path, default=config.PROJECT_ROOT / "reports")
    p.add_argument("--n-jobs", type=int, default=-1)
    return p.parse_args(argv)


def _save(fig: plt.Figure, path: Path) -> str:
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)
    log.info("Figure %s", path.name)
    return path.name


def _frame(df: pd.DataFrame, digits: int = 4) -> dict:
    return json.loads(df.round(digits).to_json(orient="index"))


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args(argv)
    cfg = AudioConfig()
    fig_dir = args.reports_dir / "figures" / "eda"
    fig_dir.mkdir(parents=True, exist_ok=True)
    summary: dict = {"generated_at": datetime.now(UTC).isoformat(timespec="seconds")}

    # 1. Metadata: structure, target, source recordings ---------------------------------
    meta = load_metadata(args.dataset_dir)
    summary["overview"] = dataset_overview(meta)
    summary["source_recordings"] = source_recording_summary(meta)
    summary["fold_by_use_group"] = {str(k): {str(f): int(n) for f, n in row.items()} for k, row in
                                    pd.crosstab(meta["use_group"], meta["fold"]).iterrows()}
    _save(viz.plot_class_balance(meta), fig_dir / "01_class_balance.png")
    _save(viz.plot_source_recordings(meta), fig_dir / "02_source_recordings.png")

    # 2. Acoustic descriptors of the raw clips --------------------------------------------
    audit = with_padding(audit_dataset(meta, cfg, n_jobs=args.n_jobs))
    flags = [c for c in audit.columns if c.startswith("is_")]
    summary["quality_flags"] = {c: int(audit[c].sum()) for c in flags}
    summary["format"] = {"sample_rates": sorted(audit["sr"].unique().tolist()),
                         "channels": sorted(audit["channels"].unique().tolist()),
                         "durations_s": sorted(audit["duration_s"].round(4).unique().tolist())}
    summary["descriptors"] = _frame(describe_descriptors(audit))
    by_group = audit.groupby("use_group", observed=True)[list(DESCRIPTORS)].median()
    summary["descriptor_medians_by_use_group"] = _frame(by_group)
    summary["padded_share_by_use_group_pct"] = {
        str(k): round(float(v) * 100, 1) for k, v in audit.groupby("use_group", observed=True)["is_padded"].mean().items()}
    summary["padding_fraction_median_by_use_group_pct"] = {
        str(k): round(float(v) / cfg.clip_seconds * 100, 1) for k, v in by_group["padding_s"].items()}
    per_class = audit.groupby("category", observed=True)
    summary["classes_most_padded"] = {str(k): round(float(v), 2) for k, v in
                                      per_class["padding_s"].median().sort_values(ascending=False).head(8).items()}
    summary["classes_lowest_bandwidth"] = {str(k): round(float(v)) for k, v in
                                           per_class["bw_99"].median().sort_values().head(8).items()}
    summary["classes_most_clipped"] = {str(k): int(v) for k, v in
                                       per_class["is_clipped"].sum().sort_values(ascending=False).head(6).items()}
    summary["silent_clips"] = audit.loc[audit["is_silent"], ["filename", "category", "rms_dbfs"]].to_dict("records")

    hist_cols = ["rms_dbfs", "peak", "crest_db", "padding_s", "active_s", "bw_99", "centroid_hz", "zcr"]
    _save(viz.plot_descriptor_histograms(audit, hist_cols, {"rms_dbfs": cfg.silence_dbfs, "active_s": 1.0,
                                                            "bw_99": cfg.sr / 2}),
          fig_dir / "03_descriptor_histograms.png")
    _save(viz.plot_descriptors_by_group(audit, ["padding_s", "active_s", "rms_dbfs", "bw_99"]),
          fig_dir / "04_descriptors_by_use_group.png")
    _save(viz.plot_descriptor_by_class(audit, "padding_s", "Relleno con cero digital por clase (s)"),
          fig_dir / "05_padding_by_class.png")
    _save(viz.plot_descriptor_by_class(audit, "bw_99", "Ancho de banda que contiene el 99 % de la energía, "
                                       "por clase (línea: Nyquist a 16 kHz)", reference=cfg.sr / 2),
          fig_dir / "06_bandwidth_by_class.png")

    # 3. Relationships: between descriptors, and with the class ---------------------------
    corr_cols = [c for c in DESCRIPTORS if c not in ("dc_offset",)]
    corr = audit[corr_cols].corr(method="spearman")
    summary["redundant_pairs_spearman_gt_0.7"] = {f"{a} ~ {b}": round(float(v), 3)
                                                  for (a, b), v in redundant_pairs(corr).items()}
    _save(viz.plot_correlation(corr, "Correlación entre descriptores acústicos (clips originales)"),
          fig_dir / "07_descriptor_correlation.png")
    assoc = association_with_target(audit)
    summary["kruskal_wallis_by_class"] = _frame(assoc[["H", "epsilon_sq", "p_value"]], 6)
    _save(viz.plot_ranking(assoc["epsilon_sq"], "Asociación de cada descriptor con la clase "
                           "(Kruskal-Wallis, épsilon²)", "épsilon² (0 = ninguna, 1 = total)"),
          fig_dir / "08_descriptor_association.png")

    # 4. Processed data v2: features, cleaning effect, examples ---------------------------
    if not (args.processed_dir / "metadata_processed.csv").exists():
        log.warning("No processed data in %s; run scripts/preprocessing/main.py for sections 4-5",
                    args.processed_dir)
    else:
        logmel, mfcc, table = load_processed(args.processed_dir)
        table = with_padding(table)
        table["use_group"] = table["category"].map(config.use_group)
        train = (table["split"] == "train").to_numpy()

        features = pd.concat([audit.loc[:, list(DESCRIPTORS)].reset_index(drop=True),
                              pd.DataFrame(mfcc, columns=mfcc_feature_names(cfg))], axis=1)
        mi = mutual_information_ranking(features[train], table.loc[train, "target"], seed=cfg.seed)
        summary["mutual_information_top20_train"] = {k: round(float(v), 4) for k, v in mi.head(20).items()}
        summary["mutual_information_rank_of_artifacts"] = {c: int(mi.index.get_loc(c)) + 1
                                                           for c in ARTIFACT_FEATURES if c in mi.index}
        _save(viz.plot_ranking(mi, "Ranking de variables: información mutua con la clase (folds 1-3)",
                               "Información mutua (nats)", top=20,
                               highlight=set(ARTIFACT_FEATURES) | {"padding_s"}),
              fig_dir / "09_feature_ranking_mutual_information.png")
        _save(viz.plot_pca(mfcc, table, train, "PCA de las estadísticas MFCC (ajustado en folds 1-3)"),
              fig_dir / "10_mfcc_pca.png")

        report_path = args.reports_dir / "preprocessing_report.json"
        probe = json.loads(report_path.read_text())["leakage_probe"] if report_path.exists() else {}
        summary["leakage_probe"] = {k: {s: round(v[s]["mean_acc"], 4) for s in ("before", "after")}
                                    for k, v in probe.items()}
        if probe:
            _save(viz.plot_before_after(audit, table, probe), fig_dir / "11_cleaning_before_after.png")
        summary["cleaning"] = {
            "trimmed_clips": int((table["event_s"] < cfg.clip_seconds - 0.05).sum()),
            "rms_dbfs_after": _frame(table["rms_dbfs"].describe().to_frame().T)["rms_dbfs"],
            "padding_s_after_max": float(table["padding_s"].max()),
            "splits": {str(k): int(v) for k, v in table["split"].value_counts().items()},
            "split_by_use_group": {str(k): {str(s): int(n) for s, n in row.items()} for k, row in
                                   pd.crosstab(table["use_group"], table["split"]).iterrows()},
        }

        examples = []
        for group, cls in EXAMPLE_CLASSES.items():
            rows = audit[audit["category"] == cls]
            r = rows.loc[rows["padding_s"].idxmax()] if group != "ambient" else rows.iloc[0]
            raw, sr_raw, _ = read_mono(meta.loc[r.name, "path"])
            clean, _ = preprocess_clip(raw, sr_raw, r["filename"], cfg)
            examples.append({"title": f"{viz.GROUP_LABELS[group]} - {cls} ({r['filename']})", "raw": raw,
                             "sr_raw": sr_raw, "clean": clean, "sr": cfg.sr, "logmel": logmel[r.name],
                             "color": viz.GROUP_COLORS[group]})
        _save(viz.plot_clip_examples(examples, cfg.sr, cfg.hop), fig_dir / "12_clip_examples.png")
        _save(viz.plot_mean_logmel(logmel, table, "use_group", list(config.USE_GROUP_ORDER), viz.GROUP_LABELS),
              fig_dir / "13_mean_logmel_by_use_group.png")

    out = args.reports_dir / "eda_summary.json"
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    log.info("Summary written to %s", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
