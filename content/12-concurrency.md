---
num: 12
title: Concurrency & Parallelism
sub: asyncio, threads, processes, subinterpreters and the free-threaded build
color: #5b3fa8
hero: async with TaskGroup() as tg:
cols: 4
shared: yes
---
## Which tool?
@d_concurrency
|= Approach :: Best for :: Parallel CPU?
| asyncio :: thousands of waiting connections :: no
| threads :: blocking I/O; a few dozen jobs :: only on free-threaded builds
| processes :: heavy pure-Python computation :: yes
| interpreters :: the same, in one process (3.14) :: yes
| one thread :: everything else; start here :: no
**Concurrency** is dealing with many things at once. **Parallelism** is doing many things at once.
## Coroutines
`async def` creates a coroutine function. Calling it only makes a coroutine object; it runs when awaited or scheduled.
```py
import asyncio

async def fetch(name, delay):
    await asyncio.sleep(delay)   # others run meanwhile
    return f"{name} done"

async def main():
    one = await fetch("a", 0)
    return one

asyncio.run(main())          # → 'a done'
```
- Later examples on this poster reuse these imports and `fetch`.
- `await` is allowed only inside `async def`. `python -m asyncio` gives a REPL where it works everywhere.
- Control switches only at an `await` that really waits. Between awaits your code has the loop to itself.
- A blocking call such as `time.sleep` freezes **every** task.
## Running tasks together
`TaskGroup` (3.11) waits for all its tasks. If one fails, the rest are cancelled and the errors arrive as an `ExceptionGroup`.
```py
async def main():
    async with asyncio.TaskGroup() as tg:
        a = tg.create_task(fetch("a", 0.02))
        b = tg.create_task(fetch("b", 0.01))
    return a.result(), b.result()

asyncio.run(main())          # → ('a done', 'b done')
```
@d_eventloop
| tg.cancel() :: stop the group early, without an error (3.15)
| asyncio.gather(*aws) :: results in order; older, weaker on errors
| asyncio.as_completed(aws) :: handle each as it finishes
| asyncio.wait(tasks) :: low-level; returns done and pending
| asyncio.create_task(c) :: start now; **keep a reference**
## Timeouts and cancellation
```py
async def main():
    try:
        async with asyncio.timeout(0.01):
            await asyncio.sleep(10)
    except TimeoutError:
        return "too slow"

asyncio.run(main())          # → 'too slow'
```
- `task.cancel()` raises `CancelledError` at the task's next `await`.
- Clean up in `finally`, then let `CancelledError` continue.
- `asyncio.shield(aw)` protects an operation from outside cancellation.
## Limits, queues and workers
```py
async def main():
    q = asyncio.Queue()
    out = []
    async def worker():
        try:
            while True:
                out.append(await q.get() * 10)
        except asyncio.QueueShutDown:
            pass

    async with asyncio.TaskGroup() as tg:
        for _ in range(2):
            tg.create_task(worker())
        for n in range(4):
            await q.put(n)
        q.shutdown()         # finish, then stop (3.13)
    return sorted(out)

asyncio.run(main())          # → [0, 10, 20, 30]
```
Limit concurrency with a semaphore:
```py nx
limit = asyncio.Semaphore(10)
async def polite(url):
    async with limit:        # at most 10 at a time
        return await download(url)
```
~ Lock Event Condition Semaphore BoundedSemaphore Barrier Queue PriorityQueue LifoQueue
## Blocking code from asyncio
```py
import time
def blocking():
    time.sleep(0.01)
    return "ok"

async def main():
    return await asyncio.to_thread(blocking)

asyncio.run(main())          # → 'ok'
```
| loop.run_in_executor(pool, f) :: use a process pool for CPU work
| run_coroutine_threadsafe(c, loop) :: call in from another thread
| asyncio.Runner :: several runs on one loop (3.11)
## Streams and subprocesses
```py nx
reader, writer = await asyncio.open_connection(host, 80)
writer.write(b"GET / HTTP/1.0\r\n\r\n")
await writer.drain()
status = await reader.readline()
writer.close()
await writer.wait_closed()

proc = await asyncio.create_subprocess_exec(
    "git", "status", stdout=asyncio.subprocess.PIPE)
out, _ = await proc.communicate()
```
HTTP clients and servers come from third-party packages such as httpx and aiohttp.
## Inspecting live tasks (3.14)
| python -m asyncio ps PID :: table of every task
| python -m asyncio pstree PID :: tree of who awaits whom
| asyncio.print_call_graph() :: the same, from inside
| PYTHONASYNCIODEBUG=1 :: report slow callbacks and lost coroutines
## Threads
```py
from concurrent.futures import (ThreadPoolExecutor,
                                as_completed)
def job(n):
    time.sleep(0.01)
    return n * n

with ThreadPoolExecutor(max_workers=4) as pool:
    print(list(pool.map(job, range(4))))  # results in order
    futures = {pool.submit(job, n): n for n in (2, 3)}
    done = {futures[f]: f.result()
            for f in as_completed(futures)}
done == {2: 4, 3: 9}         # → True
```
### The threading module
```py
import threading
total, lock = 0, threading.Lock()

def add():
    global total
    for _ in range(1000):
        with lock:           # += is not atomic
            total += 1

ts = [threading.Thread(target=add) for _ in range(4)]
for t in ts: t.start()
for t in ts: t.join()
total                        # → 4000
```
| Lock, RLock :: one holder; `RLock` can be re-entered
| Event :: one thread signals many
| Condition :: wait until a state changes
| Semaphore(n) :: at most `n` holders
| Barrier(n) :: wait until `n` threads arrive
| local() :: separate data for each thread
| Timer(s, f) :: run `f` later
| Thread(daemon=True) :: do not keep the program alive
| queue.Queue :: the safest way to share work
Avoid deadlock by always taking locks in the same order.
## The GIL
In the standard build, the global interpreter lock lets one thread run Python bytecode at a time. Threads give it up while waiting for I/O, and many C extensions release it while computing.
@d_gil
The GIL protects the interpreter, not your data. `x += 1` can still lose updates.
## Free-threaded Python
A separate build, `python3.15t`, runs without the GIL, so threads use every core.
| 3.13 :: experimental (PEP 703)
| 3.14 :: officially supported, still optional (PEP 779)
| 3.15 :: one stable ABI, `abi3t`, for extensions (PEP 803)
```py
import sys, sysconfig
bool(sysconfig.get_config_var("Py_GIL_DISABLED"))  # → False
sys._is_gil_enabled()        # → True
```
- Single-threaded code runs somewhat slower: about 5 to 10% in 3.14.
- Importing an extension that does not declare support turns the GIL back on, with a warning.
- Built-in types lock themselves internally, but compound steps still need your own locks.
## Processes
Each process has its own interpreter and memory. Arguments and results are pickled.
```py nx
from concurrent.futures import ProcessPoolExecutor

def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n**.5) + 1))

if __name__ == "__main__":       # required
    with ProcessPoolExecutor() as pool:
        nums = range(10**6, 10**6 + 100)
        print(sum(pool.map(is_prime, nums, chunksize=10)))
```
|= Start method :: Behaviour
| spawn :: fresh interpreter; default on Windows and macOS
| forkserver :: forks from a clean helper; default on Linux since 3.14
| fork :: copies the parent; unsafe with threads
~ Process Pool Queue Pipe Manager Value Array Lock Event shared_memory
## Subinterpreters (3.14)
Isolated interpreters inside one process, each with its own GIL. They start faster than processes and share little.
```py
from concurrent import interpreters

interp = interpreters.create()
interp.exec("x = 6 * 7")     # runs in isolation
interp.call(pow, 2, 10)      # → 1024
q = interpreters.create_queue()
q.put("hello"); q.get()      # → 'hello'
interp.close()
```
`concurrent.futures.InterpreterPoolExecutor` has the same interface as the other pools.
## Context variables
Like thread-local data, but separate for each asyncio task as well.
```py
from contextvars import ContextVar
user = ContextVar("user", default="nobody")

async def handler(name):
    user.set(name)
    await asyncio.sleep(0)
    return user.get()        # not mixed up

async def main():
    return await asyncio.gather(handler("a"), handler("b"))

asyncio.run(main()), user.get()  # → (['a', 'b'], 'nobody')
```
## External programs
```py
import subprocess, sys
r = subprocess.run(
    [sys.executable, "-c", "print(6 * 7)"],
    capture_output=True, text=True, check=True, timeout=30)
r.stdout, r.returncode       # → ('42\n', 0)
```
Pass a list, not a string with `shell=True`, so input can never be read as shell commands.
