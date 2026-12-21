// SHA-256 in plain JavaScript, for pages served over plain HTTP where SubtleCrypto may be unavailable.
function sha256(bytes) {
  const primes = [];
  for (let n = 2; primes.length < 64; n++) {
    if (!primes.some(p => p * p <= n && n % p === 0)) primes.push(n);
  }
  const fraction = x => ((x - Math.floor(x)) * 4294967296) >>> 0;
  const h = primes.slice(0,8).map(x => fraction(Math.sqrt(x)));
  const k = primes.map(x => fraction(Math.cbrt(x)));
  const data = new Uint8Array(Math.ceil((bytes.length + 9) / 64) * 64);
  data.set(bytes); data[bytes.length] = 128;
  const view = new DataView(data.buffer);
  view.setUint32(data.length - 8, Math.floor(bytes.length / 536870912));
  view.setUint32(data.length - 4, bytes.length * 8);
  const rotate = (x,n) => (x >>> n) | (x << (32-n));
  const w = new Uint32Array(64);
  for (let start = 0; start < data.length; start += 64) {
    for (let i=0; i<16; i++) w[i] = view.getUint32(start+4*i);
    for (let i=16; i<64; i++) {
      const x = w[i-15], y = w[i-2];
      w[i] = w[i-16] + (rotate(x,7)^rotate(x,18)^(x>>>3)) + w[i-7] + (rotate(y,17)^rotate(y,19)^(y>>>10));
    }
    let [a,b,c,d,e,f,g,j] = h;
    for (let i=0; i<64; i++) {
      const t = (j + (rotate(e,6)^rotate(e,11)^rotate(e,25)) + ((e&f)^(~e&g)) + k[i] + w[i]) | 0;
      const u = ((rotate(a,2)^rotate(a,13)^rotate(a,22)) + ((a&b)^(a&c)^(b&c))) | 0;
      [a,b,c,d,e,f,g,j] = [(t+u)|0,a,b,c,(d+t)|0,e,f,g];
    }
    [a,b,c,d,e,f,g,j].forEach((x,i) => h[i] = (h[i]+x)>>>0);
  }
  return h.map(x=>x.toString(16).padStart(8,'0')).join('');
}
