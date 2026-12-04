"""Figures of the exploratory data analysis. Each function returns a ``matplotlib`` Figure.

Labels are in Spanish because the reports in ``docs/`` are. Colours follow the
use groups of the project charter, so every figure reads the same way:
urgent (red), health (orange), activity (blue), ambient (grey).
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.patches import Patch

from care_sound_monitor import config

GROUP_COLORS: dict[str, str] = {
    "urgent": "#C0392B", "health": "#E69F00", "activity": "#0072B2", "ambient": "#A0A0A0",
}
GROUP_LABELS: dict[str, str] = {
    "urgent": "Urgente", "health": "Salud", "activity": "Actividad", "ambient": "Ambiente",
}
DESCRIPTOR_LABELS: dict[str, str] = {
    "rms_dbfs": "Nivel RMS (dBFS)", "peak": "Pico |x|", "crest_db": "Factor de cresta (dB)",
    "clip_frac": "Fracción saturada", "zero_frac": "Fracción en cero digital",
    "padding_s": "Relleno (s)", "active_s": "Audio activo (s)", "bw_99": "Ancho de banda 99 % (Hz)",
    "centroid_hz": "Centroide espectral (Hz)", "zcr": "Tasa de cruces por cero", "dc_offset": "Offset DC",
}

plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})


def _legend_groups(ax, loc: str = "best") -> None:
    ax.legend(handles=[Patch(color=GROUP_COLORS[g], label=GROUP_LABELS[g]) for g in config.USE_GROUP_ORDER],
              loc=loc, frameon=False)


def _group_of(categories: pd.Series) -> list[str]:
    return [config.use_group(str(c)) for c in categories]


def plot_class_balance(meta: pd.DataFrame) -> Figure:
    """Clips per class (coloured by use group) and clips per fold and major category."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 9), gridspec_kw={"width_ratios": [1.1, 1]})
    counts = meta.groupby("category", observed=True).size()
    order = (meta[["target", "category"]].drop_duplicates().sort_values("target")["category"].astype(str))
    counts = counts.reindex(order)
    ax1.barh(range(len(counts)), counts.to_numpy(), color=[GROUP_COLORS[g] for g in _group_of(counts.index)])
    ax1.set_yticks(range(len(counts)), counts.index, fontsize=7.5)
    ax1.invert_yaxis()
    ax1.set_xlabel("Clips")
    ax1.set_title("Clips por clase (target 0-49)")
    _legend_groups(ax1, "lower right")

    ct = pd.crosstab(meta["major_category"], meta["fold"])
    im = ax2.imshow(ct.to_numpy(), cmap="Blues", vmin=0)
    for (i, j), v in np.ndenumerate(ct.to_numpy()):
        ax2.text(j, i, int(v), ha="center", va="center", fontsize=11)
    ax2.set_xticks(range(ct.shape[1]), [f"Fold {f}" for f in ct.columns])
    ax2.set_yticks(range(ct.shape[0]), [str(c) for c in ct.index])
    ax2.grid(False)
    ax2.set_title("Clips por categoría principal y fold")
    fig.colorbar(im, ax=ax2, shrink=0.5, label="Clips")
    fig.tight_layout()
    return fig


def plot_source_recordings(meta: pd.DataFrame) -> Figure:
    """Clips per Freesound recording, take letters and recordings per class."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    per_src = meta.groupby("src_file").size().value_counts().sort_index()
    axes[0].bar(per_src.index.to_numpy(), per_src.to_numpy(), color="#0072B2")
    axes[0].set_xticks(per_src.index.to_numpy())
    axes[0].set_xlabel("Clips por grabación de origen")
    axes[0].set_ylabel("Grabaciones")
    axes[0].set_title("Fragmentos extraídos de cada grabación")
    takes = meta["take"].value_counts().sort_index()
    axes[1].bar(range(len(takes)), takes.to_numpy(), color="#0072B2")
    axes[1].set_xticks(range(len(takes)), takes.index.astype(str))
    axes[1].set_yscale("log")
    axes[1].set_xlabel("Take")
    axes[1].set_ylabel("Clips (escala log)")
    axes[1].set_title("Distribución de la letra de take")
    spc = meta.groupby("category", observed=True)["src_file"].nunique().sort_values()
    axes[2].bar(range(len(spc)), spc.to_numpy(), color=[GROUP_COLORS[g] for g in _group_of(spc.index)])
    axes[2].set_xticks([])
    axes[2].set_xlabel("Clases (ordenadas)")
    axes[2].set_ylabel("Grabaciones distintas")
    axes[2].set_title("Diversidad de grabaciones por clase")
    for i in (0, len(spc) - 1):
        axes[2].annotate(str(spc.index[i]), (i, spc.iloc[i]), textcoords="offset points",
                         xytext=(0, 4), ha="center", fontsize=8)
    _legend_groups(axes[2], "upper left")
    fig.tight_layout()
    return fig


def plot_descriptor_histograms(audit: pd.DataFrame, cols: list[str], thresholds: dict[str, float] | None = None,
                               ncols: int = 4) -> Figure:
    """One histogram per descriptor, with optional reference lines."""
    thresholds = thresholds or {}
    nrows = -(-len(cols) // ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(4 * ncols, 3.1 * nrows))
    for ax, c in zip(axes.ravel(), cols, strict=False):
        ax.hist(audit[c], bins=40, color="#0072B2", edgecolor="white", linewidth=0.4)
        if c in thresholds:
            ax.axvline(thresholds[c], color="#C0392B", linestyle="--", linewidth=1.2)
        ax.set_title(DESCRIPTOR_LABELS.get(c, c), fontsize=10)
        ax.set_ylabel("Clips")
    for ax in axes.ravel()[len(cols):]:
        ax.set_visible(False)
    fig.tight_layout()
    return fig


def plot_descriptors_by_group(audit: pd.DataFrame, cols: list[str]) -> Figure:
    """Box plots of descriptors per use group."""
    fig, axes = plt.subplots(1, len(cols), figsize=(4 * len(cols), 4))
    groups = list(config.USE_GROUP_ORDER)
    for ax, c in zip(np.atleast_1d(axes), cols, strict=True):
        data = [audit.loc[audit["use_group"] == g, c].to_numpy() for g in groups]
        bp = ax.boxplot(data, patch_artist=True, widths=0.6, showfliers=True,
                        flierprops={"markersize": 2, "alpha": 0.4})
        for patch, g in zip(bp["boxes"], groups, strict=True):
            patch.set_facecolor(GROUP_COLORS[g])
            patch.set_alpha(0.75)
        ax.set_xticks(range(1, len(groups) + 1), [GROUP_LABELS[g] for g in groups])
        ax.set_title(DESCRIPTOR_LABELS.get(c, c), fontsize=10)
    fig.tight_layout()
    return fig


def plot_descriptor_by_class(audit: pd.DataFrame, col: str, title: str, reference: float | None = None) -> Figure:
    """Box plot of one descriptor for each of the 50 classes, sorted by median (ties by mean)."""
    agg = audit.groupby("category", observed=True)[col].agg(["median", "mean"]).sort_values(["median", "mean"])
    med = agg["median"]
    data = [audit.loc[audit["category"] == c, col].to_numpy() for c in med.index]
    fig, ax = plt.subplots(figsize=(15, 4.8))
    bp = ax.boxplot(data, patch_artist=True, widths=0.7, flierprops={"markersize": 2, "alpha": 0.4})
    for patch, g in zip(bp["boxes"], _group_of(med.index), strict=True):
        patch.set_facecolor(GROUP_COLORS[g])
        patch.set_alpha(0.8)
    if reference is not None:
        ax.axhline(reference, color="#C0392B", linestyle="--", linewidth=1)
    ax.set_xticks(range(1, len(med) + 1), med.index.astype(str), rotation=75, ha="right", fontsize=7.5)
    ax.set_ylabel(DESCRIPTOR_LABELS.get(col, col))
    ax.set_title(title)
    _legend_groups(ax, "upper left")
    fig.tight_layout()
    return fig


def plot_correlation(corr: pd.DataFrame, title: str) -> Figure:
    """Annotated heatmap of a correlation matrix."""
    fig, ax = plt.subplots(figsize=(9, 7.5))
    im = ax.imshow(corr.to_numpy(), cmap="RdBu_r", vmin=-1, vmax=1)
    labels = [DESCRIPTOR_LABELS.get(c, c) for c in corr.columns]
    ax.set_xticks(range(len(labels)), labels, rotation=55, ha="right", fontsize=8.5)
    ax.set_yticks(range(len(labels)), labels, fontsize=8.5)
    for (i, j), v in np.ndenumerate(corr.to_numpy()):
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7,
                color="white" if abs(v) > 0.6 else "black")
    ax.grid(False)
    ax.set_title(title)
    fig.colorbar(im, ax=ax, shrink=0.8, label="Correlación de Spearman")
    fig.tight_layout()
    return fig


def plot_ranking(scores: pd.Series, title: str, xlabel: str, top: int = 20,
                 highlight: set[str] | None = None) -> Figure:
    """Horizontal bar chart of the ``top`` highest scores; ``highlight`` names are drawn in red."""
    s = scores.head(top)[::-1]
    highlight = highlight or set()
    colors = ["#C0392B" if i in highlight else "#0072B2" for i in s.index]
    fig, ax = plt.subplots(figsize=(8, 0.32 * len(s) + 1.2))
    ax.barh([DESCRIPTOR_LABELS.get(i, i) for i in s.index], s.to_numpy(), color=colors)
    ax.set_xlabel(xlabel)
    ax.set_title(title)
    fig.tight_layout()
    return fig


def plot_clip_examples(examples: list[dict], sr_logmel: int, hop: int) -> Figure:
    """Raw waveform, cleaned waveform and log-mel of a few clips.

    Each example is a dict with ``title``, ``raw`` and ``sr_raw``, ``clean`` and ``sr``, and ``logmel``.
    """
    fig, axes = plt.subplots(len(examples), 3, figsize=(15, 2.4 * len(examples)), squeeze=False)
    for row, ex in zip(axes, examples, strict=True):
        t_raw = np.arange(len(ex["raw"])) / ex["sr_raw"]
        row[0].plot(t_raw, ex["raw"], color="#555555", linewidth=0.4)
        row[0].set_title(f"{ex['title']}: original", fontsize=9)
        t_c = np.arange(len(ex["clean"])) / ex["sr"]
        row[1].plot(t_c, ex["clean"], color=ex.get("color", "#0072B2"), linewidth=0.4)
        row[1].set_title("limpio (16 kHz, -26 dBFS, sin relleno digital)", fontsize=9)
        for ax in row[:2]:
            ax.set_xlim(0, 5)
            ax.set_ylim(-1, 1)
        n_frames = ex["logmel"].shape[1]
        row[2].imshow(ex["logmel"], origin="lower", aspect="auto", cmap="magma",
                      extent=(0, n_frames * hop / sr_logmel, 0, ex["logmel"].shape[0]), vmin=-100, vmax=0)
        row[2].grid(False)
        row[2].set_title("log-mel (dB)", fontsize=9)
        row[2].set_ylabel("Banda mel")
    for ax in axes[-1]:
        ax.set_xlabel("Tiempo (s)")
    fig.tight_layout()
    return fig


def plot_mean_logmel(logmel: np.ndarray, table: pd.DataFrame, by: str, order: list[str],
                     labels: dict[str, str] | None = None) -> Figure:
    """Average log-mel spectrogram of each group of ``table[by]``."""
    labels = labels or {}
    fig, axes = plt.subplots(1, len(order), figsize=(3.4 * len(order), 3.4), sharey=True)
    for ax, g in zip(np.atleast_1d(axes), order, strict=True):
        idx = table.index[table[by].astype(str) == g].to_numpy()
        mean = np.asarray(logmel[idx], dtype=np.float64).mean(axis=0)
        ax.imshow(mean, origin="lower", aspect="auto", cmap="magma", vmin=-90, vmax=-20)
        ax.grid(False)
        ax.set_title(f"{labels.get(g, g)} (n={len(idx)})", fontsize=9)
        ax.set_xlabel("Frame")
    np.atleast_1d(axes)[0].set_ylabel("Banda mel")
    fig.tight_layout()
    return fig


def plot_before_after(raw: pd.DataFrame, clean: pd.DataFrame, probe: dict) -> Figure:
    """Distributions before/after cleaning and the leakage-probe accuracy."""
    fig, axes = plt.subplots(1, 4, figsize=(17, 3.8))
    specs = [("rms_dbfs", "Nivel RMS (dBFS)"), ("padding_s", "Relleno digital (s)"), ("bw_99", "Ancho de banda 99 % (Hz)")]
    for ax, (c, label) in zip(axes[:3], specs, strict=True):
        a = raw[c] if c in raw else raw["lead_zero_s"] + raw["tail_zero_s"]
        b = clean[c] if c in clean else clean["lead_zero_s"] + clean["tail_zero_s"]
        bins = np.histogram_bin_edges(np.concatenate([a, b]), bins=40)
        ax.hist(a, bins=bins, alpha=0.55, color="#555555", label="Original")
        ax.hist(b, bins=bins, alpha=0.55, color="#0072B2", label="Limpio")
        ax.set_title(label, fontsize=10)
        ax.set_yscale("log")
        ax.legend(frameon=False)
    names = {"artifacts": "7 descriptores\nde bajo nivel", "padding": "Posición del\nrelleno"}
    x = np.arange(len(probe))
    before = [probe[k]["before"]["mean_acc"] * 100 for k in probe]
    after = [probe[k]["after"]["mean_acc"] * 100 for k in probe]
    axes[3].bar(x - 0.2, before, 0.4, color="#555555", label="Original")
    axes[3].bar(x + 0.2, after, 0.4, color="#0072B2", label="Limpio")
    chance = next(iter(probe.values()))["before"]["chance"] * 100
    axes[3].axhline(chance, color="#C0392B", linestyle="--", linewidth=1, label="Azar (2 %)")
    axes[3].set_xticks(x, [names.get(k, k) for k in probe])
    axes[3].set_ylabel("Exactitud RF (%)")
    axes[3].set_title("Prueba de fuga por artefactos", fontsize=10)
    axes[3].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    return fig


def plot_pca(features: np.ndarray, table: pd.DataFrame, fit_mask: np.ndarray, title: str) -> Figure:
    """2-D PCA of standardised features (fitted on ``fit_mask`` rows), coloured by use group."""
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler

    scaler = StandardScaler().fit(features[fit_mask])
    pca = PCA(n_components=2, random_state=0).fit(scaler.transform(features[fit_mask]))
    z = pca.transform(scaler.transform(features))
    fig, ax = plt.subplots(figsize=(8, 6))
    for g in reversed(config.USE_GROUP_ORDER):   # draw ambient first, urgent on top
        m = (table["use_group"].astype(str) == g).to_numpy()
        ax.scatter(z[m, 0], z[m, 1], s=10 if g == "ambient" else 16, alpha=0.35 if g == "ambient" else 0.85,
                   color=GROUP_COLORS[g], label=f"{GROUP_LABELS[g]} ({m.sum()})", edgecolors="none")
    ev = pca.explained_variance_ratio_ * 100
    ax.set_xlabel(f"PC1 ({ev[0]:.1f} % var.)")
    ax.set_ylabel(f"PC2 ({ev[1]:.1f} % var.)")
    ax.set_title(title)
    ax.legend(frameon=False)
    fig.tight_layout()
    return fig
