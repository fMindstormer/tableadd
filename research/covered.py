"""Four cells count the ones modulo m, with every column covered after every row.

    python research/covered.py 3 1011 > counter.html

Read the cell directly below the arrow. Every program row is identical. Only the first row depends
on the input, and each of its cells reads at most one bit. See fixed_rows.md for the timer proof.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tableadd.table import lay_out  # noqa: E402


def counter(m, bits):
    """Return (rows, reader). The second cell lands on the reader exactly at residue zero."""
    bits = tuple(bits)
    if m < 2 or any(x not in (0, 1) for x in bits):
        raise ValueError("expected m >= 2 and binary digits")
    program = [0, m, m + 1, 0]
    # Start with left releases 2,1,...,1. All four columns must be supplied on each of these rows.
    left = [1] + list(range(1, m + 1))
    right = [1, 1] + [t for t in range(2, m + 1) for _ in range(3)]
    # Row m+1 needs one extra release on the right. Later rows need just two releases in total.
    right.append(m + 1)
    t = m + 1
    for bit in bits:
        for early in range(t, t + m):
            late = early + m
            left.extend((early, early if bit else late))
            right.extend((late, late if bit else early))
        t += 2 * m
    # No prefix releases at the probe, one reader and one filler.
    first = left + [t] + right + [t]
    return [first] + [program] * t, len(left)


def divisible(m, bits):
    rows, reader = counter(m, bits)
    return lay_out(rows)[-1][1] == reader


def page(m, bits):
    bits = tuple(bits)
    if m + 2 * m * len(bits) + 1 > 65534:
        raise ValueError("the reader's first-row span exceeds HTML's 65534 limit")
    rows, reader = counter(m, bits)
    digits = "".join(map(str, bits))
    header = "".join(f'<td rowspan="{d}">{"▼" if j == reader else "·"}</td>'
                     for j, d in enumerate(rows[0]))
    body = "".join(f'<td rowspan="{d}">{label}</td>' for d, label in zip(rows[1], "NY··"))
    return "\n".join([
        '<!doctype html>', '<meta charset="utf-8">', f'<title>Counting modulo {m}</title>',
        f'<p>Is the number of ones in <b>{digits}</b> divisible by {m}?</p>',
        '<p>Look directly below ▼ in the last row. Y means yes and N means no.</p>',
        '<table>', f'<tr>{header}</tr>', *([f'<tr>{body}</tr>'] * (len(rows) - 1)), '</table>'
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("m", type=int)
    parser.add_argument("bits")
    args = parser.parse_args()
    if args.m < 2 or not args.bits or set(args.bits) - {"0", "1"}:
        parser.error("supply a modulus >= 2 and a nonempty binary string")
    try:
        print(page(args.m, tuple(map(int, args.bits))))
    except ValueError as error:
        parser.error(str(error))
