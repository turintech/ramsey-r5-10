# Checks run on the colourings

Most of this file is about the colouring of K149, which shows R(5,10) ≥ 150. The checks of the three further colourings are in the last two sections: [K163](#the-colouring-of-k163-r415--164), and [K515 and K861](#the-colourings-of-k515-and-k861-r713--516-and-r1012--862).

Seven programs were run on the colouring on 9 December 2026. Four are in this repository. Three were written by other people, with no involvement from the authors of this colouring, and are not copied here. All seven agree: there is no red K5 and no blue K10.

| # | Program | Written by | Language | Method | Reads | Result | Time |
|---|---|---|---|---|---|---|---|
| 1 | `verify/verify_ramsey.py` | authors | Python | branch and bound with a colouring bound | graph6 or text | PASS | 0.47 s |
| 2 | `verify/verify.c` | authors | C | branch and bound with a colouring bound | graph6 | GOOD | 0.02 s |
| 3 | `verify/enumerate.c` | authors | C | lists every clique, no pruning | text | PASS | 0.20 s |
| 4 | `tools/properties.py` | authors | Python | lists every red K4 and blue K9, checks none extends | text | PASS | 7 s |
| 5 | `checkers/check.c` | J. A. Liu | C | clique search on bitsets | graph6 | VALID | 0.06 s |
| 6 | `checkers/check_kj.py` with `kcheck.c` | J. A. Liu | Python and C | clique search, optionally in parts | graph6 | VALID | 0.05 s |
| 7 | `verify_bounds.ipynb` | Google Research | Python with igraph | igraph's clique enumeration | 0/1 matrix | PASSED | 0.19 s |

Programs 1 to 6 ran on one core of an AMD Ryzen 9 9950X with GCC 14.2.0 and Python 3.12.3. Program 7 ran on one core of an AMD Ryzen 9 5900X with Python 3.8.10 and igraph 0.11.8.

Programs 1 and 2 use the same idea in two languages. Program 3 uses no bounding at all, so a mistake in the bounding logic of 1 and 2 would not affect it. Programs 5 to 7 share no code with ours.

## Output of each program

### 1. `verify/verify_ramsey.py`

```sh
python3 verify/verify_ramsey.py graph/r5-10.g6 5 10
```

```text
file    graph/r5-10.g6
sha256  d566b5e9483fdc602e3b27f2de27d81324fdd7f25849c554dfad55cfae5974e8 (matches SHA256SUMS)
graph   n = 149 vertices, 4281 red edges
red K5 (clique)              none
blue K10 (independent set)   none
PASS: no red K5, no blue K10, so R(5,10) >= 150
time    0.47 s
```

The same command on `graph/r5-10.txt` gives the same PASS line.

### 2. `verify/verify.c`

```sh
cc -O2 -o verify/verify verify/verify.c
./verify/verify 5 10 graph/r5-10.g6
```

```text
graph/r5-10.g6: n=149 red_edges=4281 red_K5=no blue_K10=no -> GOOD
```

### 3. `verify/enumerate.c`

```sh
cc -O2 -o verify/enumerate verify/enumerate.c
./verify/enumerate graph/r5-10.txt
```

```text
vertices 149, red edges 4281, blue edges 6745
red cliques by size: K1=149 K2=4281 K3=28826 K4=42565 K5=0
blue cliques by size: K1=149 K2=6745 K3=123947 K4=1044301 K5=4292959 K6=8779799 K7=8625242 K8=3499249 K9=314250 K10=0
RESULT: red K5 none, blue K10 none -> PASS
```

### 4. `tools/properties.py`

```sh
python3 tools/properties.py graph/r5-10.txt
```

The full output is saved in `tools/expected-properties.txt`. The lines on cliques are

```text
red K_4           42565   (K_5 exists: False)   example [0, 1, 8, 9]
blue K_9          314250   (K_10 exists: False)   example [0, 2, 4, 21, 23, 40, 42, 77, 80]
RESULT            PASS
```

### 5 and 6. J. A. Liu's checkers

Repository <https://github.com/jamesal1/ramsey_records>, commit `ecaaf5d073579d0608ce933a9a4d88c73d5528a6`, folder `checkers`. Run from a checkout of that repository, with `r5-10.g6` copied into it.

```sh
cc -O2 -o check checkers/check.c
./check r5-10.g6 K5 K10
```

```text
checker: check.c (bitset clique search; J_s via (s-2)-clique with 2 common neighbours)
file: r5-10.g6
vertices: 149
edges: 4281
G contains K5: no
complement contains K10: no
result: VALID
proves: R(K5, K10) >= 150
```

```sh
mkdir -p build
cc -O3 -o build/kcheck checkers/kcheck.c
python3 checkers/check_kj.py r5-10.g6 K5 K10 --jobs 1
```

```text
checker: check_kj.py (kcheck.c / jcheck.c)
graph: r5-10.g6, n=149, 4281 edges; G must avoid K5, the complement K10
mode: plain kcheck.c in 1 parts
n=149 part 0/1: no K5 in the graph, no K10 in the complement
result: VALID
```

### 7. Google Research's verification notebook

Repository <https://github.com/google-research/google-research>, commit `0d94f8c4d92678ce5f7a0eacae725f79174cfb03`, file `ramsey_number_bounds/improved_bounds/verify_bounds.ipynb`. The notebook checks every file in its folder whose name has the form `R(r, s) >= n.txt` and holds a 0/1 adjacency matrix in square brackets. We wrote the red graph in that format under the name `R(5, 10) >= 150.txt` and ran the notebook's code cell unchanged, with igraph installed.

To write the file from this repository:

```sh
python3 - <<'PY'
rows = [l for l in open("graph/r5-10.txt").read().split("\n")[1:] if l]
with open("R(5, 10) >= 150.txt", "w") as f:
    f.write("[" + "\n ".join("[" + " ".join("1" if c == "1" else "0" for c in r) + "]" for r in rows) + "]\n")
PY
```

Copy the pinned `verify_bounds.ipynb` next to `R(5, 10) >= 150.txt` in an otherwise empty folder. With igraph installed, open the notebook with that folder as its working directory and run its last code cell.

Output of the notebook's code:

```text
--- Verifying R(5, 10) >= 150.txt ---
  Claim: R(5, 10) >= 150
  Expected number of vertices: 149
  OK: Graph has 149 vertices
  OK: No 5-cliques found
  OK: No independent set of size 10 found
  PASSED ✓

==================================================
ALL CLAIMS VERIFIED SUCCESSFULLY ✓
```

## A. Russell's colouring

A. Russell posted a different colouring of K149 on 8 December 2026: repository <https://github.com/AlexxRussell/ramsey-lower-bounds>, commit `0290c21ef1e17b917bb46c6715511ab840a4472d`, file `R5_10_K149.g6` (the red graph in graph6 format, as here). Its SHA-256 is `c745fdf3ba240dee0a0e70245a6d539d8922ddaaf6f1a536aa29aa378eab87ab`. Our two checkers accept it:

```sh
python3 verify/verify_ramsey.py R5_10_K149.g6 5 10
./verify/verify 5 10 R5_10_K149.g6
```

```text
PASS: no red K5, no blue K10, so R(5,10) >= 150
R5_10_K149.g6: n=149 red_edges=4324 red_K5=no blue_K10=no -> GOOD
```

It has 4,324 red edges and the colouring in this repository has 4,281, so the two are not isomorphic.

## The colouring of K163: R(4,15) ≥ 164

The file is `graph/r4-15.g6`, the red graph in graph6 format. Four programs were run on it on 19 December 2026, and all report no red K4 and no blue K15.

| # | Program | Written by | Reads | Result | Time |
|---|---|---|---|---|---|
| 1 | `verify/verify.c` | authors | graph6 | GOOD | 0.4 s |
| 2 | `verify/verify_ramsey.py` | authors | graph6 | PASS | 5.9 s |
| 3 | `verify/enumerate.c` | authors | text | PASS | 21 s |
| 4 | `checker_bb.cpp`, 4 threads | A. Russell | graph6 | no red K4, no blue K15 | 39 ms |

Programs 1 to 3 ran on one core of an AMD Ryzen 9 9950X with GCC 14.2.0 and Python 3.12.3, and program 4 on four threads of the same machine. Programs 1 to 3 are in this repository and `make verify` runs all three, so these runs can be repeated from the repository alone. Program 4 shares no code with ours and is not copied here.

`enumerate.c` reads the text format, so `make verify` first writes `build/r4-15.txt` from the graph6 file with `tools/g6_to_txt.py`. That script decodes graph6 with its own code, not the decoder of `verify_ramsey.py`, and on `graph/r5-10.g6` it reproduces `graph/r5-10.txt` byte for byte. The red edge count printed by `enumerate.c` agrees with the one `verify.c` reads from the graph6 file.

### 1. `verify/verify.c`

```sh
./verify/verify 4 15 graph/r4-15.g6
```

```text
graph/r4-15.g6: n=163 red_edges=3856 red_K4=no blue_K15=no -> GOOD
```

### 2. `verify/verify_ramsey.py`

```sh
python3 verify/verify_ramsey.py graph/r4-15.g6 4 15
```

```text
file    graph/r4-15.g6
sha256  193c7fc184dd3e69aaceca44e2ccda03697448eb09a118ee2c423dcd7f819c5c (matches SHA256SUMS)
graph   n = 163 vertices, 3856 red edges
red K4 (clique)              none
blue K15 (independent set)   none
PASS: no red K4, no blue K15, so R(4,15) >= 164
time    5.94 s
```

### 3. `verify/enumerate.c`

```sh
mkdir -p build
python3 tools/g6_to_txt.py graph/r4-15.g6 4 15 > build/r4-15.txt
./verify/enumerate build/r4-15.txt
```

```text
vertices 163, red edges 3856, blue edges 9347
red cliques by size: K1=163 K2=3856 K3=14486 K4=0
blue cliques by size: K1=163 K2=9347 K3=253950 K4=3695390 K5=30726941 K6=151411535 K7=450528665 K8=813519623 K9=884050703 K10=564337302 K11=201910155 K12=37204434 K13=3025218 K14=77798 K15=0
RESULT: red K4 none, blue K15 none -> PASS
```

So there are 14,486 red triangles and 77,798 blue K14, and no red K4 or blue K15.

### 4. A. Russell's `checker_bb.cpp`

Repository <https://github.com/AlexxRussell/ramsey-lower-bounds>, commit `c4c84ccbc4fee09333b858b1fd1617c47d703136`, file `check/checker_bb.cpp`, an exact branch and bound checker. It was run in its exhaustive mode (`FULL_EXACT`), without symmetry assumptions, on 4 threads. It found no red K4 and no blue K15; its blue search visited 947,912 nodes, and the run took 39 ms. From a checkout of that commit, with `r4-15.g6` copied into it, build it and run it on each colour (colour 1 is red, colour 2 is blue). It prints `STATUS=FREE` when there is no clique of the target size.

```sh
g++ -O3 -std=c++20 -pthread -o checker_bb check/checker_bb.cpp
./checker_bb r4-15.g6 --color 1 --target 4 --threads 4
./checker_bb r4-15.g6 --color 2 --target 15 --threads 4
```

## The colourings of K515 and K861: R(7,13) ≥ 516 and R(10,12) ≥ 862

The files are `graph/r7-13.g6` and `graph/r10-12.g6`. Two programs that share no code searched both colours of each in full, and both report no red K7 and no blue K13 for K515, and no red K10 and no blue K12 for K861. Both were run on 9 December 2026 on 64 threads of an AMD EPYC 7V13, built with GCC 12.4.0. The times below are those in Table 3 of the paper `paper/ramsey4.pdf`.

| Colouring | Program | Written by | Red search | Blue search |
|---|---|---|---|---|
| K515 | `verify/verify_par-as-run.c` | authors | under 0.1 s | 1533 s |
| K515 | `checker_bb.cpp` | A. Russell | 0.02 s | 1800 s |
| K861 | `verify/verify_par-as-run.c` | authors | 3.1 s | 521 s |
| K861 | `checker_bb.cpp` | A. Russell | 2.9 s | 779 s |

`checker_bb.cpp` is A. Russell's checker at the commit given above, run in its exhaustive mode without symmetry assumptions, with the same commands as for K163 and `--threads 64`. Its blue search visited 331,840,756,290 nodes for K515 and 195,488,077,862 nodes for K861.

### `verify_par.c` and the file that made the timed runs

`verify_par` is a parallel version of the search in `verify.c`. The first two levels of the search tree are split into independent tasks that OpenMP runs on all cores, and every task runs to the end, so the node counts do not depend on the number of threads. It reads the text format.

The runs above used `verify/verify_par-as-run.c`, kept here byte for byte (SHA-256 `c6fbe84dcd63b57046adbde6cdbc37b8cd7c13affc1104933fb5eab49507504d`). A later review found that its task clause `shared(g)` is undefined behaviour in OpenMP: `g` is a parameter of `split`, which returns without waiting for the tasks it creates, so a task can read `g` after that stack frame is gone. `verify/verify_par.c` (SHA-256 `0ef2547816c4ec0588bbd55c4502278b055e81c2b1fb964eb5dfff06ec642d84`) is the same file with that clause fixed, plus three small changes from the same review:

```diff
-    #pragma omp task firstprivate(next) shared(g)
+    #pragma omp task firstprivate(g, next, need, depth)
+  char fmt[32];
+  snprintf(fmt, sizeof fmt, " %%%ds", MAXN + 2);
-    if (fscanf(f, " %1030s", row) != 1 || (int)strlen(row) != n) {
+    if (fscanf(f, fmt, row) != 1 || (int)strlen(row) != n) {
-  if (fscanf(f, " %1030s", row) == 1) { printf("ERROR: extra data after row %d\nFAIL\n", n - 1); return 1; }
+  if (fscanf(f, fmt, row) == 1) { printf("ERROR: extra data after row %d\nFAIL\n", n - 1); return 1; }
```

The `fmt` change makes the width of a row read follow `MAXN`. It was fixed at 1030 characters, which is right for the default `MAXN` of 1024, so at the default nothing changes. The other two changes are in the header comment: the usage example now names `build/r7-13.txt`, and the note on the exit code covers the one-colour mode. `diff verify/verify_par-as-run.c verify/verify_par.c` shows all of it.

The fixed file was not run again on K515 and K861. That is deliberate: we are not making further exhaustive runs on the two large colourings. Their results are confirmed independently by A. Russell's `checker_bb.cpp` in the table above. On 19 December 2026 both files were built with `cc -O3 -fopenmp` (GCC 14.2.0) and run on K149 and K163 with 1, 4 and 16 threads. Both gave the same output and the same node counts in every run, apart from the times:

```text
graph n = 149, 4281 red edges, 6745 blue edges
red   K5   none    nodes 4950
blue  K10  none    nodes 174430
PASS: no red K5, no blue K10, so R(5,10) >= 150

graph n = 163, 3856 red edges, 9347 blue edges
red   K4   none    nodes 1693
blue  K15  none    nodes 1519142
PASS: no red K4, no blue K15, so R(4,15) >= 164
```

CI builds `verify_par.c` and runs it on K149 and K163.

### Running `verify_par` on K515 and K861

This is a long run (the times above are for 64 threads), so `make verify` leaves it out and CI does not run it:

```sh
make verify-large
```

It checks the file digests, writes `build/r7-13.txt` and `build/r10-12.txt` with `tools/g6_to_txt.py`, builds `verify/verify_par` from `verify/verify_par.c` with `cc -O3 -fopenmp`, and runs

```sh
./verify/verify_par 7 13 build/r7-13.txt
./verify/verify_par 10 12 build/r10-12.txt
```

`OMP_NUM_THREADS` sets the number of threads. Each run prints the search nodes and time for each colour. The two runs end with, respectively,

```text
PASS: no red K7, no blue K13, so R(7,13) >= 516
PASS: no red K10, no blue K12, so R(10,12) >= 862
```
