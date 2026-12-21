# R(5,10) ≥ 150

This repository holds a colouring of the edges of the complete graph on 149 vertices in red and blue with no red K5 and no blue K10. It shows that the Ramsey number R(5,10) is at least 150. The lower bound in the survey of Radziszowski has been 149 since 2015 (Exoo and Tatarevic).

The repository also holds colourings for three more lower bounds: R(4,15) ≥ 164, R(7,13) ≥ 516 and R(10,12) ≥ 862. They are described [below](#three-more-bounds).

The colouring was found by computer search, starting from the colouring of K148 of Exoo and Tatarevic. The search used a combination of Artemis, the optimisation platform of TurinTech AI, and the optimisation technology of SimpleRose.

![Adjacency matrix of the colouring](docs/adjacency.png)

Row and column *i* are vertex *i*. Light red and light blue cells are red and blue edges that have the same colour in the nearest circulant colouring in this labelling of the vertices (the paper calls it C). The dark cells are the 262 pairs where the two differ: 111 are red here (dark red) and 151 are blue here (dark blue).

## Check it yourself

You need Python 3.8 or later. `make verify` also needs `make`, `sha256sum` and a C compiler (GCC or Clang).

```sh
make verify
```

This runs three programs on the colouring and compares the file checksums: a Python checker, a C checker, and a second C program that lists every clique with no pruning. Each takes about a second or less on this colouring. `make verify` then runs the same three programs on the colouring of K163 for R(4,15) ≥ 164, which takes about half a minute. You can also run them one at a time.

```sh
python3 verify/verify_ramsey.py graph/r5-10.g6 5 10
```

Its last lines include

```text
PASS: no red K5, no blue K10, so R(5,10) >= 150
```

```sh
cc -O2 -o verify/verify verify/verify.c
./verify/verify 5 10 graph/r5-10.g6
```

```text
graph/r5-10.g6: n=149 red_edges=4281 red_K5=no blue_K10=no -> GOOD
```

`python3 verify/verify_ramsey.py --selftest` checks the checker on small known cases, including graphs with a planted clique that it must reject.

## Independent checks

Seven programs have been run on the colouring, and all agree. Four are in this repository. Three were written by other people and share no code with ours: two checkers by J. A. Liu and the verification notebook published by Google Research with its own Ramsey bounds.

| Program | Written by | Method | Result |
|---|---|---|---|
| `verify/verify_ramsey.py` | authors | branch and bound, Python | PASS |
| `verify/verify.c` | authors | branch and bound, C | GOOD |
| `verify/enumerate.c` | authors | lists every clique, no pruning, C | PASS |
| `tools/properties.py` | authors | lists every red K4 and blue K9, Python | PASS |
| `check.c` | J. A. Liu | clique search on bitsets, C | VALID |
| `check_kj.py` with `kcheck.c` | J. A. Liu | clique search, Python and C | VALID |
| `verify_bounds.ipynb` | Google Research | igraph clique enumeration | PASSED |

[verify/CHECKS.md](verify/CHECKS.md) has the commands, the full output and the run time of each one, and the commits of the third-party code.

## The graph

| | |
|---|---|
| Vertices | 149 |
| Red edges | 4,281 |
| Blue edges | 6,745 |
| Red degrees | 55 to 60 |
| Blue degrees | 88 to 93 |
| Largest red clique | 4 vertices |
| Largest blue clique | 9 vertices |
| Red K4 | 42,565 |
| Blue K9 | 314,250 |
| Colour-preserving automorphisms | identity only |

`python3 tools/properties.py graph/r5-10.txt` computes every number in this table, and the K149 graph properties quoted in the papers, from the colouring file and prints them. `make check-properties` compares that output with the saved copy in `tools/expected-properties.txt`. The comparison with the colouring of Exoo and Tatarevic in the papers also needs their data file `g510.148`, from the data archive at <https://doi.org/10.37236/5254>, passed with `--compare`.

We found our colouring of K149 on 4 December 2026. The [timestamp records](timestamp/) cover a manifest containing the file digest on 4 December and the colouring file itself on 9 December. The manifest also lists unpublished files and is available from the authors on request.

## Files

| File | Contents |
|---|---|
| `graph/r5-10.txt` | The colouring as a 149 × 149 matrix. After a header line, character *j* of row *i* is `1` for a red edge, `2` for a blue edge and `0` on the diagonal. |
| `graph/r5-10.g6` | The red graph in graph6 format. The blue graph is its complement. |
| `graph/SHA256SUMS` | Checksums of the colouring files. |
| `graph/r4-15.g6`, `graph/r7-13.g6`, `graph/r10-12.g6` | The three further colourings, as red graphs in graph6 format. |
| `verify/verify_ramsey.py` | Python checker, standard library only. |
| `verify/verify.c` | C checker, written separately. |
| `verify/enumerate.c` | A second C program that lists every clique, with no pruning. |
| `verify/verify_par.c` | The search of `verify.c` run in parallel with OpenMP, for the colourings of K515 and K861. |
| `verify/verify_par-as-run.c` | The earlier version of `verify_par.c` that made the timed runs on K515 and K861. `verify/CHECKS.md` gives the difference. |
| `verify/CHECKS.md` | Every check that was run, with commands, timings, output where recorded, and the check of A. Russell's colouring. |
| `tools/g6_to_txt.py` | Writes a graph6 file in the text format, which `enumerate.c` and `verify_par.c` read. |
| `tools/properties.py` | Computes the graph properties in Table 1 and Remark 1 of `paper/r510.pdf` from the colouring and regenerates the appendix and figure. |
| `tools/expected-properties.txt` | The saved output of that script, used by `make check-properties`. |
| `paper/` | The two papers, LaTeX source and PDF: `r510` on R(5,10) ≥ 150 and `ramsey4` on all four bounds. |
| `docs/` | A page that draws the graph and runs the check in the browser. |
| `timestamp/` | Signed tokens and Bitcoin-anchored receipts. Those of 9 December 2026 are of the colouring file itself. Those of 4 December 2026 are of a manifest that records its digest; the manifest is not published. The note in that folder says how to check each one. |

SHA-256 of `graph/r5-10.txt`:

```text
2b258cc8976d10b72fa89a22943cc6b66549429dbb6b8aa1e5742c1e62a1a312
```

## View the graph in a browser

```sh
python3 -m http.server --directory docs 8000
```

Then open <http://localhost:8000>. The page draws the adjacency matrix and a circular view, highlights a largest red and a largest blue clique, and can run the full check in the browser.

## Papers

[paper/r510.pdf](paper/r510.pdf), dated 9 December 2026, is the original note on R(5,10) ≥ 150.

[*Lower bounds for four classical Ramsey numbers*](paper/ramsey4.pdf) (19 December 2026) covers this colouring and the three below. The [LaTeX source](paper/ramsey4.tex) is included.

To rebuild both, run `make paper` (needs LaTeX with `latexmk`).

## Three more bounds

These colourings show three more lower bounds. Each file holds the red graph in graph6 format, and the blue graph is its complement.

| Bound | Vertices | Red edges | File | Previous bound |
|---|---|---|---|---|
| R(4,15) ≥ 164 | 163 | 3,856 | [`graph/r4-15.g6`](graph/r4-15.g6) | 163, Google Research |
| R(7,13) ≥ 516 | 515 | 45,109 | [`graph/r7-13.g6`](graph/r7-13.g6) | 513, Google Research |
| R(10,12) ≥ 862 | 861 | 170,213 | [`graph/r10-12.g6`](graph/r10-12.g6) | 859, A. Russell |

They were also found by computer search, with the same combination of Artemis and the optimisation technology of SimpleRose. All three were posted on [Leaps in Bounds](https://leapsinbounds.org/) on 13 December 2026, as the certificates `ramsey-4-15-lower-164`, `ramsey-7-13-lower-516` and `ramsey-10-12-lower-862`; the files here are identical to them. The four colourings are also archived on Zenodo, <https://doi.org/10.5281/zenodo.25417645>. The paper [paper/ramsey4.pdf](paper/ramsey4.pdf) describes all four.

W. Mitchell independently posted R(10,12) ≥ 862, with a different colouring of K861 and a Lean 4 proof, on 16 December 2026 (<https://doi.org/10.5281/zenodo.25281523>), three days after ours appeared on Leaps in Bounds.

`make verify` checks the colouring of K163 with the three programs above. The two large colourings take much longer: `make verify-large` checks them with `verify/verify_par.c` on all cores (it needs a C compiler with OpenMP, such as GCC). The timed runs used an earlier version of that file, kept as `verify/verify_par-as-run.c`; on 64 threads of an AMD EPYC 7V13 their blue searches took 1533 s for K515 and 521 s for K861. A. Russell's checker `checker_bb.cpp` also confirms all three. [verify/CHECKS.md](verify/CHECKS.md) has the details.

## Licence

The code (checkers, scripts and the viewer page) is under the Apache License 2.0, in [LICENSE](LICENSE). The colourings and the papers are under Creative Commons Attribution 4.0, in [LICENSE-CC-BY-4.0](LICENSE-CC-BY-4.0). [NOTICE](NOTICE) lists which files fall under which, and the few files covered by neither. If you use these colourings, please cite the paper.

## Authors

Leslie Kanthan and Mike Basios (TurinTech AI), Greg Lavender (University of Cambridge), Carl Ledbetter (SimpleRose).

## An independent colouring

On 8 December 2026, A. Russell [posted](https://github.com/AlexxRussell/ramsey-lower-bounds/commit/0290c21ef1e17b917bb46c6715511ab840a4472d) a different colouring of K149 that also proves R(5,10) ≥ 150. Russell’s graph has 4,324 red edges and [ours](graph/r5-10.g6) has 4,281, so no relabelling of the vertices can turn one into the other.

[Russell’s graph in graph6 format](https://github.com/AlexxRussell/ramsey-lower-bounds/blob/0290c21ef1e17b917bb46c6715511ab840a4472d/R5_10_K149.g6) · [Text format](https://github.com/AlexxRussell/ramsey-lower-bounds/blob/0290c21ef1e17b917bb46c6715511ab840a4472d/R5_10_K149.txt) · [Our verification results](verify/CHECKS.md#a-russells-colouring)
