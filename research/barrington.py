"""Every formula with one fixed repeated row: python research/barrington.py [--product n [processes]] [--search]

Every repeated row is the same three cells, whatever the formula and however long the table:

    <td rowspan="0"></td><td rowspan="2"></td><td rowspan="6"></td>

In a page with <!doctype html>, rowspan="0" makes a cell grow downward to the end of its row group, so the
first cell is a 999 that never runs out. Below it is written 999, as in the other files; the tables use 0 for
every cell that never ends (FormulaTable(..., never=999) gives the 999 version, for fewer than 999 rows).

As in research/fixed_row.py, the reader learns only F_s, the number of free columns to its left in row s, and
with this row

    F_{s+1} = max(F_s - 3, 0) + [F_{s-1} >= 2] + [F_{s-5} >= 3] + e:

of the free columns, the first gets the 999 and is gone, the second sleeps one row, the third five, and the rest
stay free. The state is the last six counts, newest first. With e = 1 in every row and four live columns, the
count is 3 in every sixth row and 2 in the others: the state goes round the six rotations of (3, 2, 2, 2, 2, 2),
the 3 one place further back each row. Take five of them, all but the one with the 3 fourth:

    X0 = (3, 2, 2, 2, 2, 2)   X1 = (2, 3, 2, 2, 2, 2)   X2 = (2, 2, 3, 2, 2, 2)
    X3 = (2, 2, 2, 2, 3, 2)   X4 = (2, 2, 2, 2, 2, 3)

They are mutually unordered, and stretches of rows permute them. These three, for example (e row by row),

    10 rows  0121111111       (X0 X3 X2)(X1 X4)
    11 rows  12111110111      (X0 X4 X3 X2 X1)
    14 rows  01210121111111   (X0 X2 X3)

generate every permutation of the five: the stretches make the whole symmetric group S5. Its subgroup A5 is
not solvable, so Barrington's theorem applies. A program is a list of instructions "if x then g, else
nothing", g a permutation of the five states, and constants, and its product is the formula's target if the
formula holds and the identity if not:

    x            one instruction;
    NOT f        f's program for g^-1, then the constant g;
    f AND f'     with g = [h1, h2] (every even permutation is a commutator), the programs of f for h1, f' for
                 h2, f for h1^-1 and f' for h2^-1: if either is false, the four cancel;
    f OR f'      NOT (NOT f AND NOT f');
    f XOR f'     for g with g g = 1: f's program for g, then f''s.

A formula of depth d becomes at most 4^d instructions, and XOR only adds. Each node's target is chosen by
cycle type, counting an instruction as the shortest pair of its type: 15 rows for a 3-cycle, 16 for a
transposition, 19 to 24 for the rest.

An instruction is two stretches of the same length, a if x = 1 and b if x = 0. The constants move to the end
of the program (an instruction "if x then g" after constants that make A is "if x then A g A^-1" before them),
neighbouring instructions on the same variable merge, and a shortest path over the 120 permutations Q that the
stretches so far make, whatever the input, picks the pairs: after Q, a pair carries out "if x then t" when a
then b^-1 is Q^-1 t Q, and leaves Q b. Constant stretches may go in between, but none of these tables needs
one. With stretches of up to 30 rows, 108 of the 119 permutations other than the identity have a pair, of 15
to 30 rows, at least one of every cycle type, and every permutation has a constant stretch, of at most 53 rows.
As in research/fixed_row.py, each row's e is written into the first row: constants as cells of rowspan s, x as
a cell of rowspan s if x = 1 and 0 if x = 0 (or the other way round, for an e that falls when x rises).

Six rows with e = 2 2 1 1 1 2 bring the chain to X0, whose count is 3. The stretches after them move X0 to a
state with count 2 if the formula holds, and keep it there if it doesn't. In the last row the reader's own
column is free at last and gets the cell of rank F: the rowspan-6 cell if the count is 2, none if it is 3. The
run lays every table out with the forming algorithm and reads the answer off for every input.

So a formula of depth d takes at most 83 * 4^d + 59 repeated rows (the 6, then for each instruction at worst a
constant of 53 rows to a Q where it has a pair of at most 30, and one more constant at the end), and about as
many columns; these tables take about 21 rows an instruction. Every function in NC1, every bit of the product
of two n-bit numbers among them, has formulas of depth O(log n), so tables of size polynomial in n compute it,
all with this one repeated row. And nothing more: research/ceiling.py shows that no fixed row gets past NC1.

Several outputs can share one table (Outputs). Each formula's cells come after the previous one's reader in
the first row, and its rows start once the count just right of that reader has drained to 0 for every input:
in rows where no column wakes, every row with a free column loses one for good and asleep columns wake within
five rows. Here that takes 12 rows. product_bits writes each bit of a product as its algebraic normal form, an
XOR of ANDs of input bits, with a variable taken out of several ANDs wherever that is shorter. The run builds
the four bits of the product of two 2-bit numbers this way, in one table, and checks all 16 products.
--product 3 [processes] does the same for the six bits of the product of two 3-bit numbers, and checks all 64
(about 8 minutes on 5 processes).

--search (about 6 hours of CPU; an hour and a half on 10 cores): which other rows of 3 cells do the same. For
every row of 999 and two different rowspans from 2 to 7, in any order: every cycle of 5 or more states under
e = 1 (states reached from the empty table with at most 3 columns waking per row and at most 6 live columns),
every 5 of its states that are mutually unordered, and every stretch of up to 12 rows that keeps the five runs
mutually unordered (once two runs are ordered they stay ordered, so they can never come back to the five) and
at most 3 live columns above where they started. It prints the largest group the stretches generate on any five
states.

Twelve of the 90 rows give A5 or S5 on some five states with stretches of up to 12 rows, all with 999 first and
a cell of rowspan 6 or 7: S5 in 999 2 6, 999 3 7, 999 4 6, 999 6 2, 999 6 4 and 999 7 3, A5 in 999 2 7,
999 3 6, 999 5 7, 999 6 3, 999 7 2 and 999 7 5. In 27 more the stretches make only a group of order 5, and in
the other 51 no cycle has five mutually unordered states. (In 999 3 7 it gave up on 42 of the 147 sets, with
more than 100000 joint states open.)
"""
import heapq
import sys
import time
from itertools import combinations, permutations, product
from multiprocessing import Pool, get_context
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fixed_row  # noqa: E402
from tableadd.table import lay_out  # noqa: E402
from positions import free_left  # noqa: E402
from stretch_groups import EMAX, H, chain, le, live  # noqa: E402

PROGRAM = [H, 2, 6]
X = tuple(tuple(3 if j == i else 2 for j in range(6)) for i in (0, 1, 2, 4, 5))
ID = tuple(range(5))
PERMS = list(permutations(range(5)))


# --- permutations of states ---------------------------------------------------------------------------------

def comp(a, b):
    """First a, then b."""
    return tuple(b[a[i]] for i in range(len(a)))


def inv(p):
    q = [0] * len(p)
    for i, j in enumerate(p):
        q[j] = i
    return tuple(q)


def cycle_type(p):
    seen, out = set(), []
    for i in range(len(p)):
        n, j = 0, i
        while j not in seen:
            seen.add(j)
            j, n = p[j], n + 1
        if n > 1:
            out.append(n)
    return tuple(sorted(out))


def cycles_of(p, names):
    seen, out = set(), []
    for i in range(len(p)):
        if i in seen or p[i] == i:
            continue
        c, j = [], i
        while j not in seen:
            seen.add(j)
            c.append(names[j])
            j = p[j]
        out.append("(" + " ".join(c) + ")")
    return "".join(out) or "()"


def group(gens, n):
    G, frontier = {tuple(range(n))}, [tuple(range(n))]
    while frontier:
        nxt = []
        for g in frontier:
            for h in gens:
                x = comp(g, h)
                if x not in G:
                    G.add(x)
                    nxt.append(x)
        frontier = nxt
    return G


def antichain(states):
    return not any(le(a, b) or le(b, a) for a, b in combinations(states, 2))


def stretches(program, S, Lmax, slack=3, cap=None):
    """{L: {permutation: word}}: one input word for each permutation of S that a stretch of L <= Lmax rows makes.
    Breadth first over the runs from all of S at once, pruned as in --search. cap: give up (None) when more
    than cap joint states are open."""
    _, step = chain(program)
    m = live(program)
    loss = program.count(H)
    index = {s: i for i, s in enumerate(S)}
    top = max(m(s) for s in S)
    frontier, out = {tuple(S): ()}, {}
    for L in range(1, Lmax + 1):
        rem = Lmax - L
        nxt = {}
        for runs, word in frontier.items():
            for e in range(EMAX + 1):
                t = tuple(step(s, e) for s in runs)
                if t in nxt or any(m(s) > top + slack or m(s) - loss * rem > top for s in t) or not antichain(t):
                    continue
                nxt[t] = word + (e,)
        frontier = nxt
        if cap is not None and len(frontier) > cap:
            return None
        for t, word in frontier.items():
            if all(s in index for s in t):
                out.setdefault(L, {}).setdefault(tuple(index[s] for s in t), word)
    return out


def prefix(program, target, mmax=8):
    """The shortest input word from the empty table to target."""
    D, step = chain(program)
    m = live(program)
    parent, frontier = {(0,) * D: None}, [(0,) * D]
    while target not in parent:
        nxt = []
        for s in frontier:
            for e in range(EMAX + 1):
                t = step(s, e)
                if t not in parent and m(t) <= mmax:
                    parent[t] = (s, e)
                    nxt.append(t)
        frontier = nxt
    word, s = [], target
    while parent[s] is not None:
        s, e = parent[s]
        word.append(e)
    return tuple(reversed(word))


def by_layout(word):
    """The reader's last six counts after word, from the forming algorithm: the first row is e cells of rowspan
    s for each row s, then the reader."""
    first = [s for s, e in enumerate(word, 1) for _ in range(e)] + [H]
    F = free_left(first, PROGRAM, len(word))
    return tuple(F[s][len(first) - 1] if s >= 1 else 0 for s in range(len(word), len(word) - 6, -1))


# --- formulas -----------------------------------------------------------------------------------------------

class FormulaTable(fixed_row.Table):
    """One formula. never: the rowspan of the cells that never end, 0 (grow to the end of the table) or 999."""
    PROGRAM, READ = PROGRAM, {(6,): 1, (): 0}

    def __init__(self, start, stretches, never=0):
        self.START = start
        rows = len(start) + sum(len(next(iter(w.values()))) for _, w in stretches)
        assert never == 0 or rows < never
        self.H = never
        self.PROGRAM = [never, 2, 6]
        super().__init__(stretches)


class Outputs(fixed_row.Table):
    """Several formulas in one table, one after another. The first row holds, for each output in turn, the cells
    of its stretches and then its reader. The next output's stretches start once the count just right of that
    reader has drained to 0 for every input: in the rows between, no column wakes, every row with a free column
    loses one for good, and asleep columns wake within five rows."""

    READ = FormulaTable.READ

    def __init__(self, cp, formulas, never=0):
        self.H, self.PROGRAM, self.START = never, [never, 2, 6], cp.start
        self.formulas, self.blocks, self.spares, self.drains = formulas, [], [], []
        self.stretches = []                       # only for bits()
        _, step = chain(PROGRAM)
        base = 0
        for k, f in enumerate(formulas):
            parts = cp.best(f)
            self.stretches += parts
            R = base + len(cp.start) + sum(len(next(iter(w.values()))) for _, w in parts)
            self.blocks.append((base, parts, R))
            if k + 1 == len(formulas):
                break
            end = R
            for value in self.inputs():           # the count just right of reader k, row by row
                e = {}
                for _, h in self.columns(value):
                    e[h] = e.get(h, 0) + 1
                state, row = (0,) * 6, 0
                while row < R or any(state):
                    row += 1
                    state = step(state, e.get(row, 0))
                end = max(end, row)
            self.drains.append(end - R)
            base = end
        self.R = self.blocks[-1][2]
        assert never == 0 or self.R < never
        self._fill_spares()

    def columns(self, value):
        cols = []
        for k, (base, parts, R) in enumerate(self.blocks):
            row = base + 1
            for e in self.START:
                cols += [(f"o{k}.start.r{row}.{c}", row) for c in range(e)]
                row += 1
            for names, words in parts:
                for const, coef in fixed_row._rows(words):
                    n = const - sum(-a for a in coef if a < 0)
                    cols += [(f"o{k}.r{row}.{c}", row) for c in range(n)]
                    for nm, a in zip(names, coef):
                        on, off = (row, self.H) if a > 0 else (self.H, row)
                        cols += [(f"o{k}.r{row}.{nm}{'' if a > 0 else '.not'}.{c}", on if value[nm] else off)
                                 for c in range(abs(a))]
                    row += 1
            assert row - 1 == R
            cols.append((f"reader{k}", R))
        return cols + self.spares

    def _fill_spares(self):
        """As fixed_row.Table does, but each layout's free columns at the right edge come from the chain there,
        which positions.py shows is the same, and is much faster here."""
        _, step = chain(PROGRAM)
        while True:
            short = None
            for value in self.inputs():
                e = {}
                for _, h in self.columns(value):
                    e[h] = e.get(h, 0) + 1
                state = (0,) * 6
                for row in range(1, self.R + 1):
                    state = step(state, e.get(row, 0))
                    if state[0] < len(self.PROGRAM):
                        short = row if short is None else min(short, row)
                        break
            if short is None:
                return
            self.spares.append((f"spare{len(self.spares)}", short))

    def read(self, value):
        """Each output, from its reader's cell in the reader's last row."""
        cols = self.columns(value)
        layout = lay_out(self.rows(value))
        out = []
        for k, (_, _, R) in enumerate(self.blocks):
            reader = next(i for i, (nm, _) in enumerate(cols) if nm == f"reader{k}")
            got = [self.PROGRAM[j] for j, c in enumerate(layout[R]) if c == reader]
            out.append(self.READ.get(tuple(got)))
        return out


class Compiler:
    """Formulas to stretches. A program is a list of instructions ('x', name, g), "if name then g", and constants
    ('c', g); its product is the formula's target if the formula holds and the identity if not."""

    def __init__(self, Lmax=30):
        self.byL = stretches(PROGRAM, X, Lmax)
        edges = [(p, w) for d in self.byL.values() for p, w in d.items()]
        self.const, heap = {ID: ()}, [(0, ID)]          # the shortest constant stretch for each permutation
        while heap:
            n, p = heapq.heappop(heap)
            if n > len(self.const[p]):
                continue
            for q, w in edges:
                r, cand = comp(p, q), self.const[p] + w
                if r not in self.const or len(cand) < len(self.const[r]):
                    self.const[r] = cand
                    heapq.heappush(heap, (len(cand), r))
        self.pairs = {}         # g: {b: (word of a, word of b)}, a and b the same length and a then b^-1 = g
        for L in sorted(self.byL):
            d = self.byL[L]
            for a, b in product(d, d):
                if a != b:
                    self.pairs.setdefault(comp(a, inv(b)), {}).setdefault(b, (d[a], d[b]))
        self.leaf = {}          # cycle type: the shortest pair for a permutation of that type
        for g, d in self.pairs.items():
            n = min(len(wa) for wa, _ in d.values())
            self.leaf[cycle_type(g)] = min(self.leaf.get(cycle_type(g), n), n)
        self.comm = {}          # g: {(type of h1, type of h2): (h1, h2)} with [h1, h2] = g
        for h1, h2 in product(PERMS, PERMS):
            g = comp(comp(comp(h1, h2), inv(h1)), inv(h2))
            if g != ID:
                self.comm.setdefault(g, {}).setdefault((cycle_type(h1), cycle_type(h2)), (h1, h2))
        self.splits = {}        # cycle type: the pairs of types whose commutators have it (the same for all g)
        for g, d in self.comm.items():
            self.splits.setdefault(cycle_type(g), set()).update(d)
        self.start = prefix(PROGRAM, X[0])

    def cost(self, f, memo):
        """{cycle type: (rows, how)}: about how many rows f's program takes for a target of each type, counting
        each instruction as the shortest pair of its type."""
        if f in memo:
            return memo[f]
        op = f[0]
        if op == 'x':
            out = {t: (n, None) for t, n in self.leaf.items()}
        elif op == 'not':
            out = self.cost(f[1], memo)
        elif op == 'or':
            out = self.cost(('and', ('not', f[1]), ('not', f[2])), memo)
        else:
            c1, c2 = self.cost(f[1], memo), self.cost(f[2], memo)
            out = {}
            if op == 'xor':                                     # only for g with g g = 1
                for t in ((2,), (2, 2)):
                    if t in c1 and t in c2:
                        out[t] = (c1[t][0] + c2[t][0], None)
            elif op == 'and':                                   # only for g a commutator, so even
                for t, splits in self.splits.items():
                    ok = [s for s in splits if s[0] in c1 and s[1] in c2]
                    if ok:
                        s = min(ok, key=lambda s: c1[s[0]][0] + c2[s[1]][0])
                        out[t] = (2 * (c1[s[0]][0] + c2[s[1]][0]), s)
            else:
                raise ValueError(op)
        memo[f] = out
        return out

    def program(self, f, g, memo, out):
        op = f[0]
        if op == 'x':
            out.append(('x', f[1], g))
        elif op == 'not':                                       # f for g^-1, then g
            self.program(f[1], inv(g), memo, out)
            out.append(('c', g))
        elif op == 'or':
            self.program(('not', ('and', ('not', f[1]), ('not', f[2]))), g, memo, out)
        elif op == 'xor':                                       # f for g, then f' for g
            self.program(f[1], g, memo, out)
            self.program(f[2], g, memo, out)
        else:                                                   # f for h1, f' for h2, f for h1^-1, f' for h2^-1
            h1, h2 = self.comm[g][self.cost(f, memo)[cycle_type(g)][1]]
            for sub, h in ((f[1], h1), (f[2], h2), (f[1], inv(h1)), (f[2], inv(h2))):
                self.program(sub, h, memo, out)
        return out

    def best(self, f):
        """The stretches for f: parts for fixed_row.Table."""
        memo = {}
        c = self.cost(f, memo)
        t = min(c, key=lambda t: c[t][0])
        top = next(g for g in PERMS if cycle_type(g) == t and g[0] != 0)     # moves X0 to a count of 2
        return self.realize(self.program(f, top, memo, []))

    def table(self, f, never=0):
        return FormulaTable(self.start, self.best(f), never)

    def realize(self, program):
        """Move every constant to the end: an instruction "if x then g" after constants making A is "if x then
        A g A^-1" before them. Merge neighbouring instructions on the same variable. Then carry out each
        instruction "if x then t" with a pair: stretches a if x = 1 and b if x = 0, of the same length, after
        stretches that make Q whatever the input. The pair has to make a then b^-1 = Q^-1 t Q, and leaves Q b.
        The shortest stretches, over all 120 Q and with constant stretches wherever they help, by Dijkstra's
        layers: dist[Q] is the fewest rows that end with Q."""
        A, steps = ID, []
        for item in program:
            if item[0] == 'c':
                A = comp(A, item[1])
                continue
            t = comp(comp(A, item[2]), inv(A))
            if steps and steps[-1][0] == item[1]:
                t = comp(steps.pop()[1], t)
            if t != ID:
                steps.append((item[1], t))
        n = {p: len(w) for p, w in self.const.items()}
        dist, back = dict(n), []
        for name, t in steps:
            via, came = {}, {}
            for Q, d in dist.items():
                for b, (wa, _) in self.pairs.get(comp(comp(inv(Q), t), Q), {}).items():
                    Q2 = comp(Q, b)
                    if d + len(wa) < via.get(Q2, float("inf")):
                        via[Q2], came[Q2] = d + len(wa), (Q, b)
            dist, prev = {}, {}
            for R in PERMS:
                Q2 = min(via, key=lambda Q2: via[Q2] + n[comp(inv(Q2), R)])
                dist[R], prev[R] = via[Q2] + n[comp(inv(Q2), R)], Q2
            back.append((came, prev))
        # in the end the stretches make t^f A^-1 R; R must keep X0 where it is
        R = min((R for R in PERMS if comp(inv(A), R)[0] == 0), key=dist.get)
        parts = []
        for (name, t), (came, prev) in zip(reversed(steps), reversed(back)):
            Q2 = prev[R]
            if comp(inv(Q2), R) != ID:
                parts.append(((), {(): self.const[comp(inv(Q2), R)]}))
            Q, b = came[Q2]
            wa, wb = self.pairs[comp(comp(inv(Q), t), Q)][b]
            parts.append(((name,), {(1,): wa, (0,): wb}))
            R = Q
        if R != ID:
            parts.append(((), {(): self.const[R]}))
        return parts[::-1]

    def polynomial(self, monomials):
        """A formula for the XOR of the ANDs of these sets of variables (the empty set is 1): the cheapest found by
        taking a variable out of several of them, again and again, or not."""
        costs, memo = {}, {}

        def size(f):
            return min(r for r, _ in self.cost(f, costs).values())

        def best(S):
            if S not in memo:
                ms = sorted(S - {frozenset()}, key=sorted)
                if len(ms) == 1:
                    f = balanced('and', [('x', v) for v in sorted(ms[0])])
                else:
                    cands = [('xor', best(frozenset(ms[:1])), best(frozenset(ms[1:])))]
                    for v in sorted(set().union(*ms)):
                        inner = frozenset(m - {v} for m in ms if v in m)
                        rest = frozenset(m for m in ms if v not in m)
                        if len(inner) > 1:
                            g = ('and', ('x', v), best(inner))
                            cands.append(('xor', g, best(rest)) if rest else g)
                    f = min(cands, key=size)
                memo[S] = ('not', f) if frozenset() in S else f
            return memo[S]
        return best(frozenset(map(frozenset, monomials)))


def balanced(op, fs):
    return fs[0] if len(fs) == 1 else (op, balanced(op, fs[:len(fs) // 2]), balanced(op, fs[len(fs) // 2:]))


def value(f, v):
    if f[0] == 'x':
        return v[f[1]]
    if f[0] == 'not':
        return 1 - value(f[1], v)
    a, b = value(f[1], v), value(f[2], v)
    return {'and': a & b, 'or': a | b, 'xor': a ^ b}[f[0]]


def anf(fn, names):
    """The algebraic normal form of fn (a function of a dict of bits): the sets of variables whose ANDs XOR to
    it."""
    c = [fn({nm: m >> i & 1 for i, nm in enumerate(names)}) for m in range(1 << len(names))]
    for i in range(len(names)):
        for m in range(1 << len(names)):
            if m >> i & 1:
                c[m] ^= c[m ^ 1 << i]
    return [{nm for i, nm in enumerate(names) if m >> i & 1} for m in range(1 << len(names)) if c[m]]


def number(v, x, n):
    return sum(v[f"{x}{i}"] << i for i in range(n))


def product_bits(cp, n):
    """Formulas for the 2n bits of a * b, lowest first, with a = a0 + 2 a1 + ... and b = b0 + 2 b1 + ...: each
    bit's algebraic normal form, factored."""
    names = [f"a{i}" for i in range(n)] + [f"b{i}" for i in range(n)]
    return [cp.polynomial(anf(lambda v: number(v, "a", n) * number(v, "b", n) >> k & 1, names))
            for k in range(2 * n)]


def x(i):
    return ('x', f"x{i}")


FORMULAS = {
    "x0 AND x1": ('and', x(0), x(1)),
    "x0 XOR x1": ('xor', x(0), x(1)),
    "(x0 AND x1) OR (x2 AND NOT x3)": ('or', ('and', x(0), x(1)), ('and', x(2), ('not', x(3)))),
    "majority of x0, x1, x2": ('or', ('or', ('and', x(0), x(1)), ('and', x(1), x(2))), ('and', x(0), x(2))),
}


# --- the search ---------------------------------------------------------------------------------------------

def reachable(program, mmax):
    D, step = chain(program)
    m = live(program)
    seen, frontier = {(0,) * D}, [(0,) * D]
    while frontier:
        nxt = []
        for s in frontier:
            for e in range(EMAX + 1):
                t = step(s, e)
                if m(t) <= mmax + 2 and t not in seen:
                    seen.add(t)
                    nxt.append(t)
        frontier = nxt
    return {s for s in seen if m(s) <= mmax}


def cycles(program, states):
    """The cycles of e = 1 through the given states, each in its own order."""
    _, step = chain(program)
    out, done = set(), set()
    for s0 in sorted(states):
        path, pos, s = [], {}, s0
        while s not in done and s not in pos and len(path) < 400:
            pos[s] = len(path)
            path.append(s)
            s = step(s, 1)
        if s in pos:
            c = path[pos[s]:]
            i = c.index(min(c))
            out.add(tuple(c[i:] + c[:i]))
        done.update(path)
    return sorted(out)


def largest_group(program, k=5, Lmax=12, mmax=6, cap=100000):
    best, sets, gave_up = 0, 0, 0
    for c in cycles(program, reachable(program, mmax)):
        for S in combinations(c, k):
            if not antichain(S):
                continue
            sets += 1
            found = stretches(program, list(S), Lmax, cap=cap)
            if found is None:
                gave_up += 1
                continue
            best = max(best, len(group([p for d in found.values() for p in d], k)))
    return program, sets, gave_up, best


def search():
    rows = [p for p in product([1, 2, 3, 4, 5, 6, 7, H], repeat=3)
            if H in p and len({c for c in p if c not in (1, H)}) == 2]
    found = {}
    with Pool() as pool:
        for program, sets, gave_up, best in pool.imap_unordered(largest_group, rows):
            found[program] = best
            if best >= 60:
                print(f"{' '.join(map(str, program))}: {sets} sets of 5 states ({gave_up} given up), "
                      f"largest group {best}", flush=True)
    print(f"{len(rows)} rows; with A5 or S5 on five states: "
          f"{sum(b >= 60 for b in found.values())}; largest groups otherwise: "
          f"{sorted({b for b in found.values() if b < 60})}")


def _check(v):
    a, b = number(v, "a", _T.n), number(v, "b", _T.n)
    return _T.read(v) == [(a * b >> i) & 1 for i in range(2 * _T.n)]


def multiplier(cp, n, processes=1):
    """The 2n bits of the product of two n-bit numbers in one table, checked for every pair of numbers."""
    global _T
    t0 = time.time()
    _T = Outputs(cp, product_bits(cp, n))
    _T.n = n
    values = _T.inputs()
    if processes > 1:
        with get_context("fork").Pool(processes) as pool:
            right = pool.map(_check, values)
    else:
        right = [_check(v) for v in values]
    print(f"the {2 * n} bits of the product of two {n}-bit numbers, in one table: {len(values)} products, "
          f"{len(values) - sum(right)} wrong; {_T.width()} columns ({len(_T.spares)} spare), {_T.R} repeated rows "
          f"(blocks of {[R - base for base, _, R in _T.blocks]}, drains of {_T.drains}); {time.time() - t0:.0f} s",
          flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--search"]:
        search()
        sys.exit()
    if sys.argv[1:2] == ["--product"]:
        multiplier(Compiler(), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 8)
        sys.exit()
    names = [f"X{i}" for i in range(5)]
    _, step = chain(PROGRAM)
    assert antichain(X) and all(step(X[i], 1) == X[i + 1] for i in (0, 1, 3))
    cp = Compiler()
    found = {p: w for L in sorted(cp.byL, reverse=True) for p, w in cp.byL[L].items()}   # shortest last wins
    shortest = {}
    for p, w in found.items():
        t = cycle_type(p)
        if t not in shortest or len(w) < len(shortest[t][1]):
            shortest[t] = (p, w)
    G = group(list(found), 5)
    print(f"{' '.join(map(str, PROGRAM))}: stretches of up to 30 rows make {len(found)} permutations of the five "
          f"states, which generate a group of order {len(G)}")
    for t in sorted(shortest, key=lambda t: len(shortest[t][1])):
        p, w = shortest[t]
        print(f"  {len(w):2} rows  {''.join(map(str, w)):30} {cycles_of(p, names)}")
    starts = {a: prefix(PROGRAM, a) for a in X}
    checked = 0
    for L, d in cp.byL.items():
        for p, w in d.items():
            for i, a in enumerate(X):
                assert by_layout(starts[a] + w) == X[p[i]], (w, i)
                checked += 1
    print(f"every one of these stretches, from each of the five states: {checked} runs, each laid out with the "
          f"forming algorithm, all as the chain says")
    for name, f in FORMULAS.items():
        t = cp.table(f)
        wrong = sum(t.read(v) != value(f, v) for v in t.inputs())
        print(f"{name}: {len(t.inputs())} inputs, {wrong} wrong; {t.width()} columns ({len(t.spares)} spare), "
              f"{t.R} repeated rows", flush=True)
    multiplier(cp, 2)
