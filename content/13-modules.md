---
num: 13
title: Modules, Packages & Tooling
sub: How import works, how projects are laid out, and how code is shipped
color: #7b4a0e
hero: lazy import json
cols: 4
---
## Import statements
| import math :: bind the module `math`
| import os.path :: bind `os`, and load the submodule
| import numpy as np :: bind under another name
| from math import pi, tau :: bind names from a module
| from math import pi as p :: the same, renamed
| from . import sibling :: relative, inside a package
| from ..util import f :: one package up
| from m import * :: every public name; avoid outside the REPL
| lazy import json :: load on first use (3.15)
| lazy from x import y :: also lazy (3.15)
- A module's code runs once, on first import. Later imports reuse `sys.modules`.
- `__all__` lists what `import *` exports.
- Imports belong at the top: standard library, third party, then local.
## What happens on import
@d_import
```py
import sys, json
"json" in sys.modules        # → True
json.__name__, json.__package__  # → ('json', 'json')
json.__spec__.origin.endswith("__init__.py")  # → True
len(sys.meta_path) >= 3      # → True
```
### sys.path, in order
- The script's directory, or the current directory with `-m` and in the REPL. `-P` removes it.
- Directories in `PYTHONPATH`.
- The standard library.
- `site-packages`, where pip installs. `.pth` files can add more.
A file of yours called `random.py` hides the standard module. Since 3.13 the error message says so.
## Lazy imports (3.15)
A lazy import creates a light proxy. The real module loads the first time the name is used, so programs start faster.
```py
import sys
lazy import colorsys
"colorsys" in sys.modules    # → False
colorsys.rgb_to_hsv(1, 0, 0)  # → (0.0, 1.0, 1)
"colorsys" in sys.modules    # → True
```
- Allowed only at module level; not inside functions, classes or `try`.
- `import *` and `__future__` imports cannot be lazy.
- Errors such as a missing module appear at first use, and the traceback shows both places.
| __lazy_modules__ = [...] :: opt in, in code that must run on older versions
| -X lazy_imports=all :: make all eligible imports lazy
| PYTHON_LAZY_IMPORTS=all :: the same, from the environment
| sys.set_lazy_imports(mode) :: switch at run time
| sys.set_lazy_imports_filter :: choose module by module
## Packages
A package is a directory of modules. `__init__.py` runs when the package is first imported.
```text
myproject/
├─ pyproject.toml        # metadata and tool settings
├─ README.md
├─ LICENSE
├─ src/
│  └─ shop/
│     ├─ __init__.py     # public names, kept small
│     ├─ __main__.py     # python -m shop
│     ├─ cart.py
│     ├─ py.typed        # "this package has type hints"
│     └─ db/
│        ├─ __init__.py
│        └─ models.py
└─ tests/
   └─ test_cart.py
```
- The `src/` layout makes tests use the installed package, not the working copy.
- A directory without `__init__.py` is a **namespace package**. Several locations can contribute parts of it.
- Run package modules with `python -m shop.cart`. Running the file directly breaks relative imports.
### Data files
```py nx
from importlib import resources
text = resources.files("shop").joinpath("data.txt").read_text()
```
## Circular imports
When `a` imports `b` and `b` imports `a`, one of them sees a half-finished module. Ways out:
- Move the shared code to a third module.
- Use `import b`, then `b.name` inside functions, instead of `from b import name`.
- For type hints only, import under `if TYPE_CHECKING:`.
## Virtual environments
Give each project its own environment, so that dependencies never clash.
```sh
python -m venv .venv

source .venv/bin/activate        # Linux, macOS
.venv\Scripts\Activate.ps1       # Windows PowerShell

python -m pip install requests
deactivate
```
- Activation only adjusts `PATH`. Calling `.venv/bin/python` directly works as well.
- Never commit `.venv`. It is disposable: delete it and create it again.
- Many system Pythons refuse global `pip install` (PEP 668). Use an environment.
## pip
| pip install pkg :: latest compatible version
| pip install "pkg>=2,<3" :: within a range
| pip install -e . :: your project, in editable mode
| pip install -r requirements.txt :: from a list
| pip install -U pkg :: upgrade
| pip install --group dev :: a dependency group
| pip list --outdated :: what could be upgraded
| pip show pkg, pip check :: details; look for conflicts
| pip freeze :: exact installed versions
| pip uninstall pkg :: remove
Write `python -m pip` to be sure which Python you are changing.
## pyproject.toml
```text
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "shop"
version = "1.2.0"
description = "A small shop"
readme = "README.md"
requires-python = ">=3.12"
license = "MIT"
dependencies = [
    "httpx>=0.27",
    "tzdata; sys_platform == 'win32'",
]

[project.optional-dependencies]
postgres = ["psycopg>=3"]

[project.scripts]
shop = "shop.cli:main"       # installs a "shop" command

[dependency-groups]
dev = ["pytest", "ruff", "mypy"]
```
Common build backends: hatchling, setuptools, flit-core, uv_build, poetry-core, maturin for Rust and meson-python for C.
## Version specifiers
|= Specifier :: Accepts
| ==1.4.2 :: exactly that version
| ~=1.4.2 :: `>=1.4.2` and `<1.5`
| ~=1.4 :: `>=1.4` and `<2`
| >=1.4, !=1.5 :: a range with an exception
| ==1.4.* :: any 1.4 release
| pkg[extra] :: with optional dependencies
| pkg @ https://... :: from a direct URL
Libraries should give wide ranges. Applications should lock exact versions, for example in `pylock.toml` (PEP 751).
## Build and publish
```sh
python -m build                  # sdist and wheel in dist/
python -m twine upload dist/*    # send to PyPI
```
|= File :: Contents
| shop-1.2.0.tar.gz :: source distribution (sdist)
| shop-1.2.0-py3-none-any.whl :: wheel for any platform
| x-1.0-cp315-cp315-win_amd64.whl :: wheel with compiled code
| x-1.0-cp312-abi3-...whl :: stable ABI: 3.12 and later
From CI, prefer PyPI's Trusted Publishing to stored passwords.
## Popular third-party tools
|= Job :: Tools
| ~ Environments, locking :: uv, Poetry, PDM, Hatch, pip-tools
| ~ Install applications :: pipx, `uv tool`
| ~ Lint and format :: Ruff, Black, isort, Pylint
| ~ Type check :: mypy, Pyright, Pyrefly, ty
| ~ Test :: pytest, Hypothesis, coverage, tox, nox
| ~ Documentation :: Sphinx, MkDocs
| ~ Hooks :: pre-commit
| ~ Notebooks :: Jupyter, marimo
| ~ Single executable :: PyInstaller, Nuitka
## Single-file scripts
Inline metadata (PEP 723) lets tools install what a script needs:
```text
# /// script
# requires-python = ">=3.12"
# dependencies = ["httpx"]
# ///
import httpx
print(httpx.get("https://python.org").status_code)
```
Run it with `uv run script.py` or `pipx run script.py`.
`python -m zipapp dir -m "pkg:main"` packs pure-Python code into one runnable `.pyz` file.
## Command-line interfaces
```py
import argparse

def make_parser():
    p = argparse.ArgumentParser(prog="greet")
    p.add_argument("name")
    p.add_argument("-n", "--times", type=int, default=1)
    p.add_argument("--loud", action="store_true")
    p.add_argument("--lang", choices=["en", "fr"],
                   default="en")
    return p

a = make_parser().parse_args(["Ada", "-n", "2", "--loud"])
a.name, a.times, a.loud, a.lang  # → ('Ada', 2, True, 'en')
```
| nargs="*" "+" "?" N :: how many values to take
| action="append", "count" :: repeatable options, `-vvv`
| add_subparsers() :: commands like `git commit`
| add_mutually_exclusive_group() :: one or the other
| type=Path, type=float :: convert and validate
## importlib
```py
import importlib, importlib.util
importlib.import_module("os.path").join("a", "b")  # → 'a/b'
importlib.util.find_spec("no_such") is None  # → True
```
| importlib.reload(m) :: run a module's code again
| importlib.metadata.version("pip") :: installed version
| importlib.metadata.entry_points() :: discover plugins
| pkgutil.iter_modules(path) :: list modules
| runpy.run_path("f.py") :: run a file as a script
## Special module attributes
| __name__ :: full name, or `"__main__"`
| __file__ :: path of the source, when there is one
| __doc__ :: module docstring
| __all__ :: public names for `import *`
| __path__ :: packages only: where submodules live
| __spec__ :: how it was found; `.name`, `.origin`, `.cached`
| __getattr__(name) :: computed or deprecated attributes
| __dict__ :: the namespace itself
