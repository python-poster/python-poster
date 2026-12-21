#!/usr/bin/env python3
"""Run every ```py example in content/ and check its claims. Needs Python 3.15+.

    expr            # → value      repr(expr) must equal value
    name = expr     # → value      repr(name) must equal value
    print(...)      # → text       printed text must equal text
    stmt            # ! ErrorName  stmt must raise ErrorName

Text after two spaces and "(" in a claim is a remark.  ```py nx blocks are
only compiled.  Blocks in one panel share a namespace (the whole poster does
if its header says "shared: yes"), and each namespace gets its own process
and temporary directory.
"""
import ast
import contextlib
import io
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CONTENT = Path(__file__).resolve().parent.parent / "content"


def run_panel(src_blocks):
    sys.setrecursionlimit(1000)
    import types
    mod = types.ModuleType("__main__")
    ns = mod.__dict__
    sys.modules["__main__"] = mod
    claims = bad = 0
    for nx, where, src in src_blocks:
        try:
            tree = ast.parse(src)
            if nx:
                compile(src, where, "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
                continue
        except SyntaxError as e:
            print(f"{where}: SyntaxError: {e}")
            bad += 1
            continue
        lines = src.split("\n")
        for node, nxt in zip(tree.body, [*tree.body[1:], None]):
            last = nxt is None or nxt.lineno > node.end_lineno   # "a; b  # → x" is about b
            m = last and re.search(r"# (→|!) (.*)$", lines[node.end_lineno - 1])
            kind, want = (m[1], re.sub(r"  +\(.*$", "", m[2]).strip()) if m else (None, None)
            claims += bool(m)
            out, got, err = io.StringIO(), None, None
            try:
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                    if isinstance(node, ast.Expr):
                        v = eval(compile(ast.Expression(node.value), where, "eval"), ns)
                        got = repr(v)
                    else:
                        exec(compile(ast.Module([node], []), where, "exec"), ns)
                        if kind == "→" and isinstance(node, ast.Assign):
                            got = repr(eval(compile(ast.Expression(ast.parse(
                                ast.unparse(node.targets[0]), mode="eval").body), where, "eval"), ns))
            except BaseException as e:
                err = e
            if out.getvalue():
                got = out.getvalue().strip().replace("\n", " ")
            at = f"{where}+{node.lineno}"
            if kind == "!":
                if err is None or type(err).__name__ != want.split(":")[0].split()[0]:
                    print(f"{at}: expected {want}, got {err!r}")
                    bad += 1
            elif err is not None:
                print(f"{at}: raised {err!r}")
                bad += 1
            elif kind == "→" and got != want:
                print(f"{at}: claims {want!r}, got {got!r}")
                bad += 1
    print(f"@@{claims} {bad}")


def panels(path):
    cur, out, lines, i = [], [], path.read_text(encoding="utf-8").split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        i += 1
        if ln.startswith(("## ", "# ")):
            cur = []
            out.append(cur)
        elif ln.startswith("```"):
            j = lines.index("```", i)
            if ln[3:].split()[:1] == ["py"]:
                cur.append(("nx" in ln, f"{path.name}:{i}", "\n".join(lines[i:j])))
            i = j + 1
    out = [p for p in out if p]
    # "shared: yes" in the header: the poster's panels build on each other
    return [sum(out, [])] if "\nshared: yes\n" in "\n".join(lines[:12]) else out


def main():
    if sys.version_info < (3, 15):
        sys.exit("Needs Python 3.15+, e.g.:  uv run --python 3.15 scripts/verify_examples.py")
    jobs = [p for f in sorted(CONTENT.glob("*.md")) for p in panels(f)
            if len(sys.argv) < 2 or any(a in f.name for a in sys.argv[1:])]

    def go(p):
        with tempfile.TemporaryDirectory() as d:
            code = f"import sys;sys.path.insert(0,{str(Path(__file__).parent)!r});" \
                   f"import verify_examples as v;v.run_panel({p!r})"
            try:
                r = subprocess.run([sys.executable, "-W", "ignore", "-c", code], cwd=d, text=True,
                                   capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
            except subprocess.TimeoutExpired:
                return f"{p[0][1]}: timed out\n@@0 1"
            return r.stdout if "@@" in r.stdout else f"{p[0][1]}: crashed {r.stderr[-400:]}\n@@0 1"
    claims = bad = 0
    with ThreadPoolExecutor(8) as ex:
        for res in ex.map(go, jobs):
            *msg, last = res.strip().split("\n")
            c, b = map(int, last.lstrip("@").split())
            claims, bad = claims + c, bad + b
            if msg:
                print("\n".join(msg))
    blocks = sum(map(len, jobs))
    print(f"{blocks} code blocks, {claims} stated results checked, {bad} problems "
          f"(Python {sys.version.split()[0]})")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
