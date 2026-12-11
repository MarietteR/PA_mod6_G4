"""Figures of the modeling reports."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from care_sound_monitor import config
from care_sound_monitor.visualization.eda import GROUP_COLORS, GROUP_LABELS, _legend_groups

BLUE, GRAY = "#0072B2", "#A0A0A0"
MODEL_LABELS: dict[str, str] = {
    "B0": "B0: azar", "B1": "B1: MFCC + regresión logística", "M1": "M1: CNN pequeña",
    "M2": "M2: YAMNet + Keras", "M3": "M3: YAMNet + PCA + reg. logística",
    "F1_RF": "MFCC + bosque aleatorio", "F1_S1_RF": "MFCC, mejores 20 + bosque", "F2_SVM": "Log-mel + SVM",
}


def plot_model_comparison(models: dict[str, dict], winner: str) -> Figure:
    """Mean macro-F1 of the five folds and its deviation; the winner in blue."""
    order = sorted(models, key=lambda m: models[m]["cv_mean"]["macro_f1"])
    mean = [models[m]["cv_mean"]["macro_f1"] for m in order]
    std = [models[m]["cv_std"]["macro_f1"] for m in order]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.barh([MODEL_LABELS.get(m, m) for m in order], mean, xerr=std, height=0.65,
            color=[BLUE if m == winner else GRAY for m in order], error_kw={"ecolor": "#333333", "capsize": 3})
    for i, (v, s) in enumerate(zip(mean, std, strict=True)):
        ax.text(v + s + 0.012, i, f"{v:.3f}", va="center", fontsize=9)
    ax.set(xlim=(0, 1), xlabel="F1 macro: promedio y desviación de los 5 folds")
    ax.grid(axis="y", visible=False)
    ax.set_title(f"Comparación de modelos (ganador: {winner})")
    fig.tight_layout()
    return fig


def plot_learning_curves(history: pd.DataFrame, names: tuple[str, ...] = ("M1", "M2")) -> Figure:
    """Training and validation loss by epoch; one line for each seed."""
    fig, axes = plt.subplots(1, len(names), figsize=(6 * len(names), 3.8), squeeze=False)
    for ax, name in zip(axes[0], names, strict=True):
        runs = list(history[history["model"] == name].groupby("seed"))
        for i, (_, run) in enumerate(runs):
            ax.plot(run["epoch"], run["loss"], color=GRAY, lw=1.6, label=None if i else "entrenamiento")
            ax.plot(run["epoch"], run["val_loss"], color=BLUE, lw=1.6, label=None if i else "validación (fold 4)")
        ax.set(title=f"{MODEL_LABELS[name]} ({len(runs)} semillas)", xlabel="Época", ylabel="Pérdida", ylim=(0, None))
        ax.legend(frameon=False)
    fig.tight_layout()
    return fig


def plot_confusion_matrix(y: np.ndarray, pred: np.ndarray, names: list[str], title: str) -> Figure:
    """50 x 50 confusion matrix: percentage of the clips of each real class."""
    n = len(names)
    matrix = np.zeros((n, n))
    np.add.at(matrix, (np.asarray(y), np.asarray(pred)), 1)
    matrix = 100 * matrix / np.maximum(matrix.sum(axis=1, keepdims=True), 1)
    fig, ax = plt.subplots(figsize=(13, 12))
    im = ax.imshow(matrix, cmap="Blues", vmin=0, vmax=100)
    for i, j in zip(*np.nonzero((matrix >= 10) & ~np.eye(n, dtype=bool)), strict=True):
        ax.text(j, i, f"{matrix[i, j]:.0f}", ha="center", va="center", fontsize=6.5, color="#C0392B")
    ax.set_xticks(range(n), names, rotation=90, fontsize=8)
    ax.set_yticks(range(n), names, fontsize=8)
    ax.set(xlabel="Clase predicha", ylabel="Clase real")
    ax.set_title(f"{title}\nEn rojo: confusiones del 10 % o más")
    ax.grid(False)
    fig.colorbar(im, ax=ax, shrink=0.7, label="% de los clips de la clase real")
    fig.tight_layout()
    return fig


def plot_per_class_f1(per_class: pd.DataFrame, title: str) -> Figure:
    """F1 of the 50 classes, from best to worst, coloured by use group."""
    s = per_class["f1"].sort_values()
    fig, ax = plt.subplots(figsize=(9, 11))
    ax.barh(s.index, s.to_numpy(), color=[GROUP_COLORS[config.use_group(c)] for c in s.index], height=0.75)
    ax.axvline(s.mean(), color="#333333", lw=1, ls="--")
    ax.text(s.mean() - 0.005, 0, f"promedio: {s.mean():.3f}", ha="right", va="center", fontsize=9,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
    ax.tick_params(axis="y", labelsize=8)
    ax.set(xlim=(0, 1), ylim=(-0.8, len(s) - 0.2), xlabel="F1 (clips de los 5 folds)")
    ax.grid(axis="y", visible=False)
    ax.set_title(title)
    _legend_groups(ax, "lower left")
    ax.get_legend().set_frame_on(True)
    fig.tight_layout()
    return fig


def plot_use_group_f1(models: dict[str, dict], winner: str, baseline: str = "B1") -> Figure:
    """Mean F1 of each use group: the baseline and the winner."""
    groups = config.USE_GROUP_ORDER
    x = np.arange(len(groups))
    fig, ax = plt.subplots(figsize=(8, 4))
    for shift, name, color in ((-0.2, baseline, GRAY), (0.2, winner, BLUE)):
        values = [models[name]["use_groups"].get(g, 0.0) for g in groups]
        bars = ax.bar(x + shift, values, width=0.38, color=color, label=MODEL_LABELS.get(name, name))
        ax.bar_label(bars, fmt="%.2f", padding=2, fontsize=9)
    ax.set_xticks(x, [GROUP_LABELS[g] for g in groups])
    ax.set(ylim=(0, 1.08), ylabel="F1 promedio de las clases")
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncols=2)
    fig.tight_layout()
    return fig
