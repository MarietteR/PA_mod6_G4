"""Models B0-B1 (references), M1-M3 (candidates) and comparison pipelines (TDSP stage: modeling).

Importing this package does not import Keras; :func:`build_model` does, for M1 and M2.
"""

from care_sound_monitor.models.base import N_CLASSES, SoundClassifier, check_proba
from care_sound_monitor.models.registry import MODEL_NAMES, build_model

__all__ = ["MODEL_NAMES", "N_CLASSES", "SoundClassifier", "build_model", "check_proba"]
