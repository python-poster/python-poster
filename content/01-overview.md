---
num: 1
title: Python at a Glance
sub: What the language is, how to run it, and how source code is read
color: #1d4f7c
hero: $ python3.15 hello.py
cols: 4
---
## What Python is
Python is a high-level, general-purpose language created by Guido van Rossum and first released in 1991. CPython, written in C, is the reference implementation.
|= Trait :: What it means
|~ Dynamic :: names have no fixed type; objects do
|~ Strong :: `"1" + 1` is a `TypeError`, not a guess
|~ Multi-paradigm :: procedural, object-oriented, functional
|~ Indented :: whitespace delimits blocks, not braces
|~ Managed :: reference counting plus a cycle collector
|~ Batteries included :: a large standard library ships with it
|~ Gradually typed :: annotations are optional, checked by tools
## A complete program
```py
"""Count the most common words in some text."""
from collections import Counter
import re

def top_words(text: str, n: int = 3) -> list[tuple[str, int]]:
    words = re.findall(r"[a-z']+", text.lower())
    return Counter(words).most_common(n)

def main() -> None:
    text = "the cat and the hat and the bat"
    for word, count in top_words(text):
        print(f"{word:<5}{'#' * count} {count}")

if __name__ == "__main__":
    main()
```
- The first string in a module, class or function is its docstring, available as `__doc__`.
- `__name__` is `"__main__"` only when the file is run directly, so importing it does not run `main()`.
## From source to result
@d_pipeline
## The Zen of Python
`import this` prints all 19 aphorisms. The ones quoted most:
- Beautiful is better than ugly.
- Explicit is better than implicit.
- Simple is better than complex.
- Flat is better than nested.
- Readability counts.
- Errors should never pass silently.
- In the face of ambiguity, refuse the temptation to guess.
- There should be one, and preferably only one, obvious way to do it.
- If the implementation is hard to explain, it's a bad idea.
- Namespaces are one honking great idea.
## Running Python
|= Command :: Effect
| python file.py :: run a script
| python -m pkg.mod :: run a module found on `sys.path`
| python -c "code" :: run a string
| python - :: read the program from standard input
| python dir_or_zip :: run the `__main__.py` inside it
| python :: start the interactive shell (REPL)
| py -3.15 file.py :: pick a version with the Windows launcher
### Interpreter options
| -i :: stay interactive after the script ends
| -O, -OO :: drop `assert`; `-OO` also drops docstrings
| -X dev :: development mode: extra checks and warnings
| -X importtime :: show how long each import takes
| -X lazy_imports=all :: make eligible imports lazy (3.15)
| -X utf8=0 :: turn off the UTF-8 default (3.15)
| -W error :: turn warnings into exceptions
| -I :: isolated mode: ignore environment and user site
| -P :: do not prepend the script directory to `sys.path`
| -B :: do not write `.pyc` files
| -u :: unbuffered stdout and stderr
| -V, -VV :: print the version, or full build details
## Environment variables
| PYTHONPATH :: extra directories for `sys.path`
| PYTHONSTARTUP :: file run when the REPL starts
| PYTHONBREAKPOINT :: what `breakpoint()` calls; `0` disables it
| PYTHONDONTWRITEBYTECODE :: same as `-B`
| PYTHONHASHSEED :: fix the seed for `str` hashing
| PYTHONWARNINGS :: same as `-W`
| PYTHONSAFEPATH :: same as `-P`
| PYTHON_GIL :: `0` or `1`, on free-threaded builds
| PYTHON_COLORS, NO_COLOR :: control coloured output
## The interactive shell
The REPL has multi-line editing, syntax highlighting, coloured tracebacks and tab completion.
| _ :: the last result
| help, exit, quit :: commands; no parentheses needed
| F1 :: help browser
| F2 :: history without prompts
| F3 :: paste mode for large blocks
| Ctrl-D :: exit (Ctrl-Z then Enter on basic Windows shells)
```py
dir("")[-1]                  # → 'zfill'
type(3.0).__name__           # → 'float'
callable(print)              # → True
"upper" in dir(str)          # → True
```
## Keywords
35 reserved words can never be used as names:
~ False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield
5 soft keywords are special only in context, so they stay valid as names:
~ _ case lazy match type
```py
import keyword
len(keyword.kwlist)          # → 35
keyword.issoftkeyword("lazy")  # → True
match = "still a fine name"
```
## Lexical rules
- A logical line ends at a newline. Inside `()`, `[]` or `{}` it continues freely; elsewhere use a trailing `\`.
- Blocks are opened by `:` and shown by indentation. Use 4 spaces. Mixing tabs and spaces inconsistently raises `TabError`.
- `#` starts a comment that runs to the end of the line.
- `;` separates statements on one line. It is legal, and rarely a good idea.
- Source files are UTF-8 unless a `# -*- coding: ... -*-` line says otherwise.
- Identifiers may use Unicode letters, digits and `_`, may not start with a digit, and are case-sensitive.
```py
total = (1 + 2 +
         3)                  # brackets continue a line
café = "Unicode names work"
a = b = 0                    # chained assignment
a, b = b, a                  # swap without a temporary
```
## Names that carry meaning
| _x :: internal by convention
| __x :: mangled to `_Class__x` inside a class
| __x__ :: reserved for the language ("dunder")
| x_ :: avoids a clash, as in `class_`
| _ :: a throwaway value, or a wildcard in `case`
## Literals
| 42, 0x2A, 0o52, 0b101010 :: int
| 1_000_000 :: int, with digit separators
| 3.14, 1e-9, .5 :: float
| 2j :: imaginary part of a complex
| "a", 'a', """a""" :: str
| r"\d", b"\x00" :: raw str, bytes
| f"{x}", t"{x}" :: formatted str, template
| [1, 2], (1, 2), (1,) :: list, tuple, one-item tuple
| {1, 2}, {"k": 1} :: set, dict
| {}, set() :: empty dict, empty set
| None, True, False, ... :: singletons; `...` is `Ellipsis`
## Everything is an object
Every object has an identity, a type and a value. Assignment binds a name to an object and never copies it.
@d_names
```py
a = [1, 2]
b = a                        # same object, second name
b.append(3)
a                            # → [1, 2, 3]
a is b                       # → True
a == [1, 2, 3], a is [1, 2, 3][:]  # → (True, False)
```
- Use `==` to compare values and `is` to compare identity.
- Use `is` with `None`: `if x is None`.
## Truth testing
These are false; almost everything else is true.
~ None False 0 0.0 0j Decimal(0) "" b"" [] () {} set() range(0)
A class decides with `__bool__`, or failing that `__len__`.
```py
bool([]), bool([0]), bool("False")  # → (False, True, True)
0 or "default"               # → 'default'
"a" and "b"                  # → 'b'
```
`and` and `or` return one of their operands and stop as soon as the answer is known.
## Style: PEP 8 in brief
| snake_case :: functions, variables, modules
| PascalCase :: classes, type variables, exceptions
| UPPER_CASE :: constants
| 4 spaces :: per indentation level
| 79 or 88 :: usual line-length limits
| 2 blank lines :: around top-level definitions
| imports :: standard library, third party, local
Formatters and linters such as Ruff and Black apply these rules automatically.
## Everyday tools in the standard library
| python -m venv .venv :: create a virtual environment
| python -m pip install X :: install a package
| python -m http.server :: serve the current directory
| python -m json.tool f :: check and indent JSON
| python -m pdb file.py :: debug
| python -m unittest :: discover and run tests
| python -m timeit "expr" :: time a snippet
| python -m profiling.sampling :: sampling profiler (3.15)
| python -m dis file.py :: show bytecode
| python -m pydoc name :: read documentation
| python -m sqlite3 f.db :: SQL shell
## Implementations
|~ CPython :: the reference; what python.org ships
|~ PyPy :: fast, with a tracing JIT
|~ MicroPython :: microcontrollers
|~ GraalPy :: runs on GraalVM
|~ Pyodide :: CPython in the browser through WebAssembly
## Release rhythm
One feature release arrives each October. Each gets two years of bug fixes, then three of security fixes.
| 3.15 :: current; supported to October 2031
| 3.14 :: bug fixes to October 2027
| 3.11 to 3.13 :: security fixes only
| 3.10 and older :: end of life
