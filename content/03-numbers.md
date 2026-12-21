---
num: 3
title: Numbers & Operators
sub: Integers without limits, floats with them, exact decimals, and how expressions are evaluated
color: #1f6652
hero: 0.1 + 0.2 != 0.3
cols: 4
---
## The numeric types
@d_tower
|= Type :: Exact? :: Use for
| int :: yes, any size :: counting, indexing, bit work
| bool :: yes :: truth; a subclass of `int`
| float :: no, 64-bit binary :: measurement, science
| complex :: no :: two floats, real and imaginary
| Decimal :: yes, in base 10 :: money, regulated rounding
| Fraction :: yes :: exact ratios
Mixed arithmetic converts to the wider type: int, then float, then complex. `Decimal` and `float` refuse to mix.
```py
1 + 2.0                      # → 3.0
True + True                  # → 2
from decimal import Decimal
Decimal(1) + 1.0             # ! TypeError
```
## Operator precedence
From tightest to loosest. Operators on one row share a level.
|= Operator :: Meaning
| (x) [x] {x} :: grouping and displays
| x[i] x(a) x.name :: subscript, call, attribute
| await x :: await
| x ** y :: power; groups right to left
| +x -x ~x :: unary
| * @ / // % :: multiply, matrix, divide, floor, remainder
| + - :: add, subtract
| << >> :: shifts
| & :: bitwise and
| ^ :: bitwise exclusive or
| `|` :: bitwise or
| in is < <= > >= != == :: membership, identity, comparison
| not x :: boolean not
| and :: boolean and
| or :: boolean or
| x if c else y :: conditional
| lambda :: lambda
| := :: assignment expression
```py
-2 ** 2                      # → -4
2 ** 3 ** 2                  # → 512
not 1 == 2                   # → True
1 | 2 == 2                   # → False  (| binds tighter: 3 == 2)
```
## Division
```py
7 / 2                        # → 3.5
7 // 2, 7 % 2                # → (3, 1)
-7 // 2, -7 % 2              # → (-4, 1)
divmod(-7, 2)                # → (-4, 1)
import math
math.trunc(-3.5), math.fmod(-7, 2)  # → (-3, -1.0)
1 / 0                        # ! ZeroDivisionError
```
`//` rounds toward negative infinity, and `%` takes the sign of the divisor. Always: `x == (x // y) * y + x % y`.
## Integers have no size limit
```py
2 ** 100                     # → 1267650600228229401496703205376
(255).bit_length(), (255).bit_count()  # → (8, 8)
int("ff", 16), int("0b101", 0)  # → (255, 5)
hex(255), oct(8), bin(5)     # → ('0xff', '0o10', '0b101')
int(3.99), int("  42 ")      # → (3, 42)
(1024).to_bytes(2, "big")    # → b'\x04\x00'
int.from_bytes(b"\x04\x00", "little")  # → 4
pow(3, -1, 7)                # → 5  (inverse mod 7)
pow(2, 1000, 997)            # → 16
```
Converting between `int` and decimal `str` is limited to 4300 digits by default, to block denial-of-service attacks. Change it with `sys.set_int_max_str_digits()`.
## Bitwise work
```py
a, b = 0b1100, 0b1010
bin(a & b), bin(a | b)       # → ('0b1000', '0b1110')
bin(a ^ b), ~a               # → ('0b110', -13)
1 << 4, 256 >> 2             # → (16, 64)
a & -a                       # → 4  (lowest set bit)
a & (a - 1) == 0             # → False  (power of two?)
f"{a:08b}"                   # → '00001100'
```
Integers act as if they had endless sign bits, so `~x == -x - 1`.
## Inside a float
A float is an IEEE 754 double: 53 bits of precision, about 15 to 17 significant digits.
@d_float
```py
import math
0.1 + 0.2                    # → 0.30000000000000004
0.1 + 0.2 == 0.3             # → False
math.isclose(0.1 + 0.2, 0.3)  # → True
sum([0.1] * 10)              # → 1.0
math.fsum([1e16, 1, -1e16])  # → 1.0
(0.1).as_integer_ratio()[0]  # → 3602879701896397
2**53 + 1 == float(2**53 + 1)  # → False
(0.5).hex()                  # → '0x1.0000000000000p-1'
```
`sum()` has used compensated summation for floats since 3.12, so it is more accurate than a plain loop.
### Limits
```py
import math
import sys
sys.float_info.max           # → 1.7976931348623157e+308
sys.float_info.epsilon       # → 2.220446049250313e-16
math.ulp(1.0) == sys.float_info.epsilon  # → True
math.nextafter(1.0, 2.0)     # → 1.0000000000000002
```
## Infinity and NaN
```py
import math
inf, nan = float("inf"), float("nan")
inf > 10**400                # → True
nan == nan                   # → False
math.isnan(nan)              # → True
inf - inf                    # → nan
[nan] == [nan]               # → True  (identity is tried first)
sorted([3, 1, 2])            # → [1, 2, 3]  (NaN breaks sorting)
1e308 * 10                   # → inf
math.isfinite(inf)           # → False
```
## Rounding
`round()` sends exact halves to the nearest even digit. That avoids a bias when many values are rounded.
```py
import math
round(0.5), round(1.5), round(2.5)  # → (0, 2, 2)
round(2.675, 2)              # → 2.67  (stored just below 2.675)
round(1234, -2)              # → 1200
math.floor(-1.5), math.ceil(-1.5)  # → (-2, -1)
```
|= Function :: 2.7 :: -2.7 :: Direction
| math.floor :: 2 :: -3 :: toward negative infinity
| math.ceil :: 3 :: -2 :: toward positive infinity
| math.trunc, int :: 2 :: -2 :: toward zero
| round :: 3 :: -3 :: nearest, ties to even
## Decimal
```py
from decimal import (Decimal as D, getcontext,
                     localcontext, ROUND_HALF_UP)
D("0.1") + D("0.2")          # → Decimal('0.3')
D(0.1) == D("0.1")           # → False  (build from str)
price = D("2.675")
price.quantize(D("0.01"), ROUND_HALF_UP)  # → Decimal('2.68')
getcontext().prec            # → 28
with localcontext(prec=5):
    print(D(1) / D(7))       # 0.14286
D("1.10") + D("2.20")        # → Decimal('3.30')
D("NaN").is_nan()            # → True
```
Rounding modes:
~ ROUND_HALF_EVEN ROUND_HALF_UP ROUND_HALF_DOWN ROUND_UP ROUND_DOWN ROUND_CEILING ROUND_FLOOR ROUND_05UP
## Fraction
```py
import math
from fractions import Fraction as F
F(1, 3) + F(1, 6)            # → Fraction(1, 2)
F("0.125"), F(0.5)           # → (Fraction(1, 8), Fraction(1, 2))
F(math.pi).limit_denominator(1000)  # → Fraction(355, 113)
f"{F(1, 3):.4f}"             # → '0.3333'
```
## Complex
```py
z = 3 + 4j
abs(z), z.real, z.conjugate()  # → (5.0, 3.0, (3-4j))
z * 1j                       # → (-4+3j)
import cmath
cmath.sqrt(-1)               # → 1j
cmath.polar(1j)              # → (1.0, 1.5707963267948966)
```
Complex numbers support `==` but have no order, so `<` raises `TypeError`.
## The math module
| sqrt cbrt pow exp exp2 expm1 :: powers and roots
| log log2 log10 log1p :: logarithms; `log(x, base)`
| sin cos tan asin acos atan atan2 :: trigonometry, in radians
| sinh cosh tanh asinh acosh atanh :: hyperbolic
| degrees radians :: conversions
| hypot dist :: Euclidean length and distance
| prod fsum sumprod fma :: accurate sums and products
| floor ceil trunc modf frexp ldexp :: splitting numbers
| fmod remainder copysign fabs :: C-style helpers
| fmax fmin signbit :: new in 3.15
| isnan isinf isfinite isclose :: tests
| isnormal issubnormal :: new in 3.15
| erf erfc gamma lgamma :: special functions
| pi e tau inf nan :: constants
### math.integer, new in 3.15
Integer-only functions now have their own module (PEP 791). The old names in `math` still work.
```py
from math import integer as mi
mi.gcd(12, 18), mi.lcm(4, 6)  # → (6, 12)
mi.comb(5, 2), mi.perm(5, 2)  # → (10, 20)
mi.isqrt(17), mi.factorial(5)  # → (4, 120)
```
## Comparison and identity
```py
1 == 1.0 == True             # → True
hash(1) == hash(1.0)         # → True
{1: "a", 1.0: "b", True: "c"}  # → {1: 'c'}
3 < "4"                      # ! TypeError
```
Equal numbers hash equally, so they are one dict key. Never compare numbers with `is`.
## Operators as functions
The `operator` module has a function for each operator. They are handy as `key=` or for `reduce`.
```py
from operator import (itemgetter, attrgetter,
                      methodcaller, mul)
from functools import reduce
reduce(mul, [1, 2, 3, 4])    # → 24
rows = [("b", 2), ("a", 1)]
sorted(rows, key=itemgetter(1))  # → [('a', 1), ('b', 2)]
methodcaller("upper")("hi")  # → 'HI'
```
## Random numbers
```py
import random
rng = random.Random(42)      # own generator, repeatable
rng.random()                 # → 0.6394267984578837
1 <= rng.randint(1, 6) <= 6  # → True  (both ends included)
rng.randrange(0, 10, 2) in range(0, 10, 2)  # → True
deck = list("ABCD")
rng.shuffle(deck)            # in place
len(rng.sample(deck, 2))     # → 2  (no repeats)
len(rng.choices(deck, weights=[9, 1, 1, 1], k=5))  # → 5
```
~ uniform gauss normalvariate expovariate triangular betavariate gammavariate lognormvariate paretovariate vonmisesvariate weibullvariate binomialvariate randbytes
For passwords and tokens use `secrets`. `random` is predictable.
```py
import secrets
len(secrets.token_hex(16))   # → 32
secrets.choice("abc") in "abc"  # → True
```
## Statistics
```py
import statistics as st
data = [2, 4, 4, 4, 5, 5, 7, 9]
st.mean(data), st.median(data), st.mode(data)  # → (5, 4.5, 4)
st.pstdev(data)              # → 2.0
st.quantiles(data, n=4)      # → [4.0, 4.5, 6.5]
st.correlation([1, 2, 3], [2, 4, 6])  # → 1.0
fit = st.linear_regression([1, 2, 3], [3, 5, 7])
fit.slope, fit.intercept     # → (2.0, 1.0)
st.NormalDist(100, 15).cdf(130)  # → 0.9772498680518208
```
~ fmean geometric_mean harmonic_mean median_low median_high multimode stdev variance pvariance covariance kde
## Formatting numbers
```py
n, x = 1234567, 0.4567
f"{n:,} {n:_}"               # → '1,234,567 1_234_567'
f"{x:.2f} {x:.1%} {x:.2e}"   # → '0.46 45.7% 4.57e-01'
f"{n:>12,} {n:<12}|"         # → '   1,234,567 1234567     |'
f"{-5:+d} {5:+d} {5:03d}"    # → '-5 +5 005'
f"{255:#x} {255:#010b}"      # → '0xff 0b11111111'
```
## Built-in number functions
| abs(x) :: magnitude
| divmod(a, b) :: quotient and remainder
| pow(b, e, mod) :: fast modular power
| round(x, n) :: round to `n` digits
| sum(xs, start) :: total
| min, max :: smallest, largest; `key=`, `default=`
| int.is_integer() :: also on `float` and `Fraction`
