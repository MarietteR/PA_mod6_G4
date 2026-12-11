"""The list of models. All the other code gets its models from :func:`build_model`."""

from __future__ import annotations

from care_sound_monitor.models.base import SoundClassifier
from care_sound_monitor.models.classical import CLASSICAL_FEATURES, ClassicalModel

#: References, candidates, and the pipelines that are only in the comparison table.
MODEL_NAMES: tuple[str, ...] = ("B0", "B1", "M1", "M2", "M3", "F1_RF", "F1_S1_RF", "F2_SVM")


def build_model(name: str, params: dict) -> SoundClassifier:
    """Create one untrained model. ``params`` is the full content of ``params.yaml``."""
    if name not in MODEL_NAMES:
        raise ValueError(f"Unknown model {name!r}; use one of: {', '.join(MODEL_NAMES)}")
    model_params = params["models"][name]
    if name in CLASSICAL_FEATURES:
        return ClassicalModel(name, model_params)
    # Keras takes seconds to import: do it only for the models that need it.
    if name == "M1":
        from care_sound_monitor.models.cnn import CnnModel

        return CnnModel(model_params, params["keras"])
    from care_sound_monitor.models.yamnet_head import YamnetHead

    return YamnetHead(model_params, params["keras"])
