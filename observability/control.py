"""Kill switch managed from the trusted local filesystem, outside the model."""
from pathlib import Path

from harness.paths import state_dir


def marker() -> Path:
    return state_dir() / "tool-dispatch.disabled"


def disabled() -> bool:
    return marker().exists()
