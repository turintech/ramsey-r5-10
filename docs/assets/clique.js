// Exact clique search on bitsets (Uint32Array words). Shared by the page and the Web Worker.
// No dependencies.
//
// findClique(g, cand, need) returns a clique of `need` vertices inside `cand`, or null.
// Branch and bound: the candidates are greedily coloured; a clique uses at most one vertex
// per colour class, so a branch whose candidates need fewer than `need` colours is cut.
// Vertices are branched on in reverse colouring order and removed after their branch, so
// every clique inside `cand` is reachable: a null answer means none exists.
(function (root) {
  "use strict";

  function parseG6(s) {
    s = s.trim();
    const d = [];
    for (let i = 0; i < s.length; i++) d.push(s.charCodeAt(i) - 63);
    let n, p;
    if (d[0] < 63) { n = d[0]; p = 1; } else { n = (d[1] << 12) | (d[2] << 6) | d[3]; p = 4; }
    const W = (n + 31) >>> 5;
    const red = new Uint32Array(n * W);
    let bit = 0;
    for (let j = 1; j < n; j++) {
      for (let i = 0; i < j; i++, bit++) {
        const x = d[p + Math.floor(bit / 6)];
        if ((x >> (5 - (bit % 6))) & 1) {
          red[i * W + (j >>> 5)] |= 1 << (j & 31);
          red[j * W + (i >>> 5)] |= 1 << (i & 31);
        }
      }
    }
    return { n, W, adj: red };
  }

  function complement(g) {
    const { n, W } = g;
    const adj = new Uint32Array(n * W);
    for (let v = 0; v < n; v++) {
      for (let u = 0; u < n; u++) {
        if (u !== v && !has(g, v, u)) adj[v * W + (u >>> 5)] |= 1 << (u & 31);
      }
    }
    return { n, W, adj };
  }

  function has(g, v, u) { return (g.adj[v * g.W + (u >>> 5)] >>> (u & 31)) & 1; }

  function fullSet(n) {
    const W = (n + 31) >>> 5, s = new Uint32Array(W);
    for (let v = 0; v < n; v++) s[v >>> 5] |= 1 << (v & 31);
    return s;
  }

  function nonEmpty(s) { for (let k = 0; k < s.length; k++) if (s[k]) return true; return false; }

  function lowest(s) {
    for (let k = 0; k < s.length; k++) {
      const x = s[k];
      if (x) return (k << 5) + (31 - Math.clz32(x & -x));
    }
    return -1;
  }

  // Greedy colouring of `cand`: vertices in colouring order with their class number.
  function colourSort(g, cand) {
    const W = g.W, adj = g.adj;
    const rest = cand.slice(), q = new Uint32Array(W);
    const order = [], col = [];
    let c = 0;
    while (nonEmpty(rest)) {
      c++;
      q.set(rest);
      let v;
      while ((v = lowest(q)) >= 0) {
        const b = v * W;
        for (let k = 0; k < W; k++) q[k] &= ~adj[b + k];
        q[v >>> 5] &= ~(1 << (v & 31));
        rest[v >>> 5] &= ~(1 << (v & 31));
        order.push(v); col.push(c);
      }
    }
    return { order, col };
  }

  function intersect(g, cand, v) {
    const W = g.W, out = new Uint32Array(W), b = v * W;
    for (let k = 0; k < W; k++) out[k] = cand[k] & g.adj[b + k];
    return out;
  }

  function findClique(g, cand, need, stats) {
    if (stats) stats.nodes++;
    if (need <= 0) return [];
    cand = cand.slice();
    const { order, col } = colourSort(g, cand);
    for (let i = order.length - 1; i >= 0; i--) {
      if (col[i] < need) return null;
      const v = order[i];
      const sub = findClique(g, intersect(g, cand, v), need - 1, stats);
      if (sub) { sub.push(v); return sub; }
      cand[v >>> 5] &= ~(1 << (v & 31));
    }
    return null;
  }

  // Same search at the top level, reporting progress over the top-level branches.
  function findCliqueTop(g, need, onProgress) {
    const stats = { nodes: 1 };
    const cand = fullSet(g.n);
    const { order, col } = colourSort(g, cand);
    let branches = 0;
    for (let i = 0; i < order.length; i++) if (col[i] >= need) branches++;
    let done = 0;
    for (let i = order.length - 1; i >= 0; i--) {
      if (col[i] < need) break;
      const v = order[i];
      const sub = findClique(g, intersect(g, cand, v), need - 1, stats);
      done++;
      if (onProgress) onProgress(done / branches, stats.nodes);
      if (sub) { sub.push(v); return { clique: sub, nodes: stats.nodes }; }
      cand[v >>> 5] &= ~(1 << (v & 31));
    }
    return { clique: null, nodes: stats.nodes };
  }

  // Full check: no red K_s and no blue K_t (blue = complement of red). Default (5, 10).
  function verifyG6(g6, onProgress, s, t) {
    s = s || 5; t = t || 10;
    const t0 = Date.now();
    const red = parseG6(g6);
    const blue = complement(red);
    const r = findCliqueTop(red, s, (f, nodes) => onProgress && onProgress("red K" + s, f, nodes));
    const b = findCliqueTop(blue, t, (f, nodes) => onProgress && onProgress("blue K" + t, f, nodes));
    return {
      n: red.n, s, t, redClique: r.clique, blueClique: b.clique, nodes: r.nodes + b.nodes,
      good: !r.clique && !b.clique, ms: Date.now() - t0,
    };
  }

  const api = { parseG6, complement, has, fullSet, findClique, findCliqueTop, verifyG6 };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.Clique = api;
})(typeof self !== "undefined" ? self : this);
