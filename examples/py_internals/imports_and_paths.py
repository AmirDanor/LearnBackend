"""What `import x` really does, and what pip actually installs. Safe, read-only introspection."""
import importlib.metadata as md
import importlib.util
import sys
import sysconfig

# 1. Imports are cached in a dict. The second `import json` is just a dict lookup.
import json
assert sys.modules["json"] is json

# 2. Where Python looks for modules, in order: script dir, stdlib, site-packages (where pip installs).
print("search path :")
for p in sys.path[:4]:
    print("   ", p)
print("site-packages:", sysconfig.get_paths()["purelib"])

# 3. Am I inside a virtual environment? (a venv = a folder with its own site-packages + a pyvenv.cfg)
in_venv = sys.prefix != sys.base_prefix
print("in venv     :", in_venv, "|", sys.prefix)

# 4. Find a module WITHOUT importing it - how tools check for optional dependencies.
assert importlib.util.find_spec("asyncio") is not None
assert importlib.util.find_spec("definitely_not_installed_xyz") is None

# 5. pip installs "distributions"; their metadata is queryable.
pip_version = md.version("pip") if importlib.util.find_spec("pip") else "n/a"
print("pip version :", pip_version)
print("imports_and_paths OK")
