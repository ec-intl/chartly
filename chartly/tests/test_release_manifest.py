"""Prevent runtime modules from being omitted from distribution branches."""
from pathlib import Path


def test_distribution_includes_runtime_modules():
    """Every public package module must survive production publication."""
    root = Path(__file__).resolve().parents[2]
    manifest = set((root / "scripts/release-files.txt").read_text().splitlines())
    runtime_modules = {
        path.relative_to(root).as_posix() for path in (root / "chartly").glob("*.py")
    }
    assert runtime_modules <= manifest, runtime_modules - manifest
