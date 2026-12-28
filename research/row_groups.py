"""Which three-cell rows support Barrington's construction?  python research/row_groups.py

See fixed_rows.md for the proof, including the exclusions. Here we check positive cases by placing
actual columns and cross-check the remaining cases with a finite graph. A word gives the number
of first-row cells waking to the left of the reader in each repeated row.
The 0 in a program is permanent. In a word it means no arrivals.
"""
import sys
from collections import Counter
from itertools import combinations, permutations, product
from math import factorial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tableadd.table import GROWS, place_row  # noqa: E402


def has_group(q):
    """A nonsolvable permutation group on physical timer states, with idle columns allowed."""
    if not 1 <= len(q) <= 3 or min(q) < 0:
        raise ValueError("expected one to three nonnegative rowspans")
    if len(q) < 3:
        return False
    a, h = sorted(q[1:])
    return q[0] == 0 and h >= 6 and 2 <= a <= h - 2


COVERED = (0, 2, 6, 1, 0)   # its fourth cell does what an idle column would do


def words(q):
    """Identity, cycle on phases 1..h-1, cycle on phases 1..h-a. All take 2h² rows."""
    if tuple(q) != COVERED and not has_group(q):
        raise ValueError("no construction for this row")
    a, h = sorted(q[1:3])

    def slide(t, d):
        w = [1] * (2 * h)
        if q[1] == a:
            if d == 1:
                w[t], w[t+h] = 2, 0
            else:
                w[t], w[t+a] = 0, 2
        elif d == 1:
            w[t], w[t+a], w[t+h] = 3, 0, 0
        else:
            w[t], w[t+h] = 2, 0
        return w

    def cycle(d):
        w = slide(h-d, d)                  # jump into the vacancy at zero
        for t in reversed(range(h-d)):     # move the vacancy back to zero
            w.extend(slide(t, 1))
        return w + [1] * (2 * h * (d-1))

    return [1] * (2 * h * h), cycle(1), cycle(a)


def trace(q, phase, word):
    """Initialize one phase, place the word, recover the extra timer and probe phase one."""
    a, h = sorted(q[1:3])
    full = tuple(q) == COVERED
    base = a if q[1] == a else 0
    seed = [2] * base + [1] * (h - base)
    seed[phase] += 1
    # One ordinary row brings phase 1 to zero. On the probe the background has one free column.
    arrivals = seed + word + [1, int(base == 0)]
    end = len(arrivals)
    first = [t for t, e in enumerate(arrivals, 1) for _ in range(e)]
    reader = len(first)
    first.append(end)
    if full:
        for t, e in enumerate(arrivals, 1):
            budget = sum(d == 0 or d >= t for d in q)
            spare = budget - e - (t == end)
            assert spare >= 0
            first.extend([t] * spare)

    _, cov = place_row([], first)
    for t in range(1, end + 1):
        if full:
            assert len(cov) == len(first) and cov.count(0) == len(q)
        cols, cov = place_row(cov, q)
        if t == end - 2:
            # Remove the stationary background and the releases scheduled after this block.
            actual = Counter(x for x in cov[:reader] if x != GROWS)
            expected = Counter(range(base))
            expected[0] += 1
            expected[1] += int(base == 0)
            extra = list((actual - expected).elements())
            assert len(extra) == 1 and actual == expected + Counter(extra)
            dest = extra[0]
    assert cols.index(reader) == (2 if dest == 1 else 1)
    return dest


def check(q):
    """Read the generators from the layout. The group enumeration is for small h only."""
    a, h = sorted(q[1:3])
    if h > 7:
        raise ValueError("enumerate groups only for spans up to 7")
    identity = tuple(range(1, h))
    gens = []
    for w, length in zip(words(q), (1, h - 1, h - a)):
        assert len(w) == 2 * h * h
        p = tuple(trace(q, i, w) for i in identity)
        assert p == tuple(i % length + 1 if i <= length else i for i in identity)
        gens.append(p)
    group, todo = {identity}, [identity]
    for p in todo:
        for g in gens[1:]:
            r = tuple(g[i-1] for i in p)
            if r not in group:
                group.add(r)
                todo.append(r)
    assert len(group) == factorial(h-1) // (2 if h % 2 == 0 and a % 2 else 1)
    return len(group)


def return_orders(q, m):
    """Independent finite check of the negative cases. Follow m marked timers around all loops.

    Clip the background free count at k (see fixed_rows.md). A vertex is a background and m
    possible positions for one extra column. Edges also record where each of those marks goes.
    """
    k = len(q)
    limits = [sum(d > i for d in q) for i in range(max(q))]
    edges, back = {}, {}
    for x in product(*(range(cap + 1) for cap in limits)):
        allowed = [i for i, cap in enumerate(limits) if i == 0 or x[i] < cap]
        for marks in combinations(allowed, m):
            u = (x, marks)
            edges[u] = []
            for free in range(x[0], k + 1):
                delay = q[free] if free < k else 1
                dest = tuple(i - 1 if i else delay - 1 for i in marks)
                if -1 in dest or len(set(dest)) < m:
                    continue
                y = list(x[1:]) + [0]
                for d in q[:free]:
                    if d:
                        y[d - 1] += 1
                ordered = tuple(sorted(dest))
                v = (tuple(y), ordered)
                edges[u].append((v, tuple(ordered.index(i) for i in dest)))
                back.setdefault(v, []).append(u)

    # Only vertices that can return to the root matter. Once one root is checked, the other
    # vertices in its strongly connected component have conjugate return groups.
    done = set()
    identity = tuple(range(m))
    for root in edges:
        if root in done:
            continue
        returns, stack = {root}, [root]
        while stack:
            for v in back.get(stack.pop(), ()):
                if v not in returns:
                    returns.add(v)
                    stack.append(v)
        seen, todo = {(root, identity)}, [(root, identity)]
        for u, p in todo:
            done.add(u)
            for v, step in edges[u]:
                if v in returns:
                    pair = v, tuple(step[i] for i in p)
                    if pair not in seen:
                        seen.add(pair)
                        todo.append(pair)
        yield sum(u == root for u, p in seen)


def census():
    """Check the theorem on all 90 orderings in barrington.py, using 0 for permanent cells."""
    found = {}
    for q in permutations((0, *range(2, 8)), 3):
        if 0 not in q:
            continue
        if has_group(q):
            found[q] = check(q)
        else:
            # Fewer than five marks or all h marks can never give a nonsolvable group.
            for m in range(5, max(q)):
                assert max(return_orders(q, m), default=1) <= 6, (q, m)
    return found


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    found = census()
    for row, order in found.items():
        print(*row, "   states", max(row) - 1, "   generated group order", order)
    print(len(found), "of 90 open rows admit a nonsolvable group")
    print("Fully covered", COVERED, "   generated group order", check(COVERED))
