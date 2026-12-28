"""Small layout checks for the fixed-row theorems. No browser or numerical packages needed."""
import re
import sys
from itertools import permutations, product
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from research import covered, row_groups  # noqa: E402
from research.stretch_groups import chain  # noqa: E402
from tableadd.table import lay_out, place_row  # noqa: E402


def test_three_cells():
    rows = {q for q in permutations((0, *range(2, 8)), 3) if 0 in q}
    found = row_groups.census()
    assert len(rows) == 90
    assert set(found) == {(0, 2, 6), (0, 3, 6), (0, 4, 6), (0, 6, 2), (0, 6, 3), (0, 6, 4),
                          (0, 2, 7), (0, 3, 7), (0, 4, 7), (0, 5, 7),
                          (0, 7, 2), (0, 7, 3), (0, 7, 4), (0, 7, 5)}
    assert found[(0, 4, 7)] == found[(0, 7, 4)] == 720
    for q in [(0,), (0, 6), (0, 0, 6), (0, 1, 6), (0, 6, 6), (6, 0, 2), (999, 2, 6)]:
        assert not row_groups.has_group(q)


def test_five_cells():
    assert row_groups.check(row_groups.COVERED) == 120


def test_every_column_covered_and_counter_correct():
    for m in range(2, 7):
        for n in range(5):
            for word in product((0, 1), repeat=n):
                rows, reader = covered.counter(m, word)
                assert len(rows) - 1 == m + 2 * m * n + 1
                assert all(row == [0, m, m + 1, 0] for row in rows[1:])
                _, cov = place_row([], rows[0])
                for row in rows[1:]:
                    assert cov.count(0) == 4
                    cols, cov = place_row(cov, row)
                    assert len(cov) == len(rows[0])
                assert cols.index(reader) == int(sum(word) % m == 0)


def test_one_bit_per_input_cell():
    bits = (0, 0, 0, 0)
    base, reader = covered.counter(3, bits)
    changes = []
    for j in range(len(bits)):
        rows, pos = covered.counter(3, tuple(int(i == j) for i in range(len(bits))))
        assert pos == reader and len(rows[0]) == len(base[0])
        assert rows[1:] == base[1:]
        changes.append({i for i, (a, b) in enumerate(zip(base[0], rows[0])) if a != b})
    assert all(len(c) == 6 for c in changes)
    assert len(set.union(*changes)) == 6 * len(bits)
    assert all(reader not in c for c in changes)


def test_four_row_parity_uses_timer_states():
    # Histories in fixed_row.flip_rows need not return. These two have identical future releases.
    _, step = chain((999, 2, 3, 999))

    def history(word):
        state = (0, 0, 0)
        for e in word:
            state = step(state, int(e))
        return state

    assert history("211111") == (1, 2, 1)
    assert history("2122002200") == (1, 1, 3)
    for word in product(range(4), repeat=3):
        x, y = (1, 2, 1), (1, 1, 3)
        for e in word:
            x, y = step(x, e), step(y, e)
            assert x[0] == y[0]
        assert x == y
    assert covered.divisible(2, (1, 1))
    assert not covered.divisible(2, (1, 0))


def test_html_reader_and_span_limit():
    for text in ("1011", "1010"):
        bits = tuple(map(int, text))
        html = covered.page(3, bits)
        trs = re.findall(r"<tr>(.*?)</tr>", html)
        assert len(set(trs[1:])) == 1
        rows = [[int(d) for d in re.findall(r'rowspan="(\d+)"', tr)] for tr in trs]
        reader = trs[0].split("▼")[0].count("<td") - 1
        assert (rows, reader) == covered.counter(3, bits)
        labels = re.findall(r">([^<])</td>", trs[-1])
        assert labels[lay_out(rows)[-1].index(reader)] == ("Y" if text == "1011" else "N")
    with pytest.raises(ValueError, match="65534"):
        covered.page(3, (0,) * 11000)
