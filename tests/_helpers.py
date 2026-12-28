"""Shared helpers for the repository tests (stdlib only)."""
import importlib.util
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / 'skills'
PILOT = SKILLS / 'procedural-blender-animation'
SUITE = ('procedural-blender-animation', 'three-d-body-animation', 'three-d-finishing',
         'three-d-hands-contacts', 'three-d-lookdev', 'three-d-mise-en-scene', 'three-d-modeling',
          'three-d-quality-review', 'three-d-rigging', 'three-d-staging', 'three-d-character-modeling',
          'three-d-face-modeling', 'three-d-motion-principles')


def load_script(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None and spec.loader is not None, path
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def blender_executable():
    """Blender is only used when the caller names it; never guessed."""
    exe = os.environ.get('BLENDER_EXECUTABLE')
    return exe if exe and Path(exe).is_file() else None
