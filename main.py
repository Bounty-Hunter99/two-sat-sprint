"""2-SAT sprint solver.

Reads a batch of 2-SAT instances from /input/<id>.in and writes one
SAT/UNSAT line per instance to /output/<id>.out.

Method: implication graph + Tarjan strongly connected components.
A formula is unsatisfiable iff some variable shares a component with
its negation. The implementation is tuned for CPU time:

- one C-speed tokenisation pass (bytes.split + map(int, ...)),
- literal-to-node mapping through a precomputed table,
- clause pairs consumed with zip over strided slices,
- recursive Tarjan with sink nodes resolved inline (no call),
- singleton components skip the component-id write,
- the search runs in a thread with a large stack so 4,000-deep
  implication chains cannot overflow the interpreter stack.
"""

import os
import sys
import threading

sys.setrecursionlimit(1000000)

# Literal -> implication-graph node index, for literals -2000..2000
# stored at offset +2000 (slot 2000, literal 0, never occurs).
# Variable v: node 2*(v-1) is "v is true", node 2*(v-1)+1 its negation,
# so negation of a node is node ^ 1.
_TAB = [0] * 4001
for _v in range(1, 2001):
    _TAB[_v + 2000] = (_v - 1) * 2
    _TAB[-_v + 2000] = (_v - 1) * 2 + 1
del _v


def solve(data):
    """Return the answer text for one input file's bytes."""
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    p = 0
    t = nums[p]
    p += 1
    out = []
    ap = out.append
    TAB = _TAB
    for _ in range(t):
        n = nums[p]
        m = nums[p + 1]
        p += 2
        n2 = n + n
        g = [[] for _ in range(n2)]
        end = p + m + m
        for a, b in zip(nums[p:end:2], nums[p + 1:end:2]):
            if a == -b:  # tautology: no implication either way
                continue
            ia = TAB[a + 2000]
            ib = TAB[b + 2000]
            g[ia ^ 1].append(ib)
            if ia != ib:  # a unit clause needs its edge only once
                g[ib ^ 1].append(ia)
        p = end
        ap("UNSAT" if _unsat(g, n2) else "SAT")
    return "\n".join(out) + "\n"


def _unsat(g, n2):
    """True iff some variable shares an SCC with its negation."""
    index = [-1] * n2
    low = [0] * n2
    onstack = bytearray(n2)
    comp = [-1] * n2
    stack = []
    counter = 0
    cid = 0
    unsat = False

    def dfs(v, g=g, index=index, low=low, onstack=onstack, comp=comp,
            stack=stack):
        nonlocal counter, cid, unsat
        index[v] = low[v] = counter
        counter += 1
        stack.append(v)
        onstack[v] = 1
        for w in g[v]:
            iw = index[w]
            if iw == -1:
                if g[w]:
                    dfs(w)
                    if low[w] < low[v]:
                        low[v] = low[w]
                else:
                    # Sink node: a singleton SCC. Its fresh index is
                    # larger than v's, so it cannot lower low[v], and
                    # it can never share a component with its negation.
                    index[w] = counter
                    counter += 1
            elif onstack[w] and iw < low[v]:
                low[v] = iw
        if low[v] == index[v]:
            w = stack.pop()
            onstack[w] = 0
            if w != v:
                c = cid
                comp[w] = c
                if comp[w ^ 1] == c:
                    unsat = True
                while w != v:
                    w = stack.pop()
                    onstack[w] = 0
                    comp[w] = c
                    if comp[w ^ 1] == c:
                        unsat = True
                cid = c + 1

    for s in range(n2):
        if index[s] == -1 and g[s]:
            dfs(s)
            if unsat:
                return True
    return False


def _run():
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        answer = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as fh:
            fh.write(answer)
    else:
        # Local use only: the grader always provides /input/<id>.in.
        sys.stdout.write(solve(sys.stdin.buffer.read()))


def main():
    # Implication chains can run 4,000 frames deep; give the search a
    # thread with a large stack so depth is never the failure mode.
    try:
        threading.stack_size(256 * 1024 * 1024)
    except (ValueError, RuntimeError):
        pass
    worker = threading.Thread(target=_run)
    worker.start()
    worker.join()


if __name__ == "__main__":
    main()
