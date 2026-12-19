#!/usr/bin/env python3
"""Convert a graph6 file (the red graph) to the text format of this repository.

Usage:  python3 tools/g6_to_txt.py FILE.g6 S T > FILE.txt

The output is a header line "ramsey 2 S T n" and then n rows of n characters:
0 on the diagonal, 1 for a red edge (an edge of the graph), 2 for a blue edge.
enumerate.c and verify_par.c read this format. The graph6 decoder here is written
separately from the one in verify/verify_ramsey.py.

Python 3.8+, standard library only.
"""
import sys


def decode(text):
    data = [ord(c) - 63 for c in text.strip()]
    if not data or any(x < 0 or x > 63 for x in data):
        raise ValueError("not a graph6 file")
    if data[0] < 63:
        n, body = data[0], data[1:]
    elif len(data) < 4:
        raise ValueError("truncated graph6 header")
    elif data[1] < 63:
        n, body = (data[1] << 12) | (data[2] << 6) | data[3], data[4:]
    else:
        raise ValueError("graphs with more than 258047 vertices are not supported")
    pairs = n * (n - 1) // 2
    if len(body) != (pairs + 5) // 6:
        raise ValueError("graph6 length does not match n = %d" % n)
    bits = [(x >> (5 - k)) & 1 for x in body for k in range(6)]
    rows = [["2"] * n for _ in range(n)]
    for i in range(n):
        rows[i][i] = "0"
    p = 0
    for j in range(1, n):
        for i in range(j):
            if bits[p]:
                rows[i][j] = rows[j][i] = "1"
            p += 1
    if any(bits[pairs:]):
        raise ValueError("padding bits are not zero")
    return n, ["".join(r) for r in rows]


def main(argv):
    if len(argv) != 4 or not argv[2].isdigit() or not argv[3].isdigit():
        sys.exit(__doc__)
    with open(argv[1], "r", encoding="ascii") as f:
        n, rows = decode(f.read())
    out = sys.stdout
    out.write("ramsey 2 %d %d %d\n" % (int(argv[2]), int(argv[3]), n))
    for r in rows:
        out.write(r + "\n")


if __name__ == "__main__":
    main(sys.argv)
