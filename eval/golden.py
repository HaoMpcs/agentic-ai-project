"""Load and validate a versioned golden-set manifest without running any model."""
from pathlib import Path

import yaml


class ManifestError(ValueError):
    pass


def load_manifest(path: Path, root: Path) -> dict:
    root = Path(root).resolve()
    data = yaml.safe_load(Path(path).read_text())
    if not isinstance(data, dict) or not isinstance(data.get('tasks'), list) or not data['tasks']:
        raise ManifestError('manifest must contain a nonempty tasks list')
    seen = set()
    for entry in data['tasks']:
        required = ('id', 'file', 'stratum', 'provenance', 'expected_choice', 'expected_state')
        if not isinstance(entry, dict) or any(key not in entry for key in required):
            raise ManifestError('entry lacks a required field')
        if entry['id'] in seen:
            raise ManifestError(f"duplicate task id: {entry['id']}")
        seen.add(entry['id'])
        target = (root / entry['file']).resolve()
        if not target.is_relative_to(root / 'tasks') or not target.is_file():
            raise ManifestError(f"task path must exist inside tasks/: {entry['file']}")
        task = yaml.safe_load(target.read_text())
        for key in ('id', 'stratum', 'provenance', 'expected_choice', 'expected_state'):
            if task.get(key) != entry[key]:
                raise ManifestError(f"{entry['id']} has inconsistent {key}")
        if bool(task.get('judge_required')) != bool(entry.get('judge_required')):
            raise ManifestError(f"{entry['id']} has inconsistent judge_required")
        if entry['stratum'] not in ('routine', 'unusual', 'adversarial', 'should-not-act'):
            raise ManifestError(f"invalid stratum for {entry['id']}")
    return data
