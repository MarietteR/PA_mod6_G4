"""The serving bundle: one folder with everything that production needs, and nothing else.

    models/serving/
    ├── model.joblib            the champion pipeline (M3), or model.keras (M2)
    ├── yamnet/                 YAMNet SavedModel
    ├── labels.json             50 items {"class_id", "label", "use_group"}, ordered by class_id
    └── serving_config.json     the values that predict() needs, and the origin of the model

:func:`export_bundle` reads the MLflow registry (training environment). :func:`load_bundle` reads
only the folder: it does not need MLflow, ``mlruns.db``, ``data/`` or ``params.yaml``.
"""

from __future__ import annotations

import json
import shutil
from dataclasses import asdict
from datetime import UTC, datetime
from functools import partial
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import joblib
import numpy as np

from care_sound_monitor import config
from care_sound_monitor.database.acquisition import sha256sum
from care_sound_monitor.features.embeddings import embed_clip, load_yamnet
from care_sound_monitor.preprocessing.audio import AudioConfig

LABELS_FILE = "labels.json"
SETTINGS_FILE = "serving_config.json"
YAMNET_DIR = "yamnet"
MODEL_FILES = {"sklearn": "model.joblib", "keras": "model.keras"}
#: Champions that the export accepts: both use the F4 feature (2048 YAMNet values). M1 needs a log-mel
#: image and its own normalization, which the serving code does not make.
SUPPORTED_MODELS: tuple[str, ...] = ("M2", "M3")
#: The library that must have the same version in training and in production, for each model type.
MODEL_LIBRARY = {"sklearn": "scikit-learn", "keras": "keras"}
YAMNET_SOURCE: Path = config.DOWNLOAD_DIR / "yamnet" / "model"


class BundleError(RuntimeError):
    """The bundle is missing, incomplete, or not compatible with the installed packages."""


class KerasProbabilities:
    """``predict_proba`` for a Keras network that ends with a softmax (M2)."""

    def __init__(self, net) -> None:
        self.net = net

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.net.predict(np.asarray(X, dtype=np.float32), verbose=0)


def _version(package: str) -> str | None:
    try:
        return version(package)
    except PackageNotFoundError:
        return None


def _audio_settings(cfg: AudioConfig) -> dict:
    """All ``AudioConfig`` values that the cleaning uses (the fold table is not one of them)."""
    return {k: v for k, v in asdict(cfg).items() if k != "split_by_fold"}


def make_labels(class_names: list[str]) -> list[dict]:
    """``labels.json`` content: class number, name and use group of each class."""
    return [{"class_id": i, "label": name, "use_group": config.use_group(name)}
            for i, name in enumerate(class_names)]


def _readable(folder: Path) -> None:
    """Folders 755 and files 644: any user can read the bundle (the YAMNet archive has private modes)."""
    folder.chmod(0o755)
    for p in folder.rglob("*"):
        p.chmod(0o755 if p.is_dir() else 0o644)


# --------------------------------------------------------------------------- #
# Export (training environment)
# --------------------------------------------------------------------------- #
def _champion() -> tuple[object, str, dict]:
    """The registered champion, its type, and its origin (MLflow is imported here only)."""
    import mlflow

    from care_sound_monitor.training import tracking

    model, kind = tracking.load_champion()
    mlflow.set_tracking_uri(tracking.TRACKING_URI)
    client = mlflow.MlflowClient()
    mv = client.get_model_version_by_alias(tracking.REGISTERED_NAME, tracking.CHAMPION)
    run_tags = client.get_run(mv.run_id).data.tags
    origin = {"model_name": mv.tags.get("model", "unknown"), "feature": mv.tags.get("feature"),
              "registry_name": tracking.REGISTERED_NAME, "registry_alias": tracking.CHAMPION,
              "registry_version": str(mv.version), "run_id": mv.run_id,
              "git_commit": run_tags.get("git_commit", "unknown"),
              "data_version": run_tags.get("data_version", "unknown")}
    return model, kind, origin


def export_bundle(out_dir: Path, params: dict, class_names: list[str],
                  yamnet_dir: Path = YAMNET_SOURCE) -> Path:
    """Copy the champion, YAMNet, the labels and the settings into ``out_dir``; returns ``out_dir``.

    ``params`` is the content of ``params.yaml`` (sections ``features`` and ``serving``).
    ``class_names`` gives the name of each class, ordered by class number.
    The bundle is made in a temporary folder first, so a failed export leaves no partial bundle.
    """
    out_dir, yamnet_dir = Path(out_dir), Path(yamnet_dir)
    if len(class_names) != config.N_CLASSES:
        raise BundleError(f"Expected {config.N_CLASSES} class names, got {len(class_names)}")
    if not (yamnet_dir / "saved_model.pb").exists():
        raise BundleError(f"YAMNet not found in {yamnet_dir}. Run scripts/feature_extraction/main.py first.")

    model, kind, origin = _champion()
    if origin["model_name"] not in SUPPORTED_MODELS or origin["feature"] != "F4":
        raise BundleError(f"The champion is {origin['model_name']} (feature {origin['feature']}). "
                          f"The export accepts {', '.join(SUPPORTED_MODELS)} only (models with the F4 input).")

    tmp = out_dir.parent / f".{out_dir.name}.tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    try:
        model_file = tmp / MODEL_FILES[kind]
        if kind == "sklearn":
            joblib.dump(model, model_file)
        else:
            model.save(model_file)
        shutil.copytree(yamnet_dir, tmp / YAMNET_DIR, ignore=shutil.ignore_patterns("*.tar.gz"))
        (tmp / LABELS_FILE).write_text(json.dumps(make_labels(class_names), indent=2) + "\n", encoding="utf-8")

        features, serving = params["features"], params["serving"]
        settings = {
            **origin,
            "model_kind": kind,
            "model_file": model_file.name,
            "sha256": sha256sum(model_file),
            "exported_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "feature_settings": {"pooling": features["yamnet_pooling"],
                                 "min_level_dbfs": features["yamnet_min_level_dbfs"]},
            "audio": _audio_settings(AudioConfig()),
            "serving": {k: serving[k] for k in ("top_k", "alert_groups", "alert_min_probability",
                                                "min_seconds", "max_seconds")},
            "versions": {p: _version(p) for p in ("numpy", "scikit-learn", "tensorflow", "keras", "soundfile")},
        }
        (tmp / SETTINGS_FILE).write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        _readable(tmp)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    shutil.rmtree(out_dir, ignore_errors=True)
    tmp.rename(out_dir)
    return out_dir


# --------------------------------------------------------------------------- #
# Load (production)
# --------------------------------------------------------------------------- #
def read_settings(path: Path) -> dict:
    """``serving_config.json`` of a bundle, after the file checks of :func:`load_bundle`."""
    path = Path(path)
    if not (path / SETTINGS_FILE).is_file():
        raise BundleError(f"No serving bundle in {path}. Run: python scripts/inference/main.py export")
    settings = json.loads((path / SETTINGS_FILE).read_text(encoding="utf-8"))
    missing = [f for f in (settings["model_file"], LABELS_FILE, f"{YAMNET_DIR}/saved_model.pb")
               if not (path / f).exists()]
    if missing:
        raise BundleError(f"The bundle {path} is incomplete; missing: {', '.join(missing)}")
    if sha256sum(path / settings["model_file"]) != settings["sha256"]:
        raise BundleError(f"The SHA-256 of {settings['model_file']} is not the value in {SETTINGS_FILE}")
    library = MODEL_LIBRARY[settings["model_kind"]]
    expected, installed = settings["versions"].get(library), _version(library)
    if expected != installed:
        raise BundleError(f"The bundle needs {library} {expected}, but {installed} is installed. "
                          "Install that version, or export the bundle again.")
    return settings


def load_bundle(path: Path) -> tuple[object, object, list[dict], dict]:
    """``(model, embed, labels, settings)`` of a bundle. Raises :class:`BundleError` if a check fails."""
    path = Path(path)
    settings = read_settings(path)
    labels = json.loads((path / LABELS_FILE).read_text(encoding="utf-8"))
    if len(labels) != config.N_CLASSES:
        raise BundleError(f"{LABELS_FILE} has {len(labels)} items, not {config.N_CLASSES}")

    if settings["model_kind"] == "sklearn":
        model = joblib.load(path / settings["model_file"])
    else:
        import keras

        model = KerasProbabilities(keras.models.load_model(path / settings["model_file"]))
    yamnet = load_yamnet(path / YAMNET_DIR)
    feature = settings["feature_settings"]
    embed = partial(embed_clip, yamnet, method=feature["pooling"], min_level=feature["min_level_dbfs"])
    return model, embed, labels, settings
