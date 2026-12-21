---
num: 4
title: Strings, Bytes & Text
sub: Unicode text, formatting, templates, encodings and regular expressions
color: #6a3d91
hero: f"{name!r:>12}"
cols: 4
---
## What a str is
A `str` is an immutable sequence of Unicode code points. A `bytes` object is an immutable sequence of integers from 0 to 255. Python never converts between them implicitly.
```py
s = "naïve"
len(s), s[0], s[-1], s[1:3]  # → (5, 'n', 'e', 'aï')
s[0] = "N"                   # ! TypeError
"a" + b"b"                   # ! TypeError
"ab" * 3, "ell" in "hello"   # → ('ababab', True)
"apple" < "banana", "Z" < "a"  # → (True, True)
ord("€"), chr(8364)          # → (8364, '€')
```
## Literals and prefixes
| 'x' "x" :: identical; pick the one that avoids escaping
| """x""" :: may span lines; newlines are kept
| r"\d+" :: raw: backslashes stay as typed
| f"{x}" :: formatted string literal (3.6)
| t"{x}" :: template string literal (3.14)
| b"x" :: bytes; ASCII characters and `\x` escapes only
| rb"x" rf"x" rt"x" :: combinations, in any order or case
| "a" "b" :: adjacent literals join at compile time
### Escapes
| \n \t \r \0 :: newline, tab, carriage return, null
| \\ \' \" :: backslash and quotes
| \x41 :: two hex digits
| \u20ac \U0001F40D :: four or eight hex digits
| \N{EURO SIGN} :: character by Unicode name
| \ at line end :: continue without a newline
An unknown escape such as `"\d"` gives a `SyntaxWarning`. Use a raw string.
## Every str method
### Search and test
| find rfind :: index of a substring, or -1
| index rindex :: the same, but raise `ValueError`
| count :: non-overlapping occurrences
| startswith endswith :: also accept a tuple of options
### Change
| replace(old, new, count) :: swap substrings
| removeprefix removesuffix :: drop an exact affix (3.9)
| strip lstrip rstrip :: drop whitespace or a set of characters
| upper lower title capitalize swapcase :: change case
| casefold :: aggressive lowercase for comparing
| translate maketrans :: map or delete characters
| expandtabs encode :: tabs to spaces; text to bytes
### Split and join
| split rsplit splitlines :: to a list
| partition rpartition :: always three parts
| join :: glue an iterable of strings
### Align
| center ljust rjust zfill :: pad to a width
### Classify
~ isalpha isalnum isascii isdecimal isdigit isnumeric isidentifier islower isupper istitle isspace isprintable
### Format
~ format format_map
## Methods in action
```py
"a,b,,c".split(",")          # → ['a', 'b', '', 'c']
"  a  b ".split()            # → ['a', 'b']
"k=v=w".partition("=")       # → ('k', '=', 'v=w')
"-".join(["x", "y"])         # → 'x-y'
"xxhixx".strip("x")          # → 'hi'
"test.py".removesuffix(".py")  # → 'test'
"Straße".casefold()          # → 'strasse'
"42".zfill(5)                # → '00042'
"a.py".endswith((".py", ".pyi"))  # → True
"hello".translate(str.maketrans("el", "ip"))  # → 'hippo'
"½".isnumeric(), "½".isdigit()  # → (True, False)
"one\ntwo\n".splitlines()    # → ['one', 'two']
```
`strip("abc")` removes any of those characters, not the substring.
Build long strings with `"".join(parts)`. Repeated `+=` can take quadratic time.
## f-strings
```py
name, n = "Ada", 3.14159
f"{name} has {len(name)} letters"  # → 'Ada has 3 letters'
f"{n:.2f}"                   # → '3.14'
f"{name!r}"                  # → "'Ada'"
f"{n = :.3f}"                # → 'n = 3.142'
f"{{literal}}"               # → '{literal}'
f"{'nested ' + f'{1 + 1}'}"  # → 'nested 2'
width = 8
f"{name:*^{width}}"          # → '**Ada***'
f"{', '.join(["a", "b"])}"   # → 'a, b'  (same quotes: 3.12)
```
- `!r` applies `repr`, `!s` applies `str`, `!a` applies `ascii`.
- `=` shows the expression and its value, which is ideal for debugging.
- Since 3.12 a field may hold any expression, including comments, newlines and backslashes.
## The format specification
The same mini-language drives f-strings, `format()` and `str.format()`.
@d_formatspec
|= Part :: Values
| align :: `<` left, `>` right, `^` centre, `=` after the sign
| sign :: `+` always, `-` negatives only, space for a gap
| z :: turn negative zero into zero
| # :: alternate form, such as a `0x` prefix
| 0 :: zero padding
| grouping :: `,` or `_`
| .precision :: digits, or a maximum length for text
### Types
| d b o x X c n :: integer: decimal, binary, octal, hex, character, locale
| f F e E g G % n :: float: fixed, exponent, general, percent, locale
| s :: text, the default for `str`
```py
f"{'left':<8}|{'right':>8}|"  # → 'left    |   right|'
f"{1234567.891:,.2f}"        # → '1,234,567.89'
f"{42:#06x} {42:b}"          # → '0x002a 101010'
f"{0.256:.1%} {1e6:g}"       # → '25.6% 1e+06'
f"{'truncate':.5}"           # → 'trunc'
f"{-7:=+5d}"                 # → '-   7'
import datetime as dt
f"{dt.date(2026, 12, 19):%d %b %Y}"  # → '19 Dec 2026'
```
Any class can define its own codes through `__format__(self, spec)`.
## t-strings: templates (3.14)
A t-string has the syntax of an f-string but evaluates to a `Template`, not a `str`. Code can then inspect or escape each value before combining.
```py
from string.templatelib import Interpolation
from html import escape

def safe_html(template):
    out = []
    for part in template:
        if isinstance(part, Interpolation):
            out.append(escape(str(part.value)))
        else:
            out.append(part)
    return "".join(out)

user = "<script>"
t = t"<p>{user}</p>"
t.strings                    # → ('<p>', '</p>')
t.interpolations[0].expression  # → 'user'
safe_html(t)                 # → '<p>&lt;script&gt;</p>'
```
| .strings :: the fixed parts
| .interpolations :: each with `value`, `expression`, `conversion`, `format_spec`
| .values :: just the values
## Other ways to format
```py
"{0} {1} {0}".format("a", "b")  # → 'a b a'
"{x[k]} {y:>4}".format(x={"k": 1}, y=2)  # → '1    2'
"%s is %d, %.1f%%" % ("x", 3, 9.5)  # → 'x is 3, 9.5%'
from string import Template
Template("Hi $who").substitute(who="Bo")  # → 'Hi Bo'
```
Use f-strings by default, `str.format` for patterns stored elsewhere, `%` style for `logging`, and `string.Template` when users supply the pattern.
## Bytes and bytearray
```py
b = b"AB\x00"
list(b), b[0], b[:1]         # → ([65, 66, 0], 65, b'A')
bytes(3), bytes([1, 2])      # → (b'\x00\x00\x00', b'\x01\x02')
bytes.fromhex("de ad"), b"\xde\xad".hex(":")  # → (b'\xde\xad', 'de:ad')
b"%d items" % 3              # → b'3 items'
buf = bytearray(b"abc")      # mutable
buf[0] = 120
buf += b"!"
buf                          # → bytearray(b'xbc!')
buf.take_bytes(2)            # → b'xb'  (no copy, 3.15)
view = memoryview(b"abcdef")[2:4]
bytes(view)                  # → b'cd'  (slice without copying)
```
Binary records use `struct`:
```py
import struct
struct.pack(">HI", 1, 2)     # → b'\x00\x01\x00\x00\x00\x02'
struct.unpack("<h", b"\xff\xff")  # → (-1,)
```
## Encodings
Encode to leave Python, decode to enter it. UTF-8 is the default encoding for files since 3.15.
@d_utf8
```py
"é€".encode()                # → b'\xc3\xa9\xe2\x82\xac'
b"\xc3\xa9".decode("utf-8")  # → 'é'
b"\xff".decode()             # ! UnicodeDecodeError
b"a\xff".decode(errors="ignore")  # → 'a'
"é".encode("ascii", "backslashreplace")  # → b'\\xe9'
"é".encode("ascii", "xmlcharrefreplace")  # → b'&#233;'
```
Error handlers:
~ strict ignore replace backslashreplace xmlcharrefreplace namereplace surrogateescape surrogatepass
## Unicode details
One visible character can be several code points. Normalise before comparing.
```py
import unicodedata as ud
a, b = "é", "e\u0301"
len(a), len(b), a == b       # → (1, 2, False)
ud.normalize("NFC", b) == a  # → True
ud.name("€")                 # → 'EURO SIGN'
ud.category("A"), ud.category("5")  # → ('Lu', 'Nd')
len(list(ud.iter_graphemes(b)))  # → 1  (3.15)
ud.unidata_version           # → '17.0.0'
```
## Regular expressions: syntax
|= Pattern :: Matches
| . :: any character except a newline
| \d \w \s :: digit, word character, whitespace
| \D \W \S :: the opposites
| [abc] [^a-z] :: one character in, or not in, a set
| ^ $ \A \z :: start and end; `\A` and `\z` ignore MULTILINE
| \b \B :: word boundary, and not one
| * + ? {2,5} :: repeat, as much as possible
| *? +? ?? :: repeat, as little as possible
| *+ ++ ?+ :: possessive: never give back (3.11)
| a`|`b :: either side
| (x) (?:x) :: group, with and without capture
| (?P<n>x) (?P=n) \1 :: named group and back-references
| (?=x) (?!x) :: followed by, not followed by
| (?<=x) (?<!x) :: preceded by, not preceded by
| (?>x) :: atomic group (3.11)
| (?i:x) :: flag for one group only
## Regular expressions: use
```py
import re
text = "ann@x.org, bob@y.net"
re.findall(r"(\w+)@(\w+)", text)  # → [('ann', 'x'), ('bob', 'y')]
m = re.search(r"(?P<user>\w+)@", text)
m["user"], m.span()          # → ('ann', (0, 4))
re.sub(r"\w+@", "*@", text)  # → '*@x.org, *@y.net'
re.sub(r"\d+", lambda m: str(int(m[0]) * 2), "a4")  # → 'a8'
re.split(r"[,;]\s*", "a, b;c")  # → ['a', 'b', 'c']
re.fullmatch(r"\d{4}", "2026") is not None  # → True
re.escape("1+1")             # → '1\\+1'
```
| search :: first match anywhere
| prefixmatch :: at the start; clearer name for `match` (3.15)
| fullmatch :: the entire string
| findall, finditer :: every match
| compile :: build a reusable `Pattern`
| I M S X A :: ignore case, multi-line, dot matches all, verbose, ASCII
## Text helpers
```py
import textwrap, string, difflib
textwrap.shorten("the quick brown fox", 14)  # → 'the [...]'
textwrap.dedent("  a\n    b")  # → 'a\n  b'
string.ascii_lowercase[:5], string.digits  # → ('abcde', '0123456789')
difflib.get_close_matches("pyton", ["python", "ruby"])  # → ['python']
```
