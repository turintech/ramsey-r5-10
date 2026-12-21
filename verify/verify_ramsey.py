#!/usr/bin/env python3
"""verify_ramsey.py: exact check of a Ramsey lower-bound witness. Python 3.8+, standard library only.

A graph G on n vertices is a witness for R(s,t) >= n+1 when G has no clique of size s
(no "red K_s") and no independent set of size t (no "blue K_t", i.e. no K_t in the complement).

  python3 verify_ramsey.py r5-10.g6 5 10          # PASS means R(5,10) >= 150
  python3 verify_ramsey.py FILE s t --count       # also print search-node counts
  python3 verify_ramsey.py --selftest             # check the checker on known cases

FILE is graph6 (McKay's format, red graph) or a matrix: a first line "n" (or "ramsey 2 s t n"),
then n rows of n digits, 0 on the diagonal, 1 = red edge, 2 = blue edge.
Exit code 0 on PASS, 1 on FAIL.
"""
import hashlib, itertools, os, random, sys, time

def parse_graph6(text):
    """Decode graph6 exactly as in McKay's formats.txt. Returns (n, adj) with adj[v] an int bitset."""
    s = text.strip()
    if s.startswith(">>graph6<<"):
        s = s[10:]
    b = [ord(c) - 63 for c in s]
    if any(x < 0 or x > 63 for x in b):
        raise ValueError("not graph6: byte outside 63..126")
    if b[0] < 63:                                   # n <= 62: one byte
        n, b = b[0], b[1:]
    elif b[1] < 63:                                 # n <= 258047: 126 then three 6-bit bytes
        n, b = (b[1] << 12) | (b[2] << 6) | b[3], b[4:]
    else:                                           # larger n: 126 126 then six bytes
        n = 0
        for x in b[2:8]:
            n = (n << 6) | x
        b = b[8:]
    need = n * (n - 1) // 2
    if len(b) != (need + 5) // 6:
        raise ValueError("graph6 length does not match n = %d" % n)
    adj, k = [0] * n, 0
    for j in range(1, n):                           # upper triangle, column by column:
        for i in range(j):                          # x(0,1) x(0,2) x(1,2) x(0,3) ...
            if (b[k // 6] >> (5 - k % 6)) & 1:      # most significant bit of each byte first
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            k += 1
    return n, adj

def parse_matrix(text):
    lines = text.split()
    if lines[0] == "ramsey":                        # matrix layout with a "ramsey 2 s t n" header
        lines = lines[4:]
    n, rows = int(lines[0]), lines[1:]
    if len(rows) != n or any(len(r) != n for r in rows):
        raise ValueError("matrix is not n x n")
    adj = [0] * n
    for i in range(n):
        for j in range(n):
            c = rows[i][j]
            if (i == j) != (c == "0") or c not in "012" or c != rows[j][i]:
                raise ValueError("not a symmetric 2-colouring at (%d,%d)" % (i, j))
            if c == "1":
                adj[i] |= 1 << j
    return n, adj

def complement(n, adj):
    full = (1 << n) - 1
    return [full & ~adj[v] & ~(1 << v) for v in range(n)]

def find_clique(adj, cand, k, count):
    """Return a list of k vertices of `cand` (a bitset) forming a clique in adj, or None if none exists.
    Exhaustive branch and bound. Greedy colouring of the candidates gives an upper bound: a clique uses
    at most one vertex per colour class, so a branch whose candidates need fewer than k colours is cut."""
    count[0] += 1
    if k == 0:
        return []
    order, rest, c = [], cand, 0
    while rest:                                     # colour classes are independent sets
        c += 1
        q = rest
        while q:
            v = (q & -q).bit_length() - 1           # lowest vertex still uncoloured in this class
            q &= ~adj[v] & ~(1 << v)
            rest &= ~(1 << v)
            order.append((v, c))
    for v, cv in reversed(order):                   # highest colour first
        if cv < k:                                  # cand now fits in cv < k classes: no k-clique
            return None
        sub = find_clique(adj, cand & adj[v], k - 1, count)
        if sub is not None:
            return [v] + sub
        cand &= ~(1 << v)                           # every k-clique through v has been ruled out
    return None

def is_clique(adj, vs):
    return all(adj[a] >> b & 1 for a, b in itertools.combinations(vs, 2))

def check(n, red, s, t):
    """Return (bad_red, bad_blue, red_nodes, blue_nodes): bad_* is an offending vertex set or None."""
    full, rc, bc = (1 << n) - 1, [0], [0]
    bad_red = find_clique(red, full, s, rc)
    blue = complement(n, red)
    bad_blue = find_clique(blue, full, t, bc)
    for vs, g in ((bad_red, red), (bad_blue, blue)):    # re-check any reported set pair by pair
        assert vs is None or is_clique(g, vs)
    return bad_red, bad_blue, rc[0], bc[0]

def sha256_status(path, digest):
    for sums in (os.path.join(os.path.dirname(os.path.abspath(path)), "SHA256SUMS"), "SHA256SUMS"):
        if os.path.isfile(sums):
            for line in open(sums):
                parts = line.split()
                if len(parts) == 2 and os.path.basename(parts[1].lstrip("*")) == os.path.basename(path):
                    return "matches SHA256SUMS" if parts[0] == digest else "DOES NOT MATCH SHA256SUMS"
            return "not listed in SHA256SUMS"
    return "no SHA256SUMS found next to the file"

def main(path, s, t, show_count):
    data = open(path, "rb").read()
    digest = hashlib.sha256(data).hexdigest()
    print("file    %s\nsha256  %s (%s)" % (path, digest, sha256_status(path, digest)))
    text = data.decode("ascii")
    n, red = parse_matrix(text) if text.split()[0].isdigit() or text.startswith("ramsey") else parse_graph6(text)
    print("graph   n = %d vertices, %d red edges" % (n, sum(bin(a).count("1") for a in red) // 2))
    t0 = time.time()
    bad_red, bad_blue, rn, bn = check(n, red, s, t)
    secs = time.time() - t0
    for name, vs, k, nodes in (("red K%d (clique)" % s, bad_red, s, rn), ("blue K%d (independent set)" % t, bad_blue, t, bn)):
        print("%-28s %s%s" % (name, "FOUND on vertices " + str(sorted(vs)) if vs else "none",
                               "  [%d search nodes]" % nodes if show_count else ""))
    ok = bad_red is None and bad_blue is None
    print(("PASS: no red K%d, no blue K%d, so R(%d,%d) >= %d" % (s, t, s, t, n + 1)) if ok else "FAIL")
    print("time    %.2f s" % secs)
    return ok

def selftest():
    def graph(n, edges):
        adj = [0] * n
        for a, b in edges:
            adj[a] |= 1 << b; adj[b] |= 1 << a
        return adj
    def passes(n, adj, s, t):
        r, b, _, _ = check(n, adj, s, t)
        return r is None and b is None
    def to_graph6(n, adj):                          # small encoder, for a round trip test only
        bits = [adj[i] >> j & 1 for j in range(1, n) for i in range(j)]
        bits += [0] * (-len(bits) % 6)
        head = [n] if n < 63 else [63, n >> 12 & 63, n >> 6 & 63, n & 63]
        body = [int("".join(map(str, bits[i:i + 6])), 2) for i in range(0, len(bits), 6)]
        return "".join(chr(x + 63) for x in head + body)
    results = []
    def test(name, ok):
        results.append(ok); print("%-62s %s" % (name, "ok" if ok else "FAILED"))
    test("graph6: 'DQc' is n=5 with edges 0-2 0-4 1-3 3-4 (formats.txt)", parse_graph6("DQc") == (5, graph(5, [(0, 2), (0, 4), (1, 3), (3, 4)])))
    rnd = random.Random(1)
    g = graph(100, [(a, b) for a in range(100) for b in range(a + 1, 100) if rnd.random() < 0.5])
    test("graph6: round trip, n=100 (four-byte header)", parse_graph6(to_graph6(100, g)) == (100, g))
    test("C5 passes R(3,3) >= 6", passes(5, graph(5, [(i, (i + 1) % 5) for i in range(5)]), 3, 3))
    pairs = list(itertools.combinations(range(6), 2))
    test("all 2^15 graphs on 6 vertices fail R(3,3)", not any(
        passes(6, graph(6, [p for i, p in enumerate(pairs) if m >> i & 1]), 3, 3) for m in range(1 << 15)))
    squares = {x * x % 17 for x in range(1, 17)}
    paley = graph(17, [(a, b) for a in range(17) for b in range(a + 1, 17) if (b - a) % 17 in squares])
    test("Paley graph on 17 vertices passes R(4,4) >= 18", passes(17, paley, 4, 4))
    k4 = graph(17, [(a, b) for a in range(17) for b in range(a + 1, 17)
                    if (b - a) % 17 in squares or (a in (0, 1, 2, 4) and b in (0, 1, 2, 4))])
    test("Paley 17 with a planted K4 fails (red K4 found)", check(17, k4, 4, 4)[0] is not None)
    hole = [x & ~sum(1 << u for u in (0, 3, 6, 9)) if v in (0, 3, 6, 9) else x for v, x in enumerate(paley)]
    test("Paley 17 with a planted independent 4-set fails (blue K4)", check(17, hole, 4, 4)[1] is not None)
    print("SELFTEST " + ("PASS" if all(results) else "FAIL"))
    return all(results)

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    if len(args) != 3:
        sys.exit(__doc__)
    try:
        s_arg, t_arg = int(args[1]), int(args[2])
        if s_arg < 2 or t_arg < 2:
            raise ValueError("s and t must be at least 2")
        ok = main(args[0], s_arg, t_arg, "--count" in sys.argv)
    except (ValueError, IndexError, OSError, UnicodeError) as err:
        print("ERROR: %s" % err)
        print("FAIL")
        sys.exit(1)
    sys.exit(0 if ok else 1)
