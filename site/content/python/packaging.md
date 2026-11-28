# pip, venv & packaging

> [!idea] **pip** downloads *distributions* (wheels or source archives) from an index (PyPI) and unpacks them into a **site-packages** directory. A **virtual environment** is just a private copy of that arrangement, so every project gets its own dependency versions.

> [!analogy] A venv is a separate toolbox per project. Without it, every project shares one toolbox, and upgrading a screwdriver for project A breaks project B.

## What `import` can see

Run this to inspect your own environment (read-only):

@include examples/py_internals/imports_and_paths.py

Key facts: Python checks `sys.modules` (cache), then each folder in `sys.path` in order. `pip install` copies files into the `site-packages` entry of the **active** interpreter.

## Virtual environments

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install requests
python -m pip freeze > requirements.txt
```

- Always use `python -m pip` so you're sure which interpreter's pip runs.
- A venv is a folder: `pyvenv.cfg` + `Scripts/` (or `bin/`) + `Lib/site-packages`. Delete and recreate freely; don't commit it.

## Wheels vs. source

| | Wheel (`.whl`) | sdist (`.tar.gz`) |
| --- | --- | --- |
| Contents | pre-built files | source + build instructions |
| Install | just unzip: fast | build step (may need a C compiler) |
| Tag example | `cp313-win_amd64` | n/a |

“Failed building wheel” errors usually mean no wheel exists for your Python/OS, so pip tried compiling from source.

## Describing a project: `pyproject.toml`

```text
[project]
name = "handbook-demo"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["httpx>=0.27", "pydantic>=2"]

[project.optional-dependencies]
dev = ["pytest", "ruff"]

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"
```

This standard file replaced `setup.py`. Install your own project in editable mode with `pip install -e .[dev]`.

## Dependency management: choose one

| Tool | Strength |
| --- | --- |
| `pip` + `requirements.txt` | built-in, simple |
| `uv` | extremely fast (Rust); pip-compatible, manages Python versions and lockfiles |
| `poetry` / `pdm` / `hatch` | project + lockfile + publishing workflows |
| `pip-tools` | compile pinned `requirements.txt` from loose ones |

> [!remember] Pin exact versions for **applications** (reproducible deploys, via a lock file), use compatible ranges for **libraries**.

## Common problems

- **“It works on my machine”:** different dependency versions. Fix: lock file + venv + CI.
- **Wrong pip:** installed into the system Python instead of the venv. Fix: `python -m pip`, check `sys.prefix`.
- **Dependency conflicts:** two packages need incompatible versions. `pip check` and `uv pip tree` show the graph.
- **Supply chain:** only install packages you trust; use hash-pinned lockfiles for production; check for typosquats.

```quiz
Q: Why run `python -m pip install x` rather than `pip install x`?
- It's faster
+ It guarantees you install into the interpreter you are actually using
- It skips dependency checks
? Bare `pip` may belong to a different Python on your PATH.

Q: What does a virtual environment give you?
- A faster Python
+ Isolated site-packages per project
- A separate operating system
? Dependencies of different projects can't conflict.

Q: "Failed building wheel for X" most likely means...
+ No pre-built wheel matches your platform/Python, so pip tried to compile from source
- X is deprecated
- Your venv is corrupted
? Install a compiler/build tools, or use a Python version that has wheels.
```
