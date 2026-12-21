---
num: 14
title: The Standard Library
sub: Every public module by theme, with recipes for files, dates, data and the operating system
color: #24505c
hero: import batteries
cols: 4
---
## Text
| string :: constants, templates
| string.templatelib :: t-string types
| re :: regular expressions
| textwrap :: wrap, indent, dedent
| difflib :: compare sequences
| unicodedata :: character properties
| stringprep :: internet string rules
| codecs, encodings :: encoders and decoders
| locale, gettext :: local formats, translation
| readline, rlcompleter :: line editing
## Data types
| collections :: Counter, deque, defaultdict
| collections.abc :: container interfaces
| array :: compact numeric arrays
| heapq, bisect :: heaps, sorted lists
| enum :: enumerations
| dataclasses :: generated classes
| datetime, zoneinfo :: dates, times, zones
| calendar, time :: calendars, clocks
| copy, pprint, reprlib :: copying, printing
| types, weakref :: type objects, weak references
| graphlib :: topological sort
## Numbers
| math, math.integer, cmath :: functions
| numbers :: numeric base classes
| decimal, fractions :: exact arithmetic
| random, secrets :: random, secure random
| statistics :: averages, distributions
## Functional
| itertools :: iterator building blocks
| functools :: caching, partial, dispatch
| operator :: operators as functions
## Files and folders
| pathlib, os.path :: paths
| glob, fnmatch :: wildcards
| shutil :: copy, move, archive
| tempfile :: temporary files
| filecmp, fileinput :: compare, read many
| stat, linecache :: mode bits, single lines
## Storage and compression
| json :: JSON
| csv :: comma-separated tables
| tomllib :: read TOML 1.1
| configparser, plistlib, netrc :: settings files
| sqlite3 :: embedded SQL database
| pickle, copyreg, shelve :: save Python objects
| marshal, dbm :: internal format, key-value store
| struct :: packed binary data
| compression.zstd :: Zstandard (3.14)
| zlib, gzip, bz2, lzma :: other codecs
| zipfile, tarfile :: archives
## Operating system
| os, platform :: system calls, machine details
| io :: streams
| argparse, optparse, getopt :: command lines
| logging :: logs
| getpass :: password prompts
| curses :: text interfaces
| ctypes :: call C libraries
| errno, signal, mmap :: codes, signals, mapped files
| select, selectors :: wait for I/O
| pwd, grp, fcntl, resource :: Unix only
| termios, tty, pty, syslog :: Unix only
| winreg, winsound, msvcrt :: Windows only
## Concurrency
| asyncio :: async I/O
| threading, queue :: threads
| multiprocessing :: processes
| concurrent.futures :: thread and process pools
| concurrent.interpreters :: isolated interpreters
| subprocess :: run programs
| contextvars, sched :: context, scheduling
## Network and internet
| socket, ssl :: connections, TLS
| socketserver :: simple servers
| http.client, http.server :: HTTP
| http.cookies, http.cookiejar :: cookies
| urllib.request, urllib.parse :: fetch, take URLs apart
| urllib.robotparser :: robots.txt
| ftplib, poplib, imaplib, smtplib :: FTP, mail
| email, mailbox, mimetypes :: messages, types
| ipaddress, uuid :: addresses, identifiers
| html, html.parser :: escape, parse
| xml.etree, xml.dom, xml.sax :: XML
| xmlrpc, wsgiref :: RPC, WSGI
| webbrowser :: open a page
| base64, binascii, quopri :: binary as text
## Security
| hashlib :: SHA-2, SHA-3, BLAKE2
| hmac :: signed messages
| secrets :: tokens and passwords
## Development
| typing, annotationlib :: type hints
| unittest, unittest.mock, doctest :: tests
| pdb, bdb :: debugger
| pydoc :: documentation
| venv, ensurepip, zipapp :: packaging
| timeit, trace, tracemalloc :: timing, coverage, memory
| profiling.sampling :: sampling profiler (3.15)
| profiling.tracing, pstats :: tracing profiler (was cProfile)
| faulthandler, traceback :: crash reports
| warnings :: warning control
## Runtime and language
| sys, sys.monitoring :: interpreter state, events
| sysconfig, site :: build settings, startup
| builtins, __main__, __future__ :: special modules
| abc, contextlib, atexit, gc :: classes, with, exit, memory
| inspect, dis :: look inside live code
| ast, symtable, token, tokenize :: source analysis
| keyword, tabnanny, pyclbr :: small source tools
| py_compile, compileall, pickletools :: bytecode, pickles
| code, codeop, cmd, shlex :: build your own shell
| importlib, pkgutil, runpy :: import machinery
| modulefinder, zipimport :: import machinery
## Graphics, sound and fun
| tkinter :: windows and dialogs
| idlelib :: the IDLE editor
| turtle, turtledemo :: drawing for learners
| colorsys, wave :: colours, WAV audio
| this, antigravity :: try importing them
## Paths with pathlib
@d_path
```py
from pathlib import Path

d = Path("demo")
(d / "sub").mkdir(parents=True, exist_ok=True)
f = d / "notes.txt"
f.write_text("one\ntwo\n")   # → 8
f.read_text().splitlines()   # → ['one', 'two']
f.exists(), f.stat().st_size  # → (True, 8)
f.with_suffix(".md").name    # → 'notes.md'
[p.name for p in d.glob("*.txt")]  # → ['notes.txt']
sorted(p.name for p in d.iterdir())  # → ['notes.txt', 'sub']
for root, dirs, files in d.walk():
    pass                     # recursive (3.12)
f.copy(d / "copy.txt").name  # → 'copy.txt'  (3.14)
f.unlink()
```
~ resolve absolute rename replace move rglob touch chmod owner expanduser is_dir is_file is_symlink relative_to match full_match
## Files
```py
with open("log.txt", "w", encoding="utf-8") as f:
    f.write("first\n")       # returns characters written
    print("second", file=f)

with open("log.txt", encoding="utf-8") as f:
    for line in f:           # one line at a time
        print(line.rstrip())
```
|= Mode :: Meaning
| r, w, a, x :: read, replace, append, create new
| + :: read and write
| b, t :: bytes, text (default)
| newline="" :: needed for the csv module
## JSON
```py
import json
s = json.dumps({"b": [1, None], "a": True})
s                            # → '{"b": [1, null], "a": true}'
json.loads(s)["b"]           # → [1, None]
json.dumps("é", ensure_ascii=False)  # → '"é"'
json.loads("[1]", array_hook=tuple)  # → (1,)  (3.15)
json.loads("{bad}")          # ! JSONDecodeError
```
Useful options: `indent=2`, `sort_keys=True`, `default=str`. For files, use `json.dump` and `json.load`.
## CSV
```py
import csv, io
text = "name,age\nAda,36\nBo,41\n"
rows = list(csv.DictReader(io.StringIO(text)))
rows[0]                      # → {'name': 'Ada', 'age': '36'}

out = io.StringIO()
w = csv.writer(out, lineterminator="\n")
w.writerow(["x, y", 1])
out.getvalue()               # → '"x, y",1\n'
```
## Dates and times
```py
from datetime import (date, datetime, timedelta,
                      timezone)
from zoneinfo import ZoneInfo

t = datetime(2026, 12, 19, 15, 30, tzinfo=timezone.utc)
t.isoformat()                # → '2026-12-19T15:30:00+00:00'
t.astimezone(ZoneInfo("Asia/Tokyo")).hour  # → 0
(t + timedelta(days=14)).date()  # → datetime.date(2027, 1, 2)
(date(2026, 12, 25) - t.date()).days  # → 6
datetime.strptime("19/12/26", "%d/%m/%y").year  # → 2026
datetime.fromisoformat("2026-12-19").weekday()  # → 5
f"{t:%a %d %b, %H:%M}"       # → 'Sat 19 Dec, 15:30'
```
| %Y %m %d :: year, month, day
| %H %M %S %f :: hour, minute, second, microsecond
| %a %A %b %B :: day and month names
| %j %U %V %z %Z :: day of year, weeks, zone
Get the current time with `datetime.now(timezone.utc)`. Measure durations with `time.perf_counter()`.
## SQLite
```py
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("create table pets (name, age)")
db.executemany("insert into pets values (?, ?)",
               [("Rex", 3), ("Tom", 7)])
db.commit()
db.execute("select name from pets where age > ?",
           (5,)).fetchall()  # → [('Tom',)]
db.close()
```
Always use `?` placeholders. Never build SQL from strings.
## URLs and HTTP
```py
from urllib.parse import urlsplit, urlencode, parse_qs
u = urlsplit("https://x.org:8080/a?q=1#top")
u.hostname, u.port, u.path   # → ('x.org', 8080, '/a')
parse_qs("q=1&q=2")          # → {'q': ['1', '2']}
urlencode({"q": "a b"})      # → 'q=a+b'
```
```py nx
from urllib.request import urlopen
with urlopen("https://example.org", timeout=10) as r:
    body = r.read().decode()
```
## Hashing and encoding
```py
import hashlib, hmac, base64, uuid
hashlib.sha256(b"hi").hexdigest()[:12]  # → '8f434346648f'
base64.b64encode(b"hi")      # → b'aGk='
hmac.compare_digest("a", "a")  # → True  (constant time)
uuid.uuid4().version, uuid.uuid7().version  # → (4, 7)
```
For stored passwords use `hashlib.scrypt`, not a plain hash.
## Compression
```py
from compression import zstd
import gzip
data = b"spam " * 1000
len(zstd.compress(data)) < 50  # → True
zstd.decompress(zstd.compress(data)) == data  # → True
gzip.decompress(gzip.compress(data)) == data  # → True
```
## System
```py
import os, shutil, sys, tempfile
os.environ.get("NO_SUCH", "default")  # → 'default'
shutil.which("no-such-program") is None  # → True
sys.version_info >= (3, 15)  # → True
with tempfile.TemporaryDirectory() as tmp:
    print(os.path.isdir(tmp))  # → True
os.cpu_count() > 0           # → True
```
| sys.argv :: command-line arguments
| sys.exit(code) :: stop the program
| sys.stdin, sys.stdout :: standard streams
| shutil.copytree, rmtree :: whole folders
| shutil.make_archive :: zip or tar a folder
