#!/usr/bin/env python3
"""Recompute the graph properties quoted in the paper from the colouring file.

Usage:  python3 tools/properties.py graph/r5-10.txt [--write] [--compare FILE]

  --write         also regenerate paper/adjacency.tex, paper/adjacency.png
                  and docs/adjacency.png
  --compare FILE  compare with the 148-vertex colouring of Exoo and Tatarevic
                  (file g510.148 from the data archive of their paper,
                  https://doi.org/10.37236/5254)

Python 3.8+, standard library only.
"""
import hashlib
import os
import struct
import sys
import zlib


def fail(message):
    print("ERROR: %s" % message)
    print("RESULT            FAIL")
    sys.exit(1)


def read_colouring(path):
    try:
        raw = open(path, "rb").read()
        lines = raw.decode("ascii").split("\n")
    except (OSError, UnicodeError) as err:
        fail("cannot read %s: %s" % (path, err))
    head = lines[0].split()
    if len(head) != 5 or head[:2] != ["ramsey", "2"] or not all(x.isdigit() for x in head[2:]):
        fail("bad header, expected 'ramsey 2 s t n'")
    s, t, n = int(head[2]), int(head[3]), int(head[4])
    rows = [ln for ln in lines[1:] if ln]
    if len(rows) != n or any(len(r) != n for r in rows):
        fail("expected %d rows of %d characters" % (n, n))
    for i in range(n):
        if rows[i][i] != "0":
            fail("diagonal entry %d is not 0" % i)
        for j in range(n):
            if i != j and rows[i][j] not in "12":
                fail("entry (%d,%d) is not 1 or 2" % (i, j))
            if rows[i][j] != rows[j][i]:
                fail("matrix is not symmetric at (%d,%d)" % (i, j))
    return s, t, n, rows, hashlib.sha256(raw).hexdigest()


def popcount(x):
    return bin(x).count("1")


def cliques(adj, k):
    """Count k-cliques; also return one of them and whether a (k+1)-clique exists."""
    n = len(adj)
    higher = [(~0 << (v + 1)) & ((1 << n) - 1) for v in range(n)]
    out = {"count": 0, "example": None, "bigger": False}
    stack = []

    def extend(cand, size):
        if size == k:
            out["count"] += 1
            if out["example"] is None:
                out["example"] = list(stack)
            if cand:
                out["bigger"] = True
            return
        need = k - size
        while cand and popcount(cand) >= need:
            low = cand & -cand
            v = low.bit_length() - 1
            cand ^= low
            stack.append(v)
            extend(cand & adj[v] & higher[v], size + 1)
            stack.pop()

    extend((1 << n) - 1, 0)
    return out


def refinement_classes(rows):
    """Colour refinement on the 2-coloured complete graph. Returns the number
    of classes after each round; n classes means no non-trivial
    colour-preserving automorphism exists."""
    n = len(rows)
    col = [rows[v].count("1") for v in range(n)]
    history = [len(set(col))]
    while True:
        sig = [(col[v], tuple(sorted((col[u], rows[v][u]) for u in range(n) if u != v)))
               for v in range(n)]
        ids = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [ids[s] for s in sig]
        if len(set(new)) == len(set(col)):
            return history
        history.append(len(set(new)))
        col = new


def hex_rows(rows):
    n = len(rows)
    pad = (-n) % 4
    out = []
    for r in rows:
        bits = "".join("1" if c == "1" else "0" for c in r) + "0" * pad
        out.append("%0*x" % (len(bits) // 4, int(bits, 2)))
    return out


def write_png(path, rows, circ, scale=6):
    """Adjacency matrix as a picture. Pairs coloured as in the circulant
    colouring C (bit masks in circ) are drawn light, the others dark."""
    n = len(rows)
    white = b"\xff\xff\xff"
    light = {"1": b"\xee\xa9\xa0", "2": b"\xd9\xe3\xf4"}
    dark = {"1": b"\x8e\x0f\x06", "2": b"\x08\x25\x6e"}
    raw = bytearray()
    for i, r in enumerate(rows):
        cells = []
        for j, c in enumerate(r):
            if c == "0":
                cells.append(white)
            else:
                same = (c == "1") == bool(circ[i] >> j & 1)
                cells.append((light if same else dark)[c])
        line = b"\x00" + b"".join(px * scale for px in cells)
        raw += line * scale

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    size = n * scale
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    open(path, "wb").write(png)


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    s, t, n, rows, digest = read_colouring(argv[1])
    red = [sum(1 << j for j in range(n) if rows[i][j] == "1") for i in range(n)]
    blue = [sum(1 << j for j in range(n) if rows[i][j] == "2") for i in range(n)]
    rdeg = [popcount(m) for m in red]
    print("sha256            %s" % digest)
    print("vertices          %d" % n)
    print("red edges         %d" % (sum(rdeg) // 2))
    print("blue edges        %d" % (n * (n - 1) // 2 - sum(rdeg) // 2))
    print("red degrees       %d..%d" % (min(rdeg), max(rdeg)))
    print("blue degrees      %d..%d" % (n - 1 - max(rdeg), n - 1 - min(rdeg)))
    print("red degree counts %s" % " ".join("%d:%d" % (d, rdeg.count(d)) for d in sorted(set(rdeg))))

    r = cliques(red, s - 1)
    b_blue = cliques(blue, t - 1)
    print("red K_%d           %d   (K_%d exists: %s)   example %s" %
          (s - 1, r["count"], s, r["bigger"], r["example"]))
    print("blue K_%d          %d   (K_%d exists: %s)   example %s" %
          (t - 1, b_blue["count"], t, b_blue["bigger"], b_blue["example"]))

    history = refinement_classes(rows)
    classes = history[-1]
    print("refinement        classes per round: %s -> automorphism group %s" %
          (" ".join(map(str, history)), "is trivial" if classes == n else "not determined by this test"))

    mono, dev_pairs, red_classes, table = 0, 0, 0, []
    for d in range(1, n // 2 + 1):
        k = sum(rows[i][(i + d) % n] == "1" for i in range(n))
        major_red = 2 * k > n
        off = n - k if major_red else k
        red_classes += major_red
        if off == 0:
            mono += 1
        else:
            dev_pairs += off
            table.append((d, "red" if major_red else "blue", off))
    print("cyclic structure  %d of %d distance classes are monochromatic; "
          "%d classes are mostly red, %d mostly blue" % (mono, n // 2, red_classes, n // 2 - red_classes))
    print("                  %d pairs differ from the majority colour of their class:" % dev_pairs)
    for d, colour, off in table:
        print("                    distance %2d (mostly %s): %d pairs" % (d, colour, off))

    # The circulant colouring C that takes the majority colour at every distance.
    red_dist = [d for d in range(1, n // 2 + 1)
                if 2 * sum(rows[i][(i + d) % n] == "1" for i in range(n)) > n]
    circ = [sum(1 << ((i + d) % n) | 1 << ((i - d) % n) for d in red_dist) for i in range(n)]
    circ_blue = [~circ[i] & ((1 << n) - 1) & ~(1 << i) for i in range(n)]
    d_ours = sum(popcount(red[x] ^ circ[x]) for x in range(n)) // 2
    c_red = cliques(circ, s)
    c_blue = cliques(circ_blue, t - 1)
    print("circulant C       red distances (%d): %s" % (len(red_dist), " ".join(map(str, red_dist))))
    print("                  our colouring differs from C in %d pairs" % d_ours)
    d_red = sum(popcount(red[x] & ~circ[x]) for x in range(n)) // 2
    print("                  of these, %d are red here and blue in C, and %d are blue here and red in C"
          % (d_red, d_ours - d_red))
    print("                  C has %d red K_%d; blue K_%d in C: %s" %
          (c_red["count"], s, t, "yes" if c_blue["bigger"] else "none"))

    if "--compare" in argv:
        # g510.148 from the data archive of Exoo and Tatarevic: 148 rows of
        # 0/1, where 0 is the K5-free colour (red) and 1 the K10-free colour.
        try:
            other = [ln for ln in open(argv[argv.index("--compare") + 1]).read().split("\n") if ln]
        except (OSError, UnicodeError, IndexError) as err:
            fail("cannot read the comparison file: %s" % err)
        m = len(other)
        if m != n - 1 or any(len(x) != m or set(x) - set("01") for x in other):
            fail("the comparison file is not %d rows of %d characters 0/1" % (n - 1, n - 1))
        hole = 88                       # their vertex i >= 88 is relabelled i + 1
        pos = [i if i < hole else i + 1 for i in range(m)]
        theirs = [0] * n
        for i in range(m):
            theirs[pos[i]] = sum(1 << pos[j] for j in range(m) if j != i and other[i][j] == "0")
        keep = ((1 << n) - 1) ^ (1 << hole)

        d_theirs = sum(popcount((theirs[x] ^ circ[x]) & keep) for x in range(n) if x != hole) // 2
        print("comparison        their colouring (their vertex i >= %d relabelled i + 1) differs from C,"
              % hole)
        print("                  with vertex %d deleted, in %d of %d pairs" % (hole, d_theirs, m * (m - 1) // 2))

        # Rotations and reflections v -> a*v + b (a = 1 or -1) of our labelling.
        best = None
        for a in (1, n - 1):
            for b in range(n):
                lab = [(a * v + b) % n for v in range(n)]
                mine = [0] * n
                for v in range(n):
                    mine[lab[v]] = sum(1 << lab[u] for u in range(n) if rows[v][u] == "1")
                diff = sum(popcount((mine[x] ^ theirs[x]) & keep) for x in range(n) if x != hole) // 2
                if a == 1 and b == 0:
                    print("                  same labels, our vertex %d deleted: %d pairs differ" % (hole, diff))
                if best is None or diff < best[0]:
                    best = (diff, a, b)
        diff, a, b = best
        print("                  best rotation or reflection: v -> %s%d mod %d, new label %d deleted: %d pairs differ"
              % ("v + " if a == 1 else "", b, n, hole, diff) if a == 1 else
              "                  best rotation or reflection: v -> %d - v mod %d, new label %d deleted: %d pairs differ"
              % (b, n, hole, diff))

    if "--write" in argv:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        hx = hex_rows(rows)
        # round trip
        for i, h in enumerate(hx):
            bits = bin(int(h, 16))[2:].zfill(len(h) * 4)[:n]
            if bits != "".join("1" if c == "1" else "0" for c in rows[i]):
                fail("hexadecimal encoding of row %d does not round-trip" % i)
        with open(os.path.join(root, "paper", "adjacency.tex"), "w") as f:
            f.write("% generated by tools/properties.py; do not edit\n")
            for i, h in enumerate(hx):
                f.write("\\makebox[2.2em][r]{\\texttt{%d}}\\texttt{~~%s}\\\\\n" % (i, h))
        write_png(os.path.join(root, "paper", "adjacency.png"), rows, circ)
        write_png(os.path.join(root, "docs", "adjacency.png"), rows, circ)
        print("wrote             paper/adjacency.tex, paper/adjacency.png, docs/adjacency.png")
    ok = not r["bigger"] and not b_blue["bigger"] and classes == n
    print("RESULT            %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
