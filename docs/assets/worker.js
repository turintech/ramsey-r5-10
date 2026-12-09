// Web Worker: runs the exact checks off the page's main thread.
importScripts("clique.js");
self.onmessage = (e) => {
  const C = self.Clique;
  const { id, g6 } = e.data;
  const s = e.data.s || 5, t = e.data.t || 10;
  let last = 0;
  const res = C.verifyG6(g6, (phase, frac, nodes) => {
    const now = Date.now();
    if (now - last > 100 || frac === 1) { last = now; self.postMessage({ id, type: "progress", phase, frac, nodes }); }
  }, s, t);
  self.postMessage({ id, type: "done", ...res });
};
