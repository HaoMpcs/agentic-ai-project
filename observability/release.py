"""Content-addressed identity for files that affect runtime behavior."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from harness import ROOT


DIRECTORIES = ("agent", "app", "channel", "harness", "observability", "policy", "sandbox")
FILES = ("Makefile", "run.py", "requirements.txt", "settings.yaml", "pricing.yaml", "switches.yaml")
SUFFIXES = {".py", ".html", ".yaml", ".yml", ".css", ".js", ".txt", ".json"}


def _files(root: Path) -> list[Path]:
    top = [root / name for name in FILES if (root / name).is_file()]
    packages = [path for directory in DIRECTORIES for path in (root / directory).rglob("*")
                if path.is_file() and path.suffix in SUFFIXES and "__pycache__" not in path.parts]
    return sorted(top + packages)


def fingerprint(root: Path = ROOT) -> str:
    digest = sha256()
    for path in _files(root):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def identifier(root: Path = ROOT) -> str:
    """Observe disk changes on the next step, while omitting Git from the identity."""
    signature = tuple((str(path), path.stat().st_mtime_ns, path.stat().st_size) for path in _files(root))
    return _cached(root, signature)


@lru_cache(maxsize=8)
def _cached(root, signature):
    return fingerprint(root)
