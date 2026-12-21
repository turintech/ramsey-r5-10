/* Exact check, independent of verify_ramsey.py: the red graph in a graph6 file has no K_s
 * and its complement (blue) has no K_t. Bitset branch and bound with a greedy-colouring
 * bound. Supports n <= MAXN (256 by default).
 *
 *   cc -O2 -o verify verify.c
 *   ./verify 5 10 ../graph/r5-10.g6      (s and t default to 5 and 10)
 *
 * Prints GOOD or BAD per file; exit code 0 iff every file is GOOD. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef MAXN
#define MAXN 256                  /* largest n accepted; a multiple of 64 */
#endif
#define W (MAXN / 64)             /* 64-bit words per vertex set */
typedef struct { uint64_t w[W]; } set;

static int n;
static set red[MAXN], blue[MAXN];
static int S = 5, T = 10;

static int empty(const set *s) {
  uint64_t x = 0;
  for (int k = 0; k < W; k++) x |= s->w[k];
  return !x;
}
static void add(set *s, int v) { s->w[v >> 6] |= 1ULL << (v & 63); }
static void del(set *s, int v) { s->w[v >> 6] &= ~(1ULL << (v & 63)); }
static int has(const set *s, int v) { return (s->w[v >> 6] >> (v & 63)) & 1; }
static int lowest(const set *s) {
  for (int k = 0; k < W; k++) if (s->w[k]) return k * 64 + __builtin_ctzll(s->w[k]);
  return -1;
}
static set and(const set *a, const set *b) {
  set r; for (int k = 0; k < W; k++) r.w[k] = a->w[k] & b->w[k]; return r;
}

/* 1 iff `cand` contains a clique of `need` vertices in graph g. */
static int has_clique(const set *g, set cand, int need) {
  if (need <= 0) return 1;
  int order[MAXN], col[MAXN], m = 0, c = 0;
  set rest = cand;
  while (!empty(&rest)) {
    c++;
    set q = rest;
    while (!empty(&q)) {
      int v = lowest(&q);
      for (int k = 0; k < W; k++) q.w[k] &= ~g[v].w[k];
      del(&q, v); del(&rest, v);
      order[m] = v; col[m] = c; m++;
    }
  }
  for (int i = m - 1; i >= 0; i--) {
    if (col[i] < need) return 0;
    int v = order[i];
    if (has_clique(g, and(&cand, &g[v]), need - 1)) return 1;
    del(&cand, v);
  }
  return 0;
}

static int check(const char *path) {
  static char buf[4 + MAXN * (MAXN - 1) / 12 + 16];
  FILE *f = fopen(path, "r");
  if (!f) { printf("%s: cannot open -> BAD\n", path); return 0; }
  size_t len = fread(buf, 1, sizeof buf - 1, f); fclose(f);
  while (len && (buf[len - 1] == '\n' || buf[len - 1] == '\r')) len--;
  buf[len] = 0;
  unsigned char *d = (unsigned char *)buf;
  for (size_t k = 0; k < len; k++)
    if (d[k] < 63 || d[k] > 126) { printf("%s: not a graph6 file -> BAD\n", path); return 0; }
  if (len < 1 || (d[0] == 126 && len < 4)) { printf("%s: not a graph6 file -> BAD\n", path); return 0; }
  size_t p;
  if (d[0] < 126) { n = d[0] - 63; p = 1; }
  else { n = ((d[1] - 63) << 12) | ((d[2] - 63) << 6) | (d[3] - 63); p = 4; }
  if (n > MAXN) { printf("%s: n=%d too large for this build (MAXN=%d; rebuild with -DMAXN=1024) -> BAD\n", path, n, MAXN); return 0; }
  if (len != p + ((size_t)n * (n - 1) / 2 + 5) / 6) { printf("%s: graph6 length does not match n=%d -> BAD\n", path, n); return 0; }
  memset(red, 0, sizeof red); memset(blue, 0, sizeof blue);
  long bit = 0, edges = 0;
  for (int j = 1; j < n; j++)
    for (int i = 0; i < j; i++, bit++) {
      size_t byte = p + bit / 6;
      if (byte >= len) { printf("%s: truncated -> BAD\n", path); return 0; }
      if (((d[byte] - 63) >> (5 - bit % 6)) & 1) { add(&red[i], j); add(&red[j], i); edges++; }
    }
  for (int v = 0; v < n; v++)
    for (int u = 0; u < n; u++) if (u != v && !has(&red[v], u)) add(&blue[v], u);
  set all; memset(&all, 0, sizeof all);
  for (int v = 0; v < n; v++) add(&all, v);
  int ks = has_clique(red, all, S);
  int kt = has_clique(blue, all, T);
  int ok = !ks && !kt;
  printf("%s: n=%d red_edges=%ld red_K%d=%s blue_K%d=%s -> %s\n", path, n, edges,
         S, ks ? "yes" : "no", T, kt ? "yes" : "no", ok ? "GOOD" : "BAD");
  return ok;
}

int main(int argc, char **argv) {
  int i = 1;
  if (argc > 3 && atoi(argv[1]) > 0 && atoi(argv[2]) > 0 && strchr(argv[1], '.') == NULL) {
    S = atoi(argv[1]); T = atoi(argv[2]); i = 3;
  }
  int ok = argc > i;
  for (; i < argc; i++) ok &= check(argv[i]);
  return ok ? 0 : 1;
}
