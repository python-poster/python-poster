---
num: 5
title: Data Structures
sub: Lists, tuples, dicts, sets, their frozen cousins, and the specialist containers
color: #0f6674
hero: {**a, **b} [::-1]
cols: 4
---
## Choosing a container
|= Type :: Ordered :: Mutable :: Use it for
| list :: yes :: yes :: a sequence that changes
| tuple :: yes :: no :: a fixed record, or a dict key
| dict :: insertion :: yes :: lookup by key
| frozendict :: insertion :: no :: hashable mapping (3.15)
| set :: no :: yes :: uniqueness, fast membership
| frozenset :: no :: no :: a set that can be a key
| deque :: yes :: yes :: queues; fast at both ends
| range :: yes :: no :: arithmetic sequences
| array.array :: yes :: yes :: compact numbers of one type
| str, bytes :: yes :: no :: text, binary data
## Indexing and slicing
@d_slices
```py
s = list("python")
s[0], s[-1]                  # → ('p', 'n')
s[1:4]                       # → ['y', 't', 'h']
s[:2], s[-2:]                # → (['p', 'y'], ['o', 'n'])
s[::2], s[::-1][:3]          # → (['p', 't', 'o'], ['n', 'o', 'h'])
s[10:]                       # → []
s[10]                        # ! IndexError
```
Slice assignment can grow or shrink a list:
```py
a = [0, 1, 2, 3, 4]
a[1:3] = ["x"]
a                            # → [0, 'x', 3, 4]
a[1:1] = [7, 8]              # insert
del a[::2]
a                            # → [7, 'x', 4]
```
A slice of a built-in sequence is a new, shallow copy. `slice(1, 4)` is an object you can name and reuse.
## list methods
| append(x) :: add one item at the end
| extend(it), += :: add every item of an iterable
| insert(i, x) :: put before index `i`; shifts the rest
| pop(i=-1) :: remove and return
| remove(x) :: delete the first equal item
| clear() :: empty it
| index(x), count(x) :: find, tally
| sort(key=, reverse=) :: sort in place, return `None`
| reverse() :: reverse in place
| copy() :: shallow copy, same as `a[:]`
```py
a = [3, 1, 2]
a.sort()                     # returns None
a, sorted("cab")             # → ([1, 2, 3], ['a', 'b', 'c'])
a.append([4]); a             # → [1, 2, 3, [4]]
a.extend([5]); a             # → [1, 2, 3, [4], 5]
```
## Sorting
Sorting is stable: equal items keep their order. `key` is called once per item.
```py
words = ["bb", "A", "ccc", "a"]
sorted(words, key=len)       # → ['A', 'a', 'bb', 'ccc']
sorted(words, key=str.lower)  # → ['A', 'a', 'bb', 'ccc']
sorted(words, key=lambda w: (-len(w), w))  # → ['ccc', 'bb', 'A', 'a']

from operator import itemgetter
rows = [("x", 3), ("y", 1)]
sorted(rows, key=itemgetter(1))  # → [('y', 1), ('x', 3)]
max(rows, key=itemgetter(1))  # → ('x', 3)
sorted([1, "a"])             # ! TypeError
```
To sort by several keys in different directions, sort repeatedly, starting with the least important key.
## tuple
```py
t = 1, 2                     # the comma makes it
one = (1,)
t + one, t * 2               # → ((1, 2, 1), (1, 2, 1, 2))
t[0] = 9                     # ! TypeError
t.count(1), t.index(2)       # → (1, 1)
(1, 2) < (1, 3) < (2,)       # → True
hash((1, [2]))               # ! TypeError
```
Immutability is shallow: a list inside a tuple can still change.
### Named tuples
```py
from typing import NamedTuple

class Point(NamedTuple):
    x: int
    y: int = 0

p = Point(3)
p, p.x, p[1]                 # → (Point(x=3, y=0), 3, 0)
p._replace(y=5)              # → Point(x=3, y=5)
p._asdict()                  # → {'x': 3, 'y': 0}
```
## dict
```py
d = {"a": 1, "b": 2}
dict(a=1), dict([("k", 2)])  # → ({'a': 1}, {'k': 2})
d["c"] = 3                   # insert or overwrite
d["zz"]                      # ! KeyError
d.get("zz", 0), "a" in d     # → (0, True)
d.pop("c"), d.pop("zz", None)  # → (3, None)
d | {"b": 9}                 # → {'a': 1, 'b': 9}
d.setdefault("list", []).append(1)
d                            # → {'a': 1, 'b': 2, 'list': [1]}
del d["list"]
list(d), list(d.values())    # → (['a', 'b'], [1, 2])
{v: k for k, v in d.items()}  # → {1: 'a', 2: 'b'}
min(d, key=d.get)            # → 'a'
```
| get(k, default) :: look up without an error
| setdefault(k, v) :: get, inserting `v` if missing
| update(m), `|=` :: merge in place
| pop(k), popitem() :: remove by key, or the last pair
| keys() values() items() :: live views, not copies
| dict.fromkeys(it, v) :: every key shares one `v`
- Dicts preserve insertion order, guaranteed since 3.7.
- Keys must be hashable. Key views support set operators: `d.keys() & e.keys()`.
## frozendict (3.15)
An immutable, insertion-ordered mapping. It is hashable when all its values are.
```py
cfg = frozendict(host="a", port=80)
cfg["port"]                  # → 80
cfg["port"] = 81             # ! TypeError
cfg | {"port": 81}           # → frozendict({'host': 'a', 'port': 81})
cfg == {"port": 80, "host": "a"}  # → True
cache = {cfg: "works as a key"}
isinstance(cfg, dict)        # → False
```
It is not a `dict` subclass. Test for `collections.abc.Mapping` to accept both.
## set and frozenset
@d_sets
```py
a, b = {1, 2, 3}, {3, 4}
a | b, a & b                 # → ({1, 2, 3, 4}, {3})
a - b, a ^ b                 # → ({1, 2}, {1, 2, 4})
{1, 2} <= a, a.isdisjoint({9})  # → (True, True)
a.add(5); a.discard(99)      # discard never raises
a.remove(99)                 # ! KeyError
len(set("mississippi"))      # → 4
list(dict.fromkeys("mississippi"))  # → ['m', 'i', 's', 'p']
{frozenset({1, 2}): "ok"}[frozenset({2, 1})]  # → 'ok'
type({}), type(set())        # → (<class 'dict'>, <class 'set'>)
```
Operators need sets on both sides. The methods `union`, `intersection`, `difference` and `symmetric_difference` accept any iterable.
## Cost of common operations
Average case, for `n` items.
|= Operation :: list :: deque :: dict, set
| x in c :: O(n) :: O(n) :: O(1)
| c[i] or c[k] :: O(1) :: O(n) in the middle :: O(1)
| add at the end :: O(1) :: O(1) :: O(1)
| add at the front :: O(n) :: O(1) :: not applicable
| pop at the end :: O(1) :: O(1) :: O(1)
| delete in the middle :: O(n) :: O(n) :: O(1)
| iterate, copy :: O(n) :: O(n) :: O(n)
| sort :: O(n log n) :: not available :: `sorted()` gives a list
## collections
```py
from collections import (Counter, defaultdict, deque,
                         ChainMap, OrderedDict)
c = Counter("abracadabra")
c.most_common(2)             # → [('a', 5), ('b', 2)]
c["z"], c.total()            # → (0, 11)
Counter(a=3) - Counter(a=1)  # → Counter({'a': 2})

groups = defaultdict(list)
for w in ["hi", "yo", "hey"]:
    groups[w[0]].append(w)
dict(groups)                 # → {'h': ['hi', 'hey'], 'y': ['yo']}

q = deque([1, 2, 3], maxlen=3)
q.append(4); q               # → deque([2, 3, 4], maxlen=3)
q.appendleft(1); q.rotate(1); q  # → deque([3, 1, 2], maxlen=3)
q.popleft()                  # → 3

cm = ChainMap({"a": 1}, {"a": 0, "b": 2})
cm["a"], cm["b"]             # → (1, 2)
```
| OrderedDict :: a dict with `move_to_end`; order matters in `==`
| UserDict UserList UserString :: safe bases for your own containers
## heapq and bisect
```py
import heapq, bisect
h = [5, 1, 4]
heapq.heapify(h)             # smallest is always h[0]
heapq.heappush(h, 0)
heapq.heappop(h), h[0]       # → (0, 1)
heapq.nlargest(2, [3, 9, 5])  # → [9, 5]
list(heapq.merge([1, 4], [2, 3]))  # → [1, 2, 3, 4]

a = [10, 20, 30]
bisect.bisect_left(a, 20), bisect.bisect(a, 20)  # → (1, 2)
bisect.insort(a, 25); a      # → [10, 20, 25, 30]
"FDCBA"[bisect.bisect([60, 70, 80, 90], 85)]  # → 'B'
```
Max-heap functions such as `heappush_max` arrived in 3.14.
## Copying
```py
import copy
a = [[0], 1]
b, c = a.copy(), copy.deepcopy(a)
a[0].append(9)
b, c                         # → ([[0, 9], 1], [[0], 1])
grid = [[0] * 2] * 2         # both rows are one list!
grid[0][0] = 1
grid                         # → [[1, 0], [1, 0]]
[[0] * 2 for _ in range(2)]  # → [[0, 0], [0, 0]]
```
`copy.replace(obj, field=new)` copies dataclasses, named tuples, dates and more with changes (3.13).
## Abstract base classes
`collections.abc` names the protocols. Subclass one, write the abstract methods, and the rest comes free.
|= ABC :: You write :: You get
| Iterable :: `__iter__` :: `for`
| Collection :: `__contains__ __iter__ __len__` :: `in`, `len`
| Sequence :: `__getitem__ __len__` :: `index`, `count`, iteration
| Mapping :: `__getitem__ __iter__ __len__` :: `get`, `items`, `==`
| Set :: `__contains__ __iter__ __len__` :: all the operators
| MutableMapping :: adds `__setitem__ __delitem__` :: `pop`, `update`
~ Hashable Sized Callable Iterator Generator Reversible MutableSequence MutableSet KeysView ItemsView ValuesView Buffer
## Compact and other containers
| array.array("d") :: packed C values, such as doubles
| memoryview :: a window onto another object's buffer
| types.MappingProxyType :: read-only view of a dict
| types.SimpleNamespace :: attributes on demand
| weakref.WeakValueDictionary :: entries vanish with their values
| queue.Queue :: thread-safe FIFO
| graphlib.TopologicalSorter :: order a dependency graph
| enum.Enum :: a fixed set of named constants
| dataclasses.dataclass :: records with behaviour
