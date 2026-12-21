---
num: 10
title: Errors, Debugging & Testing
sub: Exceptions, tracebacks, logging, warnings, the debugger and unit tests
color: #a12a1e
hero: except* ValueError as eg:
cols: 4
---
## The full try statement
@d_tryflow
```py
def parse(text):
    steps = []
    try:
        n = int(text)
    except ValueError as e:
        steps.append("except")
        n = None
    else:
        steps.append("else")
    finally:
        steps.append("finally")
    return n, steps

parse("7")                   # → (7, ['else', 'finally'])
parse("x")                   # → (None, ['except', 'finally'])
```
- Clauses are tried in order. The first match wins, so list subclasses before their parents.
- Several types: `except (A, B) as e:`, or `except A, B:` without `as` (3.14).
- The name after `as` is deleted when the block ends.
- A bare `except:` also catches `KeyboardInterrupt` and `SystemExit`. Use `except Exception:`.
- Keep the `try` block as short as possible.
## Built-in exception hierarchy
```text
BaseException
├─ GeneratorExit
├─ KeyboardInterrupt
├─ SystemExit
├─ BaseExceptionGroup
└─ Exception
   ├─ ArithmeticError
   │  ├─ FloatingPointError
   │  ├─ OverflowError
   │  └─ ZeroDivisionError
   ├─ AssertionError
   ├─ AttributeError
   ├─ BufferError
   ├─ EOFError
   ├─ ExceptionGroup      # also a BaseExceptionGroup
   ├─ ImportError
   │  ├─ ImportCycleError    # new in 3.15
   │  └─ ModuleNotFoundError
   ├─ LookupError
   │  ├─ IndexError
   │  └─ KeyError
   ├─ MemoryError
   ├─ NameError
   │  └─ UnboundLocalError
   ├─ OSError
   │  ├─ BlockingIOError
   │  ├─ ChildProcessError
   │  ├─ ConnectionError
   │  │  ├─ BrokenPipeError
   │  │  ├─ ConnectionAbortedError
   │  │  ├─ ConnectionRefusedError
   │  │  └─ ConnectionResetError
   │  ├─ FileExistsError
   │  ├─ FileNotFoundError
   │  ├─ InterruptedError
   │  ├─ IsADirectoryError
   │  ├─ NotADirectoryError
   │  ├─ PermissionError
   │  ├─ ProcessLookupError
   │  └─ TimeoutError
   ├─ ReferenceError
   ├─ RuntimeError
   │  ├─ NotImplementedError
   │  ├─ PythonFinalizationError
   │  └─ RecursionError
   ├─ StopAsyncIteration
   ├─ StopIteration
   ├─ SyntaxError
   │  └─ IndentationError
   │     └─ TabError
   ├─ SystemError
   ├─ TypeError
   ├─ ValueError
   │  └─ UnicodeError
   │     ├─ UnicodeDecodeError
   │     ├─ UnicodeEncodeError
   │     └─ UnicodeTranslateError
   └─ Warning             # see Warnings
```
## Raising and chaining
```py
class ConfigError(Exception):
    """Raised when settings are unusable."""

def load(d):
    try:
        return d["port"]
    except KeyError as e:
        raise ConfigError("no port set") from e

try:
    load({})
except ConfigError as e:
    err = e
str(err), repr(err.__cause__)  # → ('no port set', "KeyError('port')")
```
| raise :: re-raise the exception being handled
| raise X from e :: "direct cause"; sets `__cause__`
| raise X :: while handling `e`: sets `__context__`
| raise X from None :: hide the original
| e.add_note("...") :: append a line to the traceback (3.11)
| e.args, e.__traceback__ :: the arguments, the traceback
Custom exceptions should derive from `Exception`. Give a library one base class so callers can catch everything from it.
## Exception groups (3.11)
A group carries several unrelated errors at once. `except*` handles the matching part and lets the rest continue.
```py
def work():
    raise ExceptionGroup("batch", [
        ValueError("bad age"),
        OSError("disk"),
    ])

seen = []
try:
    work()
except* ValueError as eg:
    seen += [str(e) for e in eg.exceptions]
except* OSError as eg:
    seen.append(len(eg.exceptions))
seen                         # → ['bad age', 1]
```
- More than one `except*` clause can run.
- `except` and `except*` cannot be mixed in one `try`.
- `asyncio.TaskGroup` raises groups.
- `eg.split(cond)` and `eg.subgroup(cond)` filter by type or test.
## Two styles
```py
d = {"a": 1}
# LBYL: look before you leap
n = d["b"] if "b" in d else 0
# EAFP: easier to ask forgiveness than permission
try:
    n = d["b"]
except KeyError:
    n = 0
n                            # → 0
```
EAFP avoids race conditions, such as a file vanishing between the check and the use. A `try` that does not raise costs almost nothing.
## Reading a traceback
```text
Traceback (most recent call last):
  File "app.py", line 9, in <module>
    total(cart)
    ~~~~~^^^^^^
  File "app.py", line 5, in total
    return cart["price"] * cart["qyt"]
                           ~~~~^^^^^^^
KeyError: 'qyt'
```
Read from the bottom: the error, then the line that raised it, then who called it. Carets mark the exact expression (3.11).
### Helpful hints
```py
import math
try:
    math.sqroot(2)
except AttributeError as e:
    e.name                   # the interpreter suggests 'sqrt'
[].push(1)                   # ! AttributeError
```
Since 3.15 that last message ends with `Did you mean '.append'?`
## Debugging with pdb
Put `breakpoint()` in the code, or start with `python -m pdb file.py`.
|= Command :: Action
| h :: help
| l, ll :: list nearby source, or the whole function
| w, u, d :: show the stack; move up or down
| n, s :: next line; step into a call
| r, c, unt :: run to return, next breakpoint, or a later line
| b file:line, cond :: set a breakpoint
| tbreak, cl :: one-time breakpoint; clear
| p x, pp x :: print, pretty-print
| display x :: show `x` whenever it changes
| a, whatis x :: arguments; type of `x`
| interact :: open a REPL here
| !stmt :: run a Python statement
| q :: quit
| python -m pdb -p PID :: attach to a running process (3.14)
| pdb.pm() :: examine the last crash
## Logging
```py nx
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)

log.info("user %s logged in", user)   # formatted lazily
try:
    risky()
except OSError:
    log.exception("upload failed")    # adds the traceback
```
|= Level :: Value :: Use
| DEBUG :: 10 :: details for diagnosis
| INFO :: 20 :: normal events
| WARNING :: 30 :: something unexpected; the default level
| ERROR :: 40 :: an operation failed
| CRITICAL :: 50 :: the program may not continue
Loggers form a tree by dotted name. Records climb to the root, and handlers decide where they go.
~ StreamHandler FileHandler RotatingFileHandler TimedRotatingFileHandler SysLogHandler SMTPHandler QueueHandler NullHandler
Libraries should only create loggers. Applications configure them, often with `logging.config.dictConfig`.
## Warnings
```py
import warnings

@warnings.deprecated("use new() instead")
def old(): return 1

with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    old()
w[0].category.__name__       # → 'DeprecationWarning'
```
~ UserWarning DeprecationWarning PendingDeprecationWarning FutureWarning SyntaxWarning RuntimeWarning ResourceWarning ImportWarning EncodingWarning UnicodeWarning BytesWarning
Filter actions: `default`, `error`, `ignore`, `always`, `module`, `once`.
`DeprecationWarning` is shown by default only in `__main__`.
## unittest
```py
import unittest

class TestInt(unittest.TestCase):
    def setUp(self):                # before each test
        self.n = int("42")

    def test_value(self):
        self.assertEqual(self.n, 42)

    def test_error(self):
        with self.assertRaises(ValueError):
            int("x")

    def test_many(self):
        for s, want in [("1", 1), ("-2", -2)]:
            with self.subTest(s=s):
                self.assertEqual(int(s), want)

suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestInt)
result = unittest.TextTestRunner(verbosity=0).run(suite)
result.testsRun, result.wasSuccessful()  # → (3, True)
```
Run with `python -m unittest`, or `-k pattern` to select.
~ assertTrue assertIs assertIsNone assertIn assertAlmostEqual assertRaisesRegex assertCountEqual assertLogs assertWarns assertStartsWith assertHasAttr
| setUpClass, tearDownClass :: once per class
| addCleanup(f) :: runs even if `setUp` fails later
| @skip, @skipIf, @expectedFailure :: control execution
| IsolatedAsyncioTestCase :: `async def` tests
### Mocking
```py
from unittest.mock import Mock, patch
api = Mock()
api.get.return_value = {"ok": True}
api.get("/x")                # → {'ok': True}
api.get.assert_called_once_with("/x")
with patch("time.time", return_value=0):
    import time
    print(time.time())       # → 0
```
## doctest
```py
def double(x):
    """
    >>> double(4)
    8
    """
    return x * 2

import doctest
doctest.testmod().failed     # → 0
```
Examples in docstrings become tests. The third-party **pytest** is the most popular runner: plain `assert`, fixtures and parametrised tests.
## More diagnostic tools
| python -X dev :: extra runtime checks
| faulthandler :: Python traceback on a crash or hang
| tracemalloc :: where memory was allocated
| python -m asyncio ps PID :: list tasks of a live process (3.14)
| profiling.sampling dump PID :: stacks of a live process (3.15)
| sys.excepthook :: handle uncaught exceptions yourself
