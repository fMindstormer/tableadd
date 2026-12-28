# What can one repeated row compute?

Why did [the search](barrington.py) find twelve rows? It tries five states at a time, short stretches and
a bounded supply of free columns. Two more rows work on **six** states. The construction below works
for arbitrarily large spans, and the exclusions put no bound on stretch length or on the queue of free columns.

## Which three cells?

Allow columns to stay free, as in [the formula tables](barrington.py). Write 0 for a cell that lasts to
the bottom. Among rows of at most three cells, exactly the following support a **nonsolvable group**
of permutations of the physical states to the left of a reader.

> `0 a h` or `0 h a`, where $h \ge 6$ and $2 \le a \le h-2$.

| Largest span | Choices of the other span | Orders of the two finite cells | Rows |
|---|---|---|---|
| 2 through 5 | none | — | 0 |
| 6 | 2, 3, 4 | either | 6 |
| 7 | 2, 3, 4, 5 | either | 8 |

That gives 14 of the 90 permutations of a permanent cell and two distinct spans from 2 through 7.
Both `0 4 7` and `0 7 4` give the full symmetric group on six states. The other 76 have a TC⁰ upper
bound. Whether TC⁰ differs from NC¹ is a separate question. The theorem concerns permutations induced
by actual arrivals. A transition table extended arbitrarily to impossible inputs can have extra groups.

Run these commands from the repository root with assertions enabled.

```sh
python research/row_groups.py
python research/covered.py 3 1011 > counter.html
python -m pytest -q tests/test_fixed_rows.py
```

The [first script](row_groups.py) checks all fourteen constructions with [place_row](../tableadd/table.py)
and independently checks the exclusions on this list. The [second](covered.py) writes an HTML table.
Change `1011` to `1010` and the cell below the arrow changes from Y to N.

## What counts as an input and an answer?

All cells are one column wide in a single row group. Each first-row span is constant or selects between
two constants according to one input bit. Bits may be repeated. Every later row is the same fixed list.
At a fixed row and column, ask which new cell lands there, if any. A Boolean test of this answer is
one output. Width and number of rows are polynomial in input length. Circuits are nonuniform.

As in the search, 999 stands for a permanent cell **only while it outlasts the run**. Use 0 for the
mathematical statement. The asymptotic constructions allow arbitrarily late first-row releases.
[HTML](https://html.spec.whatwg.org/multipage/tables.html#attr-tdth-rowspan) caps positive spans at
65,534. Zero extends to the end of the row group, so it solves the permanent-cell problem but cannot
encode a late finite wake-up. The HTML generator checks the limit.

## Moving one extra column

Fix a prefix of columns. A **timer** $i$ means that a previously released column will be free in $i$
more steps. The state $x$ counts those columns by timer just before the next first-row releases.
Discard permanently occupied columns. If $e$ new columns wake and $F=x_0+e$, the prefix gets the
first $\min(F,k)$ cells of the fixed row of length $k$. Excess columns stay free. Other timers count
down, and a newly placed cell of span $d>0$ sets timer $d-1$ at the next step.

A **mark** at $i$ denotes a second run with one extra column in that timer. Marks represent alternative
runs. At timer zero the extra column takes the next cell, disappears if that cell is permanent, and
stays free if there is no next cell. This follows by subtracting the two count updates. The identity
of the physical column carrying the difference can change.

Write $h$ for the largest repeated span, taking $h=1$ if all entries are zero.
The phase of timer $i$ at step $t$ is $(t+i)\bmod h$.
Only the mark due now can change phase. A delay of $h$ preserves it. Being left idle moves it by one.

### A switch that moves just one phase

For `0 a h` start with one background column at each timer from 0 to $a-1$. For `0 h a` start with
no background columns. With one arrival per row these backgrounds are stationary and a due mark gets
span $h$. To initialize phase $i$ from scratch, run $h$ rows of ones, increase the first $a$ entries
to two for `0 a h`, and add one more arrival at index $i$ in either order. Indices start at zero.

In a block of $2h$ ones change the following arrivals, with $0\le t<h$.

| Row | Move phase $t$ by | Changes |
|---|---|---|
| `0 a h` | 1 | $e_t=2$, $e_{t+h}=0$ |
| `0 a h` | $a$ | $e_t=0$, $e_{t+a}=2$ |
| `0 h a` | 1 | $e_t=3$, $e_{t+a}=e_{t+h}=0$ |
| `0 h a` | $a$ | $e_t=2$, $e_{t+h}=0$ |

At $t$ the background either fills all three cells, leaving the mark idle, or places just enough to
give the mark span $a$. The later changes cancel each extra or missing background return on its due
date. All other phases stay fixed and the background returns. A block of ones does nothing.

### The two permutations

Label phases $1,\ldots,h-1$ and leave phase 0 vacant. For $d=1$ or $a$, jump from $h-d$ to 0, then
move the marks at $h-d-1,\ldots,0$ in that order one place forward. The hole returns to 0. Pad with
$d-1$ idle blocks. In $2h^2$ rows we get the cycle $(1\;2\;\cdots\;h-d)$ or, using all ones, the identity.
For either new row the two cycles are $(1\;2\;3\;4\;5\;6)$ and $(1\;2\;3)$, each in 98 rows.

Put $m=h-1$, $r=h-a$. The commutator of the two cycles, using right-to-left composition, is a
3-cycle on $\{1,2,r+1\}$. Conjugating by the long cycle gives triples containing every consecutive
pair. These generate the alternating group. Indeed, start with one triple and add intersecting triples.
With one new point, conjugate by the old alternating group, transitive on unordered pairs, and use
inverses. With two new points $x,y$, conjugate $(u\;x\;y)$ to $(v\;x\;y)$ for another old point $v$.
Multiplying the first by the inverse of the second introduces $x$ alone, then one can add $y$.

Thus we have at least $A_m$ with $m\ge5$. The long cycle is odd when $h=7$, giving $S_6$.
[Barrington's theorem](https://doi.org/10.1016/0022-0000(89)90037-8) now supplies formula programs.
Any two fixed permutations can be padded with identity words to the same length. At each time the two
possible arrival counts are implemented with shared constant cells and cells controlled by the bit.
To read phase 1, wait one ordinary step, then wake the reader with zero prefix arrivals for `0 a h`
or one for `0 h a`. The reader gets the third cell on phase 1 and the second otherwise.

## Why this list is complete

Suppose some arrival words permute a fixed finite set $P$ of timer states. Close under concatenation.
These permutations form a group, since the inverse of any finite permutation is a positive power.
Two facts about the timer update are useful.

1. Adding one unit to the state adds one unit or none to its image, by the mark rule. Every word
   therefore preserves coordinatewise order and never increases $\ell_1$ distance.
2. A nonsolvable action always gives a nonsolvable action on marks above **one** background.

Here is a proof of the second fact. Work on the finite set of states below some point of $P$, which
is closed under the permutation words by monotonicity. Take an idempotent map $E$ of minimum image
size among their transformations, by taking a power of a minimum-rank element. It fixes $P$.
The maps $EgE$ for all these words $g$ permute $X=\operatorname{im}E$ by minimality, and are
determined by their restrictions to $X$. This group still induces the original group on $P$.

If this group is nonsolvable, take the last nontrivial subgroup in its derived series. This subgroup equals its
own commutator subgroup, so every nontrivial permutation image of it is nonsolvable. Its action on
$X$ respects meets. Indeed for $x,y$ in $X$ and $z=\min(x,y)$ coordinatewise, $Ez\le z$, and a strict
decrease would increase the distance to $x$. Thus $z$ belongs to $X$, and order automorphisms preserve
these meets.

Choose a minimal moved point $x$ in $X$. The meet $v$ of its orbit is fixed and strictly smaller.
Every point of $X$ between $v$ and $x$, excluding $x$, is fixed by minimality and hence below the
whole orbit, so equals $v$. For a coordinate unit $u$ with $v+u\le x$, $E(v+u)$ lies between $v$ and
$x$ and is too close to $x$ to equal $v$. It equals $x$ and is at most one unit from $v$. Consequently
$x$ and all its translates are marks above $v$. This proves the claim.

The mark argument reduces the exclusions to four cases.

- Four or fewer marks give a subgroup of the solvable group $S_4$. If every phase is marked,
  injectivity forces every step to rotate the timers. So $h\le5$ never works.
- If no cell is permanent, total live mass cannot decrease. A permutation word must have no arrivals
  by iteration, so the available permutations come from powers of one map.
- If the only positive spans belong to $\{1,h-1,h\}$, every injective move preserves circular order.
  A mark can only stay put or enter a neighboring vacancy. Every return permutation is a rotation.
- A leading positive span $a$ can be removed. Mark the nonempty timers below $a$ with indicators
  $Z_i=[x_i>0]$, zero elsewhere. On each step the new indicators dominate their cyclic left shift
  within those $a$ positions. A ready column gets the first cell. Along a periodic run the number
  of indicators cannot strictly increase, so equality holds throughout. In particular if $x_0=0$,
  no arrivals occur. Otherwise subtract the one column using the first cell. In both cases $x-Z$
  follows the suffix row on the same arrivals. Every permutation word is periodic on each starting
  state after taking a power. Its two projected actions, rotation on $Z$ and the action on residuals,
  are permutations and together are faithful. A nonsolvable action must survive on the residuals.
  Superfluous high timers vanish on periodic runs.

After removing leading finite cells, a row of at most three cells can therefore work only in the two
orders stated above. An all-zero row has no nontrivial timer permutation.

### Checking the 76 exclusions by a different method

In `return_orders`, a vertex records a background $v$ and a set of possible mark positions.
For timer $i>0$ there are at most $M_i=\#\{j:q_j>i\}$ columns due, since each slot can supply at most
one at a given date. The same bound holds at zero for returns on a loop with no idle surplus.

For a loop, replace the background free count at each step by $\min(F,k)$. This leaves all assigned
cells and the mark rule unchanged. It removes idle surplus, so the next desired clipped count is
reachable by adding a nonnegative number of arrivals. The new ready count is at most $M_0$ since each
finite slot contributes at most one return.
To normalize several loops at one base, append the same nonempty identity loop to each, obtained by
taking a power. Their last normalized step then gives the same ready count since the old sleepers and
the occupied slots there agree. Start the normalized loops with that count. A mark at zero may still
be idle. This is why the code allows it even at capacity.

The graph tries all such counts and keeps edges where every mark survives with a distinct destination.
Following ordered images to a return enumerates the entire group. One root per strongly connected
component suffices, since paths in both directions conjugate the loop groups (a return permutation
can be inverted by a positive power). On the 76 rows, for $5\le m<h$ marks the computed groups have
order at most six. The analytic exclusions above also apply beyond the search range.

## What if no column can stay idle?

The adder has a stronger property. Exactly as many columns are free before each repeated row as
the row has cells. The width never changes. Call this **full coverage**. Under this rule three
cells lose their formula construction. Four cells can count and five recover every formula.

| Maximum cells per repeated row | Class with constant-depth Boolean composition | Example |
|---|---|---|
| 3 | AC⁰ | All rows have the AC⁰ upper bound |
| 4 | ACC⁰ | `0 m m+1 0` tests divisibility by any fixed $m\ge2$ |
| 5 | NC¹ | `0 2 6 1 0` supports all 120 permutations on five states |

Here circuits may use AND, OR, NOT, constants and layout queries, with polynomial total size and
constant depth. The set of fixed rows used by a family is finite and independent of input length.
The modular gate and the formula simulation each work in a single layout. The middle equality
allows composition of queries. No separation of ACC⁰ from NC¹ is assumed.

### The counter

In `0 m m+1 0` use just one live column on the left of the reader at block boundaries. Its timer
$i$ from 0 through $m-1$ is the running residue. Start with a 2 followed by $m-1$ ones to get timer 0.

| Input | First $m$ arrivals | Next $m$ arrivals | New timer |
|---|---|---|---|
| 0 | all 1 | all 1 | $i$ |
| 1 | all 2 | all 0 | $(i+1)\bmod m$ |

With ones the extra column keeps taking delay $m$. For the other word, without the mark, slot two
fires in each of the first $m$ steps. Those returns supply one free background column per step in
the second half, leaving the background empty. The mark first comes due at step $i$ counting from
zero. It gets delay $m+1$, then delay $m$ if it returns inside the block. This advances the timer
by one with wraparound. At the probe no new column wakes on the left. The reader gets cell two
on residue zero and cell one otherwise. The total is $m+2mn+1$ repeated rows on $n$ bits.

For full coverage supply four first-row releases per step through row $m$, three at $m+1$, then two.
Within a block pair each early date with the date $m$ rows later. One left column and one right
column exchange those dates according to the bit. Add a fixed left release early and a fixed right
release late. This gives both words with the same width, including the extra filler at $m+1$.

For parity the stretches are `1111` and `2200`. Why did [the earlier search](fixed_row.py) find no
four-row switch? It asks for a pair of **exact histories** of three free counts. After initialization
`21`, the words `1111` and `22002200` end in different histories, newest first, $(1,2,1)$ and
$(1,1,3)$. Both leave just one column ready and no sleepers. The physical timer state forgets the
distinction, so both represent even parity.

### The fifth cell

Run the same phase moves as for `0 2 6`. In the left prefix the background plus the possible
mark needs at most four free columns. Cell four of `0 2 6 1 0` gives an otherwise idle column
span one, with identical future behavior. Cell five stays outside the prefix. This also works
during initialization and readout. Fill unused releases on the right to preserve coverage.
For a bit choosing two words, pair each conditional left release with its complement on the right.
The two cycles have lengths five and four and generate $S_5$. [The checker](row_groups.py)
verifies all five starting states, the identity, both generators, the reader and exact coverage.

## Why these are upper bounds

Here are details connecting the timer arguments to circuits. We use the standard
[finite monoid product bounds](https://doi.org/10.1145/48014.63138). Products in a fixed finite
monoid are in NC¹ by balanced composition, in ACC⁰ if all subgroups are solvable, and in AC⁰ if all
subgroups are trivial. Adjoin an identity when needed. To read a cell, compare prefixes ending just
before and just after its column. The two free counts, capped at $k$, differ exactly when that column
receives a new cell, and the smaller count gives its zero-based index.

**Full coverage.** With $b$ permanent cells, row $t$ requires exactly $b+M_{t-1}$ initial releases.
The other cells return from earlier rows. After $h$ rows, prefix arrivals lie in $0,\ldots,b$ and
the timer box has bounds $M_i$ including at zero. The letters are AC⁰ tests, since testing for a
constant number of releases takes an OR over subsets of that size. Handle the first $h$ steps by a
fixed lookup. Group later steps into blocks of a constant length divisible by all finite spans.
There are finitely many block transformations and the final short remainder is a fixed lookup.

A subgroup of these products acts faithfully on the image of its identity. Removing a leading finite
cell as above now fixes the indicator pattern at block boundaries and hence preserves a faithful
action on residuals. A residual lies in the smaller box since each nonempty timer below the removed
span loses one unit. Pad by zeros when the maximum drops.
In the covered box reversal conjugates $x$ to $M-x$ and $e$ to $b-e$.
The two free counts add to $k$, so complementary ranks partition the row and the updated timers
again add to $M$. Thus trim both ends to the first and last zero. With no zero the block map is
unary and a sufficiently large idempotent block length suffices. With only zeros the box is trivial.
With one positive span $h$ left, every surviving mark has unchanged phase, hence is fixed at block
boundaries. The minimal moved point proof works for any nontrivial group before taking the derived
subgroup, so there can be no nontrivial group here. This proves the three-cell bound.

With four cells only `0 a h 0` remains, up to reversal, with $1\le a\le h$. On phases modulo $h$,
a mark can only stay put or slide forward by $a$ into a vacancy. Within each orbit of addition by
$a$ the cyclic order is preserved. Block lengths are multiples of $h$, so returning permutations
are products of rotations, even when $a$ and $h$ share a divisor. The mark argument rules out
nonsolvable groups. This gives the ACC⁰ upper bound. The fixed finite box gives NC¹ for five cells.

**Idle columns allowed.** Put $K=k+\sum_{d>0}(d-1)$, summing over cells. Compare the live mass
$A_t$ after row $t$ with a queue starting at $B_0=0$, with $Q_t=B_{t-1}+e_t$ and
$B_t=\max(0,Q_t-b)$. Then $0\le A_t-B_t\le K$. At most $b$ columns disappear permanently per row,
and exactly $b$ disappear when the pre-placement mass reaches $K$, since at most $K-k$ are asleep.
Below that threshold the new mass is less than $K$.

Set $C_t=\min(K-b,B_t)$, $z_t=\min(K,Q_t)$. Feed the timer process the nonnegative arrivals
$z_t-C_{t-1}$ instead. The original state after row $t$ is the new state plus $B_t-C_t$ ready columns.
Indeed just after arrivals the excess is $Q_t-z_t=B_t-C_t$. When positive, even the smaller
pre-placement mass is $A_{t-1}-B_{t-1}+K\ge K$, so all cells fire in both runs and the excess stays
ready. The new mass is at most $2K$. Use this finite machine, sending overflow to an absorbing state.
Each queue value is computable in TC⁰ since

$$
B_t=\max_{0\le j\le t}\left(\sum_{i=j+1}^t e_i-b(t-j)\right).
$$

Each interval sum counts literals, so test all candidate thresholds in parallel. This yields a
logarithmic-depth simulation of the whole layout. Where the group exclusions apply, every subgroup
of the bounded machine is solvable. On its identity image the sink is fixed. Removing it leaves a
faithful physical permutation action because a path returning to a nonsink never overflows. The finite
product bound after the threshold preprocessing then gives TC⁰. This argument only uses physical
arrivals. It makes no claim about a group generated by impossible sequences of auxiliary bookkeeping
symbols.
