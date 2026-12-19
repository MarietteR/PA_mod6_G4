"""MLflow: one run for each training, and the registry with the final model."""

from __future__ import annotations

import os
import subprocess
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import mlflow
import mlflow.keras
import mlflow.sklearn
from mlflow.exceptions import MlflowException

from care_sound_monitor import config

TRACKING_URI: str = f"sqlite:///{config.PROJECT_ROOT / 'mlruns.db'}"
ARTIFACTS_DIR: Path = config.PROJECT_ROOT / "mlartifacts"
REGISTERED_NAME: str = "esc50-classifier"
CHAMPION: str = "champion"


def experiment_of(model_name: str) -> str:
    """MLflow experiment of one model."""
    return {"M1": "esc50-cnn", "M2": "esc50-yamnet", "M3": "esc50-yamnet"}.get(model_name, "esc50-baseline")


#: Commit of the code when Git is not available, e.g. a Colab archive without ``.git`` (Phase 3.1).
GIT_COMMIT_ENV: str = "CSM_GIT_COMMIT"


def _git(*args: str) -> str:
    """Git output. Without Git, ``rev-parse HEAD`` comes from ``$CSM_GIT_COMMIT``; the rest is "unknown"."""
    try:
        return subprocess.run(["git", *args], cwd=config.PROJECT_ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        if args == ("rev-parse", "HEAD"):
            return os.environ.get(GIT_COMMIT_ENV, "unknown")
        return "unknown"


@contextmanager
def tracked_run(experiment: str, run_name: str, params: dict) -> Iterator[mlflow.ActiveRun]:
    """Record one training. Inside the block, use ``mlflow.log_metrics`` and the other MLflow functions."""
    mlflow.set_tracking_uri(TRACKING_URI)
    if mlflow.get_experiment_by_name(experiment) is None:
        # An absolute folder: the default one depends on the current directory.
        mlflow.create_experiment(experiment, artifact_location=(ARTIFACTS_DIR / experiment).as_uri())
    mlflow.set_experiment(experiment)
    tags = {"git_commit": _git("rev-parse", "HEAD"),
            "git_dirty": str(bool(_git("status", "--porcelain"))),
            "data_version": "v2", "tdsp_stage": "modeling"}
    with mlflow.start_run(run_name=run_name, tags=tags) as run:
        mlflow.log_params(params)
        yield run


def register_champion(run_id: str, model) -> str:
    """Add a trained model to a run, register it, and give it the alias ``champion``; returns its version."""
    mlflow.set_tracking_uri(TRACKING_URI)
    kind = "keras" if hasattr(model, "net") else "sklearn"
    with mlflow.start_run(run_id=run_id):
        if kind == "keras":
            info = mlflow.keras.log_model(model.net, name="model", registered_model_name=REGISTERED_NAME)
            with tempfile.TemporaryDirectory() as tmp:  # M1 needs its mean and deviation to predict
                model.save(Path(tmp))
                mlflow.log_artifact(str(Path(tmp) / "settings.json"))
        else:
            # cloudpickle: the default format (skops) does not accept some of the steps.
            info = mlflow.sklearn.log_model(model.pipeline, name="model", serialization_format="cloudpickle",
                                            registered_model_name=REGISTERED_NAME)
    version = str(info.registered_model_version)
    client = mlflow.MlflowClient()
    client.set_registered_model_alias(REGISTERED_NAME, CHAMPION, version)
    for key, value in {"model": model.name, "feature": model.feature, "kind": kind}.items():
        client.set_model_version_tag(REGISTERED_NAME, version, key, value)
    return version


def load_champion() -> tuple[object, str]:
    """The registered model and its type (``"keras"`` or ``"sklearn"``)."""
    mlflow.set_tracking_uri(TRACKING_URI)
    try:
        version = mlflow.MlflowClient().get_model_version_by_alias(REGISTERED_NAME, CHAMPION)
    except MlflowException as e:
        raise RuntimeError("There is no champion. Run scripts/evaluation/main.py first.") from e
    kind = version.tags["kind"]
    loader = mlflow.keras if kind == "keras" else mlflow.sklearn
    return loader.load_model(f"models:/{REGISTERED_NAME}@{CHAMPION}"), kind
