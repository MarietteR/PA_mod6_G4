"""Inference (TDSP stage: deployment): audio -> class name, probability and alert status.

    from care_sound_monitor.inference import predict
    predict("clip.wav").pairs()     # [("glass_breaking", 0.93), ...]

Importing this package does not import TensorFlow or MLflow. The first call of :func:`predict`
loads the serving bundle (``models/serving/``, or ``$CSM_BUNDLE_DIR``); only then is TensorFlow imported.
"""

from care_sound_monitor.inference.bundle import BundleError, export_bundle, load_bundle
from care_sound_monitor.inference.predictor import (
    SERVING_DIR,
    AudioError,
    ClassScore,
    Prediction,
    Predictor,
    default_predictor,
    predict,
    read_audio,
)

__all__ = [
    "SERVING_DIR",
    "AudioError",
    "BundleError",
    "ClassScore",
    "Prediction",
    "Predictor",
    "default_predictor",
    "export_bundle",
    "load_bundle",
    "predict",
    "read_audio",
]
