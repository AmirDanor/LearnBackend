"""Architecture test helper: assert that module A never imports module B.

Used by the hexagonal / onion / clean examples to *prove* the dependency rule,
instead of just claiming it. Same idea as ArchUnit (Java) or NetArchTest (C#).
"""
import ast
from pathlib import Path


def imports_of(file: Path) -> set[str]:
    tree = ast.parse(file.read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module.split(".")[0])
        elif isinstance(node, ast.Import):
            found.update(a.name.split(".")[0] for a in node.names)
    return found


def assert_dependency_rule(folder: Path, forbidden: dict[str, set[str]]) -> None:
    """forbidden = {"domain": {"infrastructure"}} -> domain.py must not import infrastructure."""
    for module, banned in forbidden.items():
        bad = imports_of(folder / f"{module}.py") & banned
        assert not bad, f"Dependency rule broken: {module}.py imports {sorted(bad)}"
    print("dependency rule OK:", ", ".join(f"{m} !-> {sorted(b)}" for m, b in forbidden.items()))
