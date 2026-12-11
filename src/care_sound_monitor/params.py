"""Loader of ``params.yaml``, the single source of the modeling parameters."""

from __future__ import annotations

from pathlib import Path

import yaml

from care_sound_monitor import config

PARAMS_FILE: Path = config.PROJECT_ROOT / "params.yaml"

#: Sections that every step needs.
REQUIRED_SECTIONS: tuple[str, ...] = ("seed", "split", "features")


def load_params(path: Path = PARAMS_FILE) -> dict:
    """Read ``params.yaml``. Raises if the file or a required section is missing."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Parameter file not found: {path}")
    params = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    missing = [s for s in REQUIRED_SECTIONS if s not in params]
    if missing:
        raise ValueError(f"Missing sections in {path}: {', '.join(missing)}")
    return params
