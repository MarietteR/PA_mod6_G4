"""Models made with scikit-learn: B0, B1, M3 and the comparison pipelines.

The scalers and the selectors are steps of the pipeline, so they learn from the training data only.
"""

from __future__ import annotations

from functools import partial
from pathlib import Path

import joblib
import numpy as np
from scipy.special import softmax
from sklearn.decomposition import PCA
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, mutual_info_classif
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from care_sound_monitor.models.base import N_CLASSES

#: Model -> feature that it receives. B0 ignores its input.
CLASSICAL_FEATURES: dict[str, str] = {
    "B0": "F1", "B1": "F1", "M3": "F4", "F1_RF": "F1", "F1_S1_RF": "F1", "F2_SVM": "F2",
}
MODEL_FILE = "model.joblib"


def build_pipeline(name: str, params: dict, seed: int) -> Pipeline:
    """The untrained pipeline of one model. ``params`` is its section in ``params.yaml``."""
    p = params
    if name == "B0":
        return make_pipeline(DummyClassifier(strategy=p["strategy"], random_state=seed))
    if name == "B1":
        return make_pipeline(StandardScaler(), LogisticRegression(C=p["C"], max_iter=p["max_iter"]))
    if name == "M3":
        return make_pipeline(StandardScaler(), PCA(p["pca"], random_state=seed),
                             LogisticRegression(C=p["C"], max_iter=p["max_iter"]))
    if name == "F1_RF":
        return make_pipeline(RandomForestClassifier(p["n_estimators"], random_state=seed, n_jobs=-1))
    if name == "F1_S1_RF":
        return make_pipeline(SelectKBest(partial(mutual_info_classif, random_state=seed), k=p["k"]),
                             RandomForestClassifier(p["n_estimators"], random_state=seed, n_jobs=-1))
    if name == "F2_SVM":
        # break_ties: without it, predict() and the highest decision score can disagree.
        return make_pipeline(StandardScaler(), SVC(C=p["C"], break_ties=True))
    raise ValueError(f"Unknown classical model {name!r}; use one of: {', '.join(CLASSICAL_FEATURES)}")


class ClassicalModel:
    """One scikit-learn pipeline behind the :class:`SoundClassifier` interface."""

    def __init__(self, name: str, params: dict) -> None:
        if name not in CLASSICAL_FEATURES:
            raise ValueError(f"Unknown classical model {name!r}; use one of: {', '.join(CLASSICAL_FEATURES)}")
        self.name = name
        self.feature = CLASSICAL_FEATURES[name]
        self.params = dict(params)
        self.pipeline: Pipeline | None = None

    def fit(self, X, y, X_val=None, y_val=None, seed: int = 42) -> None:
        """Train the pipeline. ``X_val`` and ``y_val`` are not used."""
        # Without this check, a missing class would move the columns of predict_proba.
        missing = sorted(set(range(N_CLASSES)) - set(np.unique(y).tolist()))
        if missing:
            raise ValueError(f"The training data has no clips of these classes: {missing}")
        self.pipeline = build_pipeline(self.name, self.params, seed).fit(X, y)

    def _fitted(self) -> Pipeline:
        if self.pipeline is None:
            raise RuntimeError(f"{self.name} is not trained: call fit() first")
        return self.pipeline

    def predict_proba(self, X) -> np.ndarray:
        pipeline = self._fitted()
        if hasattr(pipeline, "predict_proba"):
            return pipeline.predict_proba(X)
        # SVC(probability=True) is deprecated. These values keep the order of the scores,
        # but they are not calibrated probabilities.
        return softmax(pipeline.decision_function(X), axis=1)

    def n_trained_params(self) -> int:
        """Weights of the logistic regression; 0 for the models without this type of weights."""
        last = self._fitted()[-1]
        return int(last.coef_.size + last.intercept_.size) if isinstance(last, LogisticRegression) else 0

    def save(self, path: Path) -> None:
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        joblib.dump({"name": self.name, "params": self.params, "pipeline": self._fitted()}, path / MODEL_FILE)

    @classmethod
    def load(cls, path: Path) -> ClassicalModel:
        """Read a saved model. Load only files that you trust: joblib can run code."""
        data = joblib.load(Path(path) / MODEL_FILE)
        model = cls(data["name"], data["params"])
        model.pipeline = data["pipeline"]
        return model
