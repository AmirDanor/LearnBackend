"""Run every example and report pass/fail:  python examples/run_all.py

Rule: a folder named py_* runs all its scripts; any other folder runs its main.py.
If a page on the site shows code from examples/, this proves that code actually runs.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def scripts() -> list[Path]:
    found = []
    for folder in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
        if folder.name.startswith("py_"):
            found += sorted(p for p in folder.glob("*.py") if not p.name.startswith("_"))
        elif (folder / "main.py").exists():
            found.append(folder / "main.py")
    return found


failed = []
for script in scripts():
    r = subprocess.run([sys.executable, script.name], cwd=script.parent, capture_output=True, text=True, timeout=120)
    print("PASS" if r.returncode == 0 else "FAIL", script.relative_to(ROOT))
    if r.returncode:
        failed.append(script)
        print((r.stdout + r.stderr).strip())
sys.exit(1 if failed else 0)
