"""A fixed row computes NC1 and nothing more: python research/ceiling.py [tables] [--growth]

The tables are the ones in fixed_row.py and barrington.py: a first row c_0 ... c_{m-1}, where each cell's rowspan
is a constant or is chosen by one input bit, then N copies of one fixed row q_0 ... q_{k-1}. A rowspan of 0
never frees its column, in either row. Columns x >= m have no first-row cell; from row 1 on they act as if
c_x = 1. Everything here holds for any such q, with rowspans 0 and 999 alike.

The chain. Fix a column p, let F_t be the number of free columns left of p in row t (F_0 = 0), and let
e_t = #{x < p : c_x = t}. The first row lands on an empty grid, so cell x is in column x whatever the rowspans.
In row t the r-th cell of q goes to the free column of rank r, so the free columns left of p get q_0 ...
q_{F_t - 1} (rank k and up get no cell), and as positions.py shows,

    F_{t+1} = F_t - C(F_t) + sum over h >= 2 of B_h(F_{t+1-h}) + e_{t+1},

where C(f) counts the cells among the first min(f, k) of q whose rowspan isn't 1, B_h(f) those of rowspan h, and
F_u = 0 for u <= 0. Nothing right of p enters: spare columns, later readers and the columns the repeated row
spills into never matter. The derivation needs every colspan to be 1 (a wider cell needs adjacent free
columns) and the table to be one row group, which is where rowspan 0 ends.

The finite part. Let L be the number of q's cells of rowspan 0, P the sum of h - 1 over its cells of rowspan
h >= 2, z one more than the index of its last cell of rowspan 0, and D its largest rowspan (at least 1). Let

    W_t = #{x < p : 1 <= c_x <= t} - L t,   M_t = min(W_0, ..., W_t) with W_0 = 0,   R_t = W_t - M_t >= 0:

a walk the first row moves directly, and that walk reflected at its running minimum.

    Lemma. beta_t = F_t - R_t lies between -P and z - 1 + P + L (between -P and 0 if L = 0).

    Proof. C(f) = sum_h B_h(f) + l(f), with l(f) the number of rowspan-0 cells among the first min(f, k).
    Adding up the chain from row 0 to row T - 1, the B terms cancel but for the last few rows:

        F_T = W_T + Lambda_T - P_T,   Lambda_T = sum over t < T of (L - l(F_t)),
                                      P_T = sum over h of sum over T - h < u < T of B_h(F_u).

    P_T, between 0 and P, counts the columns left of p still under a repeated-row cell that will come back.
    Lambda never falls. F_T >= 0 gives Lambda_T >= Lambda_u >= -W_u for every u <= T, so Lambda_T >= -M_T.
    Lambda grows only in rows where l(F_t) < L, that is F_t < z. In the last such row t before T,
    Lambda_t = F_t - W_t + P_t <= z - 1 + P - M_T, and Lambda_T <= Lambda_t + L. So
    -M_T <= Lambda_T <= z - 1 + P + L - M_T, and beta_T = Lambda_T + M_T - P_T is in range. If L = 0,
    Lambda = 0, and W never falls, so M = 0.

    Theorem. sigma_t = (beta_t, min(F_t, k), ..., min(F_{t-D+1}, k)) takes at most (z + 2P + L)(k + 1)^D values
    ((P + 1)(k + 1)^D if L = 0), and sigma_{t+1} = delta(sigma_t, lambda_{t+1}) for a function delta that
    depends only on q. Here lambda_t = (M_t - M_{t-1}, min(R_t, k + P)) is a letter from an alphabet of
    (L + 1)(k + P + 1).

    Proof. With f_u = min(F_u, k), the chain and R_{t+1} - R_t = e_{t+1} - L - (M_{t+1} - M_t) give

        beta_{t+1} = beta_t + L - C(f_t) + sum over h of B_h(f_{t+1-h}) + (M_{t+1} - M_t),
        f_{t+1} = min(min(R_{t+1}, k + P) + beta_{t+1}, k),

    the second because beta >= -P, so R >= k + P already makes F >= k.

So F_t(p) = R_t + beta_t: a reflected walk that only counts, plus a finite automaton that does everything else.
The reader at p gets, in the row its own cell ends, cell min(F_t, k) of q, or no cell if that is k. The
automaton's state holds that number.

    Corollary (NC1). Each letter is a depth-2 threshold function of the input bits. R_t >= j if and only if
    some u < t has #{x < p : u < c_x <= t} >= j + L(t - u). M_t - M_{t-1} >= -j if and only if some u < t has
    #{x < p : u < c_x <= t} >= L(t - u) - j. Each count is a sum of literals. A balanced tree of delta's
    transformations then multiplies the letters in depth O(log N). So circuits of polynomial size and depth
    O(log) compute the cell the reader gets, and every other cell's column too, because column x is free in
    row t if and only if F_t(x + 1) = F_t(x) + 1. That is nonuniform NC1. With the row 0 2 6 every formula is
    a table of polynomial size (barrington.py), so one fixed row computes exactly NC1. It doesn't reach L/poly
    unless NC1 = L/poly.

    Corollary (TC0). If every group in the monoid of delta's transformations is solvable, the row computes only
    functions in TC0. The letters are in TC0, and the word problem of such a monoid is in ACC0 (Barrington and
    Therien). So unless TC0 = NC1, the only rows that compute every formula are those whose automaton holds a
    nonsolvable group, as 0 2 6's holds S5.

The weaker L/poly bound needs none of this. stream() keeps F_t, the last D counts capped at k, and two loop
counters, which is O(log n + D log k) bits, and reads the first row one cell, so one input bit, at a time.

This file checks these claims against tableadd.table on random tables of that shape, with random fixed rows
and random inputs.
- stream() gives F_t(p) at every column and row.
- The automaton gives the cell every reader gets from the letters alone.
- R + beta rebuilds every cell's column, the same as lay_out.
- The letters agree with their threshold formulas.
- A balanced tree of transformations gives the same answer as running delta row by row, for 0 2 6.

--growth runs the 90 rows of barrington.py --search, each with 0 for 999, on wider and wider random first
rows: the count at the reader grows with the width, while beta stays inside the Lemma's range.
"""
import random
import sys
from collections import Counter
from itertools import product
from math import ceil, log2
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tableadd.table import lay_out, place_row  # noqa: E402

H = 999


class Row:
    """A fixed row q and its constants: L cells of rowspan 0, P = sum of h - 1 over its cells of rowspan h >= 2,
    z = 1 + the index of its last rowspan 0, D = its largest rowspan; beta stays in [lo, hi]."""

    def __init__(self, q):
        self.q = q = tuple(q)
        self.k = k = len(q)
        self.L = q.count(0)
        self.hs = sorted({h for h in q if h >= 2})
        self.D = max([1] + self.hs)
        self.P = sum(h - 1 for h in q if h >= 2)
        self.z = 1 + max((r for r, h in enumerate(q) if h == 0), default=-1)
        self.K = k + self.P
        self.lo, self.hi = -self.P, (self.z - 1 + self.P + self.L if self.L else 0)
        self.C = [sum(1 for h in q[:f] if h != 1) for f in range(k + 1)]
        self.B = {h: [q[:f].count(h) for f in range(k + 1)] for h in self.hs}

    def back(self, hist):
        """Columns left of p whose repeated-row cell ends now; hist[i] = min(F_{t-i}, k), newest first."""
        return sum(self.B[h][hist[h - 1]] for h in self.hs)

    def bound(self):
        return (self.hi - self.lo + 1) * (self.k + 1) ** self.D

    def alphabet(self):
        return [(-d, r) for d in range(self.L + 1) for r in range(self.K + 1)]


def bits(n):
    return max(1, ceil(log2(n + 1)))


# --- L/poly: the chain, one first-row cell at a time ------------------------------------------------------------

def stream(cell, p, row, rows):
    """F_1(p), ..., F_rows(p). cell(x) is the first row's cell x, which reads at most one input bit. The state is
    the count F (which also sums e as the cells go by), the last D counts capped at k, and the loop counters t
    and x: state_bits() bits. The grid is never built."""
    F, hist = 0, (0,) * row.D
    for t in range(1, rows + 1):
        F += row.back(hist) - row.C[hist[0]]
        for x in range(p):
            if cell(x) == t:
                F += 1
        hist = (min(F, row.k),) + hist[:-1]
        yield F


def state_bits(p, row, rows):
    return 2 * bits(p) + bits(rows) + row.D * bits(row.k)


# --- NC1: a walk that counts and a finite automaton -------------------------------------------------------------

def letters(cell, p, row, rows):
    """(lambda_t, R_t) for t = 1 .. rows. Only W, M and R grow with the table; the letter is bounded."""
    W = M = 0
    for t in range(1, rows + 1):
        W += sum(1 for x in range(p) if cell(x) == t) - row.L
        dM = min(0, W - M)
        M += dM
        yield (dM, min(W - M, row.K)), W - M


def thresholds(cell, p, row, t):
    """lambda_t from its depth-2 threshold formulas, for checking letters()."""
    def count(u):
        return sum(1 for x in range(p) if u < cell(x) <= t)
    counts = [count(u) for u in range(t)]
    rho = max(j for j in range(row.K + 1)
              if j == 0 or any(c >= j + row.L * (t - u) for u, c in enumerate(counts)))
    dM = max(-j for j in range(row.L + 1) if any(c >= row.L * (t - u) - j for u, c in enumerate(counts)))
    return dM, rho


def start(row):
    return 0, (0,) * row.D


def delta(row, state, letter, clamp=False):
    """sigma_{t+1} from sigma_t and lambda_{t+1}. clamp keeps it inside the finite state set on letter sequences
    no table produces; on the ones a table does produce, it never acts."""
    beta, hist = state
    dM, rho = letter
    beta += row.L - row.C[hist[0]] + row.back(hist) + dM
    if clamp:
        beta = min(max(beta, row.lo), row.hi)
    return beta, (min(max(rho + beta, 0), row.k),) + hist[:-1]


def run(row, word):
    """delta's states along a word of letters; checks the Lemma's range on the way."""
    state = start(row)
    for letter in word:
        state = delta(row, state, letter)
        assert row.lo <= state[0] <= row.hi, (row.q, state)
        yield state


class Monoid:
    """delta's transformations, one per letter, on the states reachable from the start, multiplied in a balanced
    tree: the word problem of a finite monoid, which is in NC1."""

    def __init__(self, row):
        import numpy as np
        self.np = np
        index, todo, maps = {start(row): 0}, [start(row)], {a: [] for a in row.alphabet()}
        i = 0
        while i < len(todo):
            s = todo[i]
            i += 1
            for a in maps:
                t = delta(row, s, a, clamp=True)
                if t not in index:
                    index[t] = len(todo)
                    todo.append(t)
                maps[a].append(index[t])
        self.states = todo
        self.maps = {a: np.array(m, dtype=np.int32) for a, m in maps.items()}

    def product(self, word):
        level = [self.maps[a] for a in word]
        while len(level) > 1:       # first f then g is g[f]
            level = [level[i + 1][level[i]] if i + 1 < len(level) else level[i] for i in range(0, len(level), 2)]
        return self.states[int(level[0][0])] if level else self.states[0]


# --- checks -----------------------------------------------------------------------------------------------------

def random_table(rng, q):
    """A first row of constants and literals over n input bits, a random input, and the table it makes."""
    n, N, m = rng.randrange(1, 6), rng.randrange(1, 25), rng.randrange(1, 15 if rng.random() < 0.8 else 31)
    pool = [0, 1, H] + 3 * list(range(1, N + 2))

    def span():
        return rng.choice(pool)
    spec = [(rng.randrange(n), span(), span()) if rng.random() < 0.6 else (None, span(), None) for _ in range(m)]
    if rng.random() < 0.3:      # a burst: many cells waking in one row, to push the walk up
        t = rng.randrange(1, N + 1)
        spec += [(None, t, None)] * rng.randrange(3, 12)
        rng.shuffle(spec)
    v = [rng.randrange(2) for _ in range(n)]

    def cell(x):
        if x >= len(spec):
            return 1
        i, a, b = spec[x]
        return b if i is not None and v[i] else a
    first = [cell(x) for x in range(len(spec))]
    return cell, first, [first] + [list(q)] * N, N


def free_counts(table, X):
    """F[s][p] for s = 1 .. N and p = 0 .. X, from the forming algorithm."""
    cov, F = [], []
    for s, r in enumerate(table):
        if s:
            c, acc = cov + [0] * max(0, X - len(cov)), [0]
            for x in range(X):
                acc.append(acc[-1] + (c[x] == 0))
            F.append(acc)
        _, cov = place_row(cov, r)
    return F


def from_counts(F, k, N):
    """Every repeated row's columns from the counts: cell j of row s goes where F_s steps from j to j + 1."""
    out = []
    for s in range(N):
        step = {F[s][x]: x for x in range(len(F[s]) - 1) if F[s][x + 1] > F[s][x]}
        out.append([step[j] for j in range(k)])
    return out


ROWS = [(0, 2, 6), (H, 2, 6), (0, 2, 3), (H, 2, 3), (H, 1), (0, 1), (0,), (1,), (2,), (H,), (0, 0, 1), (3, 0, 2)]


def check(tables, seed=1):
    rng = random.Random(seed)
    counts = Counter()
    worst_bits = 0
    for i in range(tables):
        q = ROWS[i % len(ROWS)] if i < 4 * len(ROWS) or rng.random() < 0.3 else \
            tuple(rng.choice([0, 1, 1, 2, 3, 4, 5, 6, 7, H]) for _ in range(rng.randrange(1, 5)))
        row = Row(q)
        cell, first, table, N = random_table(rng, q)
        m = len(first)
        X = m + row.k * N + 1
        truth = free_counts(table, X)
        layout = lay_out(table)
        Fs, Fa = [], []
        for p in range(X + 1):
            got = list(stream(cell, p, row, N))
            counts["stream"] += 1
            counts["stream wrong"] += got != [truth[s][p] for s in range(N)]
            word, R = zip(*letters(cell, p, row, N)) if N else ((), ())
            states = list(run(row, word))
            Fa.append([r + s[0] for r, s in zip(R, states)])
            counts["automaton f wrong"] += any(s[1][0] != min(truth[t][p], row.k) for t, s in enumerate(states))
            Fs.append(got)
            if p < m and 1 <= first[p] <= N:    # a reader: its column is free in row first[p]
                s = first[p]
                f = states[s - 1][1][0]
                lands = [j for j, c in enumerate(layout[s]) if c == p]
                counts["readers"] += 1
                counts["readers wrong"] += lands != ([f] if f < row.k else [])
            if p <= m and N and rng.random() < 0.2:
                t = rng.randrange(1, N + 1)
                counts["threshold letters"] += 1
                counts["threshold letters wrong"] += thresholds(cell, p, row, t) != word[t - 1]
            worst_bits = max(worst_bits, state_bits(p, row, N) - row.D * bits(row.k))
        Fa = [[Fa[p][s] for p in range(X + 1)] for s in range(N)]
        counts["layouts"] += 1
        counts["layouts wrong"] += from_counts(Fa, row.k, N) != layout[1:] or \
            any(Fa[s] != truth[s] for s in range(N))
    return counts, worst_bits


def check_monoid(tables, seed=2):
    """For 0 2 6: the balanced-tree product of the letters gives the same state as delta row by row."""
    row = Row((0, 2, 6))
    mono = Monoid(row)
    rng = random.Random(seed)
    wrong = 0
    for _ in range(tables):
        cell, first, table, N = random_table(rng, row.q)
        p = rng.randrange(len(first) + 1)
        word = [a for a, _ in letters(cell, p, row, N)]
        wrong += mono.product(word) != (list(run(row, word))[-1] if word else start(row))
    return len(mono.states), len(mono.maps), wrong


def growth(widths=(16, 64, 256, 1024), samples=8, seed=3):
    """The 90 rows of barrington.py --search, with 0 for 999, at the right end of random first rows of each
    width n (rowspans 0 to n, so about one column wakes per row and the walk neither climbs nor sinks), n rows
    deep. The count at the reader grows with the width; beta = F - R stays in the Lemma's range."""
    rows = [tuple(0 if c == H else c for c in p) for p in product([1, 2, 3, 4, 5, 6, 7, H], repeat=3)
            if H in p and len({c for c in p if c not in (1, H)}) == 2]
    rng = random.Random(seed)
    seen = {q: [0, 0] for q in rows}
    top = 0
    for n in widths:
        for q in rows:
            row = Row(q)
            for _ in range(samples):
                e = Counter(rng.choice([0] + list(range(1, n + 1))) for _ in range(n))
                W = M = 0
                F, hist, state = 0, (0,) * row.D, start(row)
                for t in range(1, n + 1):
                    F += row.back(hist) - row.C[hist[0]] + e[t]
                    hist = (min(F, row.k),) + hist[:-1]
                    W += e[t] - row.L
                    dM = min(0, W - M)
                    M += dM
                    state = delta(row, state, (dM, min(W - M, row.K)))
                    assert row.lo <= state[0] <= row.hi and state[0] + W - M == F and state[1] == hist
                    top = max(top, F)
                    seen[q] = [min(seen[q][0], state[0]), max(seen[q][1], state[0])]
        yield n, top, len(rows), seen[(0, 2, 6)]


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    tables = int(args[0]) if args else 1200
    counts, worst = check(tables)
    print(f"{counts['layouts']} random tables ({len(ROWS)} fixed rows and random ones of 1 to 4 cells, rowspans "
          f"0 to 7 and 999, first rows of literals):")
    print(f"  stream(), never building the grid, in D log k bits for the capped counts and at most {worst} more: "
          f"{counts['stream']} columns, {counts['stream wrong']} with a wrong count in some row")
    print(f"  the automaton from the letters alone: min(F, k) wrong at {counts['automaton f wrong']} of those "
          f"columns; the cell the reader gets wrong for {counts['readers wrong']} of {counts['readers']} "
          f"readers")
    print(f"  R + beta rebuilds the layout: {counts['layouts wrong']} of {counts['layouts']} differ from lay_out")
    print(f"  letters from their depth-2 threshold formulas: {counts['threshold letters wrong']} of "
          f"{counts['threshold letters']} wrong")
    try:
        states, alphabet, wrong = check_monoid(300)
        print(f"0 2 6: {states} automaton states reachable, {alphabet} letters; the balanced-tree product differs "
              f"from the row-by-row run on {wrong} of 300 random tables")
    except ImportError:
        print("(numpy is needed for the balanced-tree check)")
    if "--growth" in sys.argv:
        print("the 90 rows of barrington.py --search, 0 for 999, random first rows:")
        r = Row((0, 2, 6))
        for n, top, rows, (lo, hi) in growth():
            print(f"  width {n:4}: counts up to {top}; beta inside the Lemma's range in all {rows} rows; for 0 2 6 "
                  f"it has been {lo} to {hi}, in [{r.lo}, {r.hi}]", flush=True)
