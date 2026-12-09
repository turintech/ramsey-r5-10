/*
 * A third check of the colouring, by plain enumeration.
 *
 *   cc -O2 -o enumerate enumerate.c
 *   ./enumerate ../graph/r5-10.txt
 *
 * Reads the text file (header "ramsey 2 s t n", then n rows of n characters:
 * 0 on the diagonal, 1 for a red edge, 2 for a blue edge), checks that it is a
 * symmetric 2-colouring, and then lists every red clique of size up to s and
 * every blue clique of size up to t, in increasing vertex order, with no
 * pruning or bounding of any kind. It prints how many cliques of each size
 * there are and exits 0 only if there is no red K_s and no blue K_t.
 *
 * This program was written separately from verify_ramsey.py and verify.c. It
 * reads a different file format from verify.c and uses a simpler method, so a
 * mistake in the bounding logic of the other two would not affect it.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 192
#define W (MAXN / 64)
#define MAXK 40

typedef struct { uint64_t w[W]; } set;

static int n;
static set adj[2][MAXN];
static unsigned long long count[2][MAXK + 1];

/* cand: vertices above the last chosen one that are joined in colour c to
 * every chosen vertex. size: number of chosen vertices. */
static void extend(int c, set cand, int size, int limit) {
  count[c][size]++;
  if (size >= limit) return;
  for (int k = 0; k < W; k++) {
    uint64_t x = cand.w[k];
    while (x) {
      int b = __builtin_ctzll(x);
      x &= x - 1;
      int v = k * 64 + b;
      set next;
      for (int q = 0; q < W; q++) next.w[q] = cand.w[q] & adj[c][v].w[q];
      for (int q = 0; q < k; q++) next.w[q] = 0;
      next.w[k] &= (b == 63) ? 0ULL : (~0ULL << (b + 1));
      extend(c, next, size + 1, limit);
    }
  }
}

static int fail(const char *message) {
  printf("ERROR: %s\nRESULT: FAIL\n", message);
  return 1;
}

int main(int argc, char **argv) {
  if (argc != 2) {
    fprintf(stderr, "usage: %s colouring.txt\n", argv[0]);
    return 2;
  }
  FILE *f = fopen(argv[1], "r");
  if (!f) return fail("cannot open the file");
  static char line[4096];
  static char m[MAXN][MAXN + 2];
  int two, s, t;
  if (!fgets(line, sizeof line, f) ||
      sscanf(line, "ramsey %d %d %d %d", &two, &s, &t, &n) != 4 || two != 2)
    return fail("bad header, expected 'ramsey 2 s t n'");
  if (n < 1 || n > MAXN || s < 2 || t < 2 || s > MAXK || t > MAXK)
    return fail("n, s or t out of range");
  for (int i = 0; i < n; i++) {
    if (!fgets(line, sizeof line, f)) return fail("too few rows");
    size_t len = strlen(line);
    while (len && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = 0;
    if ((int)len != n) return fail("a row has the wrong length");
    memcpy(m[i], line, n);
  }
  if (fgets(line, sizeof line, f) && strlen(line) > 1) return fail("extra data after the matrix");
  fclose(f);

  long edges[2] = {0, 0};
  for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++) {
      char ch = m[i][j];
      if (i == j) {
        if (ch != '0') return fail("a diagonal entry is not 0");
        continue;
      }
      if (ch != '1' && ch != '2') return fail("an entry is not 1 or 2");
      if (ch != m[j][i]) return fail("the matrix is not symmetric");
      int c = ch - '1';
      adj[c][i].w[j >> 6] |= 1ULL << (j & 63);
      if (i < j) edges[c]++;
    }
  printf("vertices %d, red edges %ld, blue edges %ld\n", n, edges[0], edges[1]);

  int limit[2] = {s, t};
  for (int c = 0; c < 2; c++) {
    set all;
    memset(&all, 0, sizeof all);
    for (int v = 0; v < n; v++) all.w[v >> 6] |= 1ULL << (v & 63);
    extend(c, all, 0, limit[c]);
    printf("%s cliques by size:", c ? "blue" : "red");
    for (int k = 1; k <= limit[c]; k++) printf(" K%d=%llu", k, count[c][k]);
    printf("\n");
  }
  int ok = count[0][s] == 0 && count[1][t] == 0;
  printf("RESULT: red K%d %s, blue K%d %s -> %s\n", s, count[0][s] ? "FOUND" : "none",
         t, count[1][t] ? "FOUND" : "none", ok ? "PASS" : "FAIL");
  return ok ? 0 : 1;
}
