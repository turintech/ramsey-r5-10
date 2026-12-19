/* Exact check for large colourings, run in parallel.
 *
 * Reads a colouring in the text format of this repository (a header line
 * "ramsey 2 <s> <t> <n>" or just "<n>", then n rows of n digits: 0 on the diagonal,
 * 1 red, 2 blue) and decides, for each colour, whether it contains a clique of the forbidden size.
 * The search is the bitset branch and bound of verify.c (greedy-colouring bound).
 * The first two levels of the search tree are split into independent subproblems
 * (set SPLIT_DEPTH to change the number of levels) and OpenMP runs them on all cores.
 * Every subproblem is run to the end, so the node count does not depend on the number
 * of threads.
 *
 *   cc -O3 -fopenmp -o verify_par verify_par.c
 *   ./verify_par 7 13 ../build/r7-13.txt       (no red K_7, no blue K_13)
 *   ./verify_par 7 13 ../build/r7-13.txt red   (one colour only: red or blue)
 *
 * Prints the number of search nodes and the time for each colour, then PASS or FAIL.
 * Exit code 0 iff no forbidden clique is found in the colour(s) checked. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _OPENMP
#include <omp.h>
#endif

#ifndef MAXN
#define MAXN 1024                 /* largest n accepted; a multiple of 64 */
#endif
#define W (MAXN / 64)
typedef struct { uint64_t w[W]; } set;

static int n, words;
static set red[MAXN], blue[MAXN];

static int empty(const set *s) {
  uint64_t x = 0;
  for (int k = 0; k < words; k++) x |= s->w[k];
  return !x;
}
static void add(set *s, int v) { s->w[v >> 6] |= 1ULL << (v & 63); }
static void del(set *s, int v) { s->w[v >> 6] &= ~(1ULL << (v & 63)); }
static int lowest(const set *s) {
  for (int k = 0; k < words; k++) if (s->w[k]) return k * 64 + __builtin_ctzll(s->w[k]);
  return -1;
}

/* Greedy colouring of cand in graph g. Fills order[] and col[] (colour classes are
 * numbered from 1, in non-decreasing order) and returns the number of vertices. */
static int colour_sort(const set *g, const set *cand, int *order, int *col) {
  int m = 0, c = 0;
  set rest = *cand;
  while (!empty(&rest)) {
    c++;
    set q = rest;
    while (!empty(&q)) {
      int v = lowest(&q);
      for (int k = 0; k < words; k++) q.w[k] &= ~g[v].w[k];
      del(&q, v); del(&rest, v);
      order[m] = v; col[m] = c; m++;
    }
  }
  return m;
}

/* 1 iff cand contains a clique of `need` vertices in graph g. Counts nodes. */
static int has_clique(const set *g, set cand, int need, uint64_t *nodes) {
  (*nodes)++;
  if (need <= 0) return 1;
  int order[MAXN], col[MAXN];
  int m = colour_sort(g, &cand, order, col);
  for (int i = m - 1; i >= 0; i--) {
    if (col[i] < need) return 0;
    int v = order[i];
    set next;
    for (int k = 0; k < words; k++) next.w[k] = cand.w[k] & g[v].w[k];
    if (has_clique(g, next, need - 1, nodes)) return 1;
    del(&cand, v);
  }
  return 0;
}

static double now(void) {
  struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
  return t.tv_sec + t.tv_nsec * 1e-9;
}

static uint64_t total_nodes;
static int found_flag;

/* Like has_clique, but the branches of the first `depth` levels become OpenMP tasks.
 * Every task runs to the end; the node counts are added up. */
static void split(const set *g, set cand, int need, int depth) {
  if (depth == 0 || need <= 1) {
    uint64_t local = 0;
    int hit = has_clique(g, cand, need, &local);
    #pragma omp atomic
    total_nodes += local;
    if (hit) {
      #pragma omp atomic write
      found_flag = 1;
    }
    return;
  }
  #pragma omp atomic
  total_nodes += 1;
  int order[MAXN], col[MAXN];
  int m = colour_sort(g, &cand, order, col);
  for (int i = m - 1; i >= 0; i--) {
    if (col[i] < need) break;
    int v = order[i];
    set next;
    for (int k = 0; k < words; k++) next.w[k] = cand.w[k] & g[v].w[k];
    #pragma omp task firstprivate(g, next, need, depth)
    split(g, next, need - 1, depth - 1);
    del(&cand, v);
  }
}

/* Searches the whole of graph g for a clique of `need` vertices. */
static int search(const set *g, int need, const char *name, int depth) {
  set all; memset(&all, 0, sizeof all);
  for (int v = 0; v < n; v++) add(&all, v);
  total_nodes = 0; found_flag = 0;
  double t0 = now();
  #pragma omp parallel
  #pragma omp single
  split(g, all, need, depth);
  printf("%-5s K%-3d %s   nodes %llu   %.1f s\n", name, need, found_flag ? "FOUND" : "none ",
         (unsigned long long)total_nodes, now() - t0);
  fflush(stdout);
  return found_flag;
}

int main(int argc, char **argv) {
  if (argc < 4 || atoi(argv[1]) < 2 || atoi(argv[2]) < 2) {
    fprintf(stderr, "usage: %s S T FILE [red|blue]\n", argv[0]); return 2;
  }
  int s = atoi(argv[1]), t = atoi(argv[2]);
  const char *path = argv[3], *only = argc > 4 ? argv[4] : NULL;
  FILE *f = fopen(path, "r");
  if (!f) { printf("ERROR: cannot open %s\nFAIL\n", path); return 1; }
  char head[128];
  if (!fgets(head, sizeof head, f)) { printf("ERROR: empty file\nFAIL\n"); return 1; }
  int colours, hs, ht;
  if (sscanf(head, " ramsey %d %d %d %d", &colours, &hs, &ht, &n) == 4) {
    if (colours != 2 || hs != s || ht != t) {
      printf("ERROR: the header says R(%d,%d) with %d colours, not R(%d,%d)\nFAIL\n", hs, ht, colours, s, t);
      return 1;
    }
  } else if (sscanf(head, " %d", &n) != 1) {
    printf("ERROR: bad header (expected \"ramsey 2 s t n\" or \"n\")\nFAIL\n"); return 1;
  }
  if (n < 1 || n > MAXN) { printf("ERROR: n = %d is out of range (1 to %d)\nFAIL\n", n, MAXN); return 1; }
  words = (n + 63) / 64;
  static char row[MAXN + 8];
  static unsigned char m[MAXN][MAXN];
  char fmt[32];
  snprintf(fmt, sizeof fmt, " %%%ds", MAXN + 2);
  for (int i = 0; i < n; i++) {
    if (fscanf(f, fmt, row) != 1 || (int)strlen(row) != n) {
      printf("ERROR: row %d is missing or has the wrong length\nFAIL\n", i); return 1;
    }
    for (int j = 0; j < n; j++) {
      if (row[j] < '0' || row[j] > '2') { printf("ERROR: bad digit in row %d\nFAIL\n", i); return 1; }
      m[i][j] = row[j] - '0';
    }
  }
  if (fscanf(f, fmt, row) == 1) { printf("ERROR: extra data after row %d\nFAIL\n", n - 1); return 1; }
  fclose(f);
  long red_edges = 0, blue_edges = 0;
  for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++) {
      if (i == j) {
        if (m[i][j] != 0) { printf("ERROR: diagonal entry %d is not 0\nFAIL\n", i); return 1; }
        continue;
      }
      if (m[i][j] == 0 || m[i][j] != m[j][i]) {
        printf("ERROR: entry (%d,%d) is 0 or not symmetric\nFAIL\n", i, j); return 1;
      }
      if (m[i][j] == 1) { add(&red[i], j); red_edges++; } else { add(&blue[i], j); blue_edges++; }
    }
  int threads = 1;
#ifdef _OPENMP
  threads = omp_get_max_threads();
#endif
  printf("file  %s\ngraph n = %d, %ld red edges, %ld blue edges, %d threads\n",
         path, n, red_edges / 2, blue_edges / 2, threads);
  int do_red = !only || !strcmp(only, "red");
  int do_blue = !only || !strcmp(only, "blue");
  if (!do_red && !do_blue) { fprintf(stderr, "the colour must be red or blue\n"); return 2; }
  int bad = 0;
  int depth = getenv("SPLIT_DEPTH") ? atoi(getenv("SPLIT_DEPTH")) : 2;
  if (depth < 1) depth = 1;
  if (do_red) bad |= search(red, s, "red", depth);
  if (do_blue) bad |= search(blue, t, "blue", depth);
  if (bad) { printf("FAIL\n"); return 1; }
  if (do_red && do_blue) printf("PASS: no red K%d, no blue K%d, so R(%d,%d) >= %d\n", s, t, s, t, n + 1);
  else printf("PASS for %s only\n", do_red ? "red" : "blue");
  return 0;
}
