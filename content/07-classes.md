---
num: 7
title: Classes & Objects
sub: Attributes, inheritance, properties, dataclasses, enums and abstract types
color: #2c4a9a
hero: class Dog(Animal):
cols: 4
---
## Anatomy of a class
```py
class Account:
    """A bank account."""
    bank = "PyBank"          # class attribute, shared

    def __init__(self, owner, balance=0):
        self.owner = owner   # instance attributes
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount
        return self          # allows chaining

    def __repr__(self):
        return f"Account({self.owner!r}, {self.balance})"

a = Account("Ada")
a.deposit(50).deposit(25)    # → Account('Ada', 75)
a.bank, Account.bank         # → ('PyBank', 'PyBank')
vars(a)                      # → {'owner': 'Ada', 'balance': 75}
```
- `self` is the instance. `a.deposit(5)` means `Account.deposit(a, 5)`.
- `__init__` initialises an object that `__new__` has already created.
- The class body is ordinary code that runs once, at definition.
## Class or instance attribute?
@d_attrs
```py
class Bag:
    limit = 10
    shared = []              # one list for all bags

a, b = Bag(), Bag()
a.limit = 99                 # new instance attribute
a.limit, b.limit             # → (99, 10)
a.shared.append("oops")
b.shared                     # → ['oops']
```
Create mutable attributes in `__init__`, so each instance gets its own.
## Three kinds of method
```py
import datetime as dt

class Person:
    def __init__(self, name, born):
        self.name, self.born = name, born

    def age_in(self, year):      # gets the instance
        return year - self.born

    @classmethod
    def from_age(cls, name, age, year):  # gets the class
        return cls(name, year - age)

    @staticmethod
    def is_adult(age):           # gets neither
        return age >= 18

p = Person.from_age("Bo", 30, 2026)
p.born, p.age_in(2030)       # → (1996, 34)
Person.is_adult(17)          # → False
```
Class methods make good alternative constructors, because subclasses inherit them correctly.
## Inheritance and super()
```py
class Animal:
    def __init__(self, name):
        self.name = name
    def speak(self):
        return f"{self.name} makes a sound"

class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)
        self.breed = breed
    def speak(self):
        return super().speak() + ": woof"

d = Dog("Rex", "lab")
d.speak()                    # → 'Rex makes a sound: woof'
isinstance(d, Animal), issubclass(Dog, Animal)  # → (True, True)
type(d) is Animal            # → False
```
Every class derives from `object`. All methods can be overridden.
## Multiple inheritance and the MRO
The method resolution order (MRO) is the order in which Python searches classes. The C3 algorithm puts each class before its parents and keeps the order of the bases.
@d_mro
```py
class A:
    def who(self): return ["A"]
class B(A):
    def who(self): return ["B"] + super().who()
class C(A):
    def who(self): return ["C"] + super().who()
class D(B, C):
    def who(self): return ["D"] + super().who()

D().who()                    # → ['D', 'B', 'C', 'A']
[k.__name__ for k in D.__mro__]  # → ['D', 'B', 'C', 'A', 'object']
```
`super()` means "next in the MRO", not "my parent". For cooperative classes, call it everywhere and pass extra `**kwargs` along.
### Mixins
A mixin adds one ability and is not used alone. List it before the main base:
```py
import json
class JsonMixin:
    def to_json(self):
        return json.dumps(vars(self))

class Point(JsonMixin):
    def __init__(self, x, y):
        self.x, self.y = x, y

Point(1, 2).to_json()        # → '{"x": 1, "y": 2}'
```
## Properties
Start with a plain attribute. Change it to a property later without touching callers.
```py
class Celsius:
    def __init__(self, deg):
        self.deg = deg       # goes through the setter

    @property
    def deg(self):
        return self._deg

    @deg.setter
    def deg(self, value):
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._deg = value

    @property
    def fahrenheit(self):    # read-only
        return self._deg * 9 / 5 + 32

t = Celsius(100)
t.fahrenheit                 # → 212.0
t.deg = -300                 # ! ValueError
t.fahrenheit = 1             # ! AttributeError
```
## Privacy by convention
| name :: public
| _name :: internal; please do not touch
| __name :: mangled to `_Class__name` to avoid clashes in subclasses
```py
class Safe:
    def __init__(self):
        self.__code = 42

Safe()._Safe__code           # → 42
Safe().__code                # ! AttributeError
```
## Dataclasses
Write the fields, get `__init__`, `__repr__`, `__eq__` and `__match_args__`.
```py
from dataclasses import (dataclass, field, replace,
                         asdict, KW_ONLY)

@dataclass(order=True)
class Item:
    name: str
    price: float = 0.0
    tags: list[str] = field(default_factory=list)
    _: KW_ONLY
    sku: str = field(default="", repr=False)

    def __post_init__(self):
        if self.price < 0:
            raise ValueError("negative price")

i = Item("pen", 1.5)
i                            # → Item(name='pen', price=1.5, tags=[])
i == Item("pen", 1.5)        # → True
replace(i, price=2).price    # → 2
Item("a") < Item("b")        # → True
Item("x", -1)                # ! ValueError
```
### Decorator options
| frozen=True :: read-only fields; hashable along with `eq`
| order=True :: adds `<`, `<=`, `>` and `>=`
| slots=True :: adds `__slots__` (3.10)
| kw_only=True :: every field is keyword-only (3.10)
| eq=False, repr=False :: skip generating those methods
### field() options
~ default default_factory init repr compare hash kw_only metadata doc
A bare mutable default such as `tags: list = []` raises `ValueError`.
## Enums
```py
from enum import Enum, StrEnum, Flag, auto

class Color(Enum):
    RED = 1
    GREEN = 2
    CRIMSON = 1              # alias of RED

Color(2), Color["RED"].name  # → (<Color.GREEN: 2>, 'RED')
Color.CRIMSON is Color.RED   # → True
[c.name for c in Color]      # → ['RED', 'GREEN']
Color.RED = 5                # ! AttributeError

class Level(StrEnum):
    LOW = auto()
Level.LOW == "low"           # → True

class Perm(Flag):
    R = auto(); W = auto(); X = auto()
rw = Perm.R | Perm.W
Perm.W in rw, rw.value       # → (True, 3)
```
| IntEnum, IntFlag :: members that are also integers
| @unique, @verify(...) :: reject aliases or gaps
| _missing_(cls, value) :: hook for unknown values
| member(), nonmember() :: force, or prevent, membership
## Abstract base classes
```py
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self): ...
    def describe(self):
        return f"{type(self).__name__}: {self.area()}"

class Square(Shape):
    def __init__(self, s): self.s = s
    def area(self): return self.s ** 2

Square(3).describe()         # → 'Square: 9'
Shape()                      # ! TypeError
```
`Shape.register(Other)` makes an unrelated class count as a subclass.
## Duck typing and protocols
Code should ask what an object can do, not what it is. A `Protocol` states that for type checkers; no inheritance is needed.
```py
from typing import Protocol, runtime_checkable

@runtime_checkable
class Closes(Protocol):
    def close(self) -> None: ...

class Door:
    def close(self): pass

isinstance(Door(), Closes)   # → True
```
## Slots
`__slots__` replaces the per-instance dict with fixed fields. That saves memory and catches typos.
```py
class P:
    __slots__ = ("x", "y")

p = P()
p.x = 1
p.z = 2                      # ! AttributeError
hasattr(p, "__dict__")       # → False
```
Every class in the hierarchy needs `__slots__`, or a dict returns.
## Dynamic attributes
```py
class Box: pass
b = Box()
setattr(b, "size", 3)
getattr(b, "size"), getattr(b, "no", 0)  # → (3, 0)
hasattr(b, "size")           # → True
delattr(b, "size")
Pt = type("Pt", (), {"dim": 2})  # a class made by a call
Pt().dim                     # → 2
```
## Identity, equality, hashing
- By default `==` means `is`, and the hash comes from the identity.
- If you define `__eq__`, `__hash__` becomes `None`. Define both, from the same immutable fields.
- Equal objects must have equal hashes, and a hash must never change while the object is a key.
## Design hints
- Prefer composition: give an object another object rather than inheriting from it.
- Use a function when there is no state, and a dataclass when there is mostly state.
- Keep `__init__` simple; put parsing and I/O in class methods.
- Return `NotImplemented`, do not raise it, from binary operators you cannot handle.
