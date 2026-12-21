---
num: 8
title: The Data Model
sub: Special methods, descriptors and metaclasses: how your objects plug into the language
color: #7a2360
hero: __getattr__(self, name)
cols: 4
---
## How special methods work
Operators, built-ins and statements call methods with reserved names. Define those methods and your class takes part in the syntax.
- `len(x)` runs `type(x).__len__(x)`. The lookup uses the **class**, not the instance.
- Never invent new `__dunder__` names. They are reserved for Python.
- Call the operator or built-in, not the method: `len(x)`, not `x.__len__()`.
```py
class Vector:
    def __init__(self, *xs): self.xs = xs
    def __repr__(self): return f"Vector{self.xs}"
    def __len__(self): return len(self.xs)
    def __getitem__(self, i): return self.xs[i]
    def __eq__(self, o):
        if not isinstance(o, Vector):
            return NotImplemented
        return self.xs == o.xs
    def __hash__(self): return hash(self.xs)
    def __add__(self, o):
        return Vector(*(a + b for a, b in zip(self, o)))
    def __mul__(self, k):
        if not isinstance(k, (int, float)):
            return NotImplemented
        return Vector(*(a * k for a in self))
    __rmul__ = __mul__
    def __matmul__(self, o):
        return sum(a * b for a, b in zip(self, o))
    def __bool__(self): return any(self.xs)

v, w = Vector(1, 2), Vector(3, 4)
v + w, 2 * v, v @ w          # → (Vector(4, 6), Vector(2, 4), 11)
list(v), 2 in v, bool(Vector(0))  # → ([1, 2], True, False)
v == Vector(1, 2), v == "no"  # → (True, False)
v * "x"                      # ! TypeError
```
## Life of an object
@d_lifecycle
| __new__(cls, ...) :: create and return the instance
| __init__(self, ...) :: initialise it; must return `None`
| __del__(self) :: finaliser; timing is not guaranteed
Override `__new__` mainly for immutable types:
```py
class Upper(str):
    def __new__(cls, s):
        return super().__new__(cls, s.upper())

Upper("hi") + "!"            # → 'HI!'
```
## Text and conversion
|= Method :: Called by
| __repr__ :: `repr(x)`, the REPL, `!r`, containers
| __str__ :: `str(x)`, `print`; falls back to `__repr__`
| __format__(spec) :: `format(x, spec)` and f-strings
| __bytes__ :: `bytes(x)`
| __bool__ :: `bool(x)`, `if x`; falls back to `__len__`
| __int__ __float__ __complex__ :: numeric conversion
| __index__ :: use as an exact integer: slices, `hex(x)`
| __fspath__ :: `open(x)`, `os.fspath(x)`
## Comparison and hashing
| __eq__ __ne__ :: `==` and `!=`
| __lt__ __le__ __gt__ __ge__ :: `<` `<=` `>` `>=`
| __hash__ :: `hash(x)`, dict keys, set members
- Returning `NotImplemented` makes Python try the reflected method of the other operand.
- `functools.total_ordering` derives the rest from `__eq__` and one ordering method.
## Arithmetic operators
Each has a reflected form (`__radd__`) tried when the left operand gives up, and an in-place form (`__iadd__`) for `+=`.
|= Operator :: Method :: Operator :: Method
| + :: `__add__` :: & :: `__and__`
| - :: `__sub__` :: `|` :: `__or__`
| * :: `__mul__` :: ^ :: `__xor__`
| / :: `__truediv__` :: << :: `__lshift__`
| // :: `__floordiv__` :: >> :: `__rshift__`
| % :: `__mod__` :: ~x :: `__invert__`
| ** :: `__pow__` :: -x :: `__neg__`
| @ :: `__matmul__` :: +x :: `__pos__`
| divmod :: `__divmod__` :: abs :: `__abs__`
| round :: `__round__` :: math.trunc :: `__trunc__`
| math.floor :: `__floor__` :: math.ceil :: `__ceil__`
### Which side goes first?
@d_binop
If the right operand's type is a subclass that overrides the reflected method, it is tried first.
## Containers and iteration
| __len__ :: `len(x)`
| __length_hint__ :: estimate used to preallocate
| __getitem__(k) :: `x[k]`, and `x[a:b]` with a `slice`
| __setitem__(k, v) :: `x[k] = v`
| __delitem__(k) :: `del x[k]`
| __missing__(k) :: dict subclasses: key not found
| __contains__(v) :: `v in x`; falls back to iteration
| __iter__, __next__ :: `for`, unpacking, `iter`, `next`
| __reversed__ :: `reversed(x)`
```py
class Grid:
    def __getitem__(self, key):
        return key

Grid()[1, 2:3]               # → (1, slice(2, 3, None))

class Default(dict):
    def __missing__(self, key):
        return f"<{key}>"

Default(a=1)["b"]            # → '<b>'
```
## Callables and context managers
| __call__(...) :: `x(...)`
| __enter__() :: start of `with`; its result goes to `as`
| __exit__(type, exc, tb) :: end of `with`; a true result hides the error
| __await__ :: `await x`
| __aiter__, __anext__ :: `async for`
| __aenter__, __aexit__ :: `async with`
```py
class Multiplier:
    def __init__(self, k): self.k = k
    def __call__(self, x): return self.k * x

double = Multiplier(2)
double(21), callable(double)  # → (42, True)
```
## Attribute access
@d_attrlookup
| __getattribute__(n) :: every access; override with great care
| __getattr__(n) :: only after normal lookup has failed
| __setattr__(n, v) :: every assignment
| __delattr__(n) :: `del x.n`
| __dir__() :: `dir(x)`
```py
class Proxy:
    def __init__(self, target):
        self._target = target
    def __getattr__(self, name):
        return getattr(self._target, name)

Proxy([3, 1]).count(3)       # → 1

class Frozen:
    def __setattr__(self, name, value):
        raise AttributeError("read-only")

Frozen().x = 1               # ! AttributeError
```
A module may define `__getattr__(name)` and `__dir__()` as plain functions (3.7).
## Descriptors
An object stored on a class that defines `__get__`, `__set__` or `__delete__` controls access to that attribute. Functions, `property`, `classmethod` and `__slots__` all work this way.
```py
class Positive:
    def __set_name__(self, owner, name):
        self.slot = "_" + name
    def __get__(self, obj, owner=None):
        if obj is None:
            return self
        return getattr(obj, self.slot)
    def __set__(self, obj, value):
        if value <= 0:
            raise ValueError(f"{self.slot[1:]} must be > 0")
        setattr(obj, self.slot, value)

class Order:
    qty = Positive()
    price = Positive()
    def __init__(self, qty, price):
        self.qty, self.price = qty, price

Order(2, 9).qty              # → 2
Order(0, 9)                  # ! ValueError
```
|= Kind :: Defines :: Priority
| data :: `__set__` or `__delete__` :: beats the instance dict
| non-data :: only `__get__` :: the instance dict beats it
### How methods bind
```py
class A:
    def f(self): return self

a = A()
A.__dict__["f"].__get__(a)() is a  # → True
a.f.__self__ is a, a.f.__func__ is A.f  # → (True, True)
```
## Customising class creation
Usually `__init_subclass__` is enough, and no metaclass is needed.
```py
class Plugin:
    registry = {}
    def __init_subclass__(cls, /, key, **kw):
        super().__init_subclass__(**kw)
        Plugin.registry[key] = cls

class Csv(Plugin, key="csv"): pass
class Json(Plugin, key="json"): pass

list(Plugin.registry)        # → ['csv', 'json']
```
| __init_subclass__(cls, **kw) :: runs for each new subclass
| __set_name__(self, owner, name) :: tells a descriptor its name
| __class_getitem__(cls, item) :: `Cls[item]`
| __mro_entries__(bases) :: lets a non-class appear as a base
## Metaclasses
A class is an object too, and its type is a metaclass. The default is `type`.
@d_metaclass
```py
class Meta(type):
    def __new__(mcls, name, bases, ns, **kw):
        ns["tag"] = name.lower()
        return super().__new__(mcls, name, bases, ns)
    def __len__(cls):
        return len(cls.__name__)

class Widget(metaclass=Meta):
    pass

Widget.tag, len(Widget)      # → ('widget', 6)
type(Widget) is Meta, type(Meta) is type  # → (True, True)
```
Steps for a `class` statement:
- Work out the metaclass from `metaclass=` and the bases.
- `Meta.__prepare__` returns the namespace mapping.
- The class body runs in that namespace.
- `Meta(name, bases, namespace)` builds the class.
- `__set_name__` runs on each attribute, then `__init_subclass__` on the parent.
- Decorators are applied, and the name is bound.
## Pattern matching, copying, pickling
| __match_args__ :: names for positional class patterns
| __copy__, __deepcopy__(memo) :: `copy.copy`, `copy.deepcopy`
| __replace__(**changes) :: `copy.replace` (3.13)
| __getstate__, __setstate__ :: what `pickle` saves and restores
| __reduce_ex__(protocol) :: full control of pickling
| __buffer__, __release_buffer__ :: buffer protocol (3.12)
| __instancecheck__, __subclasscheck__ :: on a metaclass, for `isinstance`
| __sizeof__ :: `sys.getsizeof`
## Attributes Python sets for you
| obj.__class__ :: its type
| obj.__dict__ :: its writable attributes
| cls.__name__, __qualname__ :: short and dotted names
| cls.__module__ :: where it was defined
| cls.__bases__, __mro__ :: parents and search order
| cls.__subclasses__() :: direct subclasses still alive
| cls.__type_params__ :: from `class C[T]` (3.12)
| cls.__static_attributes__ :: names set through `self` (3.13)
| cls.__firstlineno__ :: line where it starts (3.13)
| f.__code__, __closure__ :: bytecode and captured cells
| f.__defaults__, __kwdefaults__ :: default values
| f.__annotate__ :: lazy annotations function (3.14)
| f.__wrapped__ :: set by `functools.wraps`
