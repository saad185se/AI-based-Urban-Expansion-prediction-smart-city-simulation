/* Lahore zones and the background map.
   The background picture is GENERATED for the demo. It is not satellite data. */
const Model = (() => {
  const N = 180, S = 31.20, NO = 31.72, W = 74.03, E = 74.66;
  const BOUNDS = [[S, W], [NO, E]];
  const BUILT = 1, VEG = 2, ROAD = 3, OTHER = 4;
  // Simplified outline of Lahore district [lat, lng]
  const LAHORE = [[31.70,74.41],[31.66,74.50],[31.60,74.56],[31.55,74.60],[31.47,74.64],[31.42,74.58],[31.36,74.54],[31.30,74.47],[31.25,74.36],[31.22,74.22],[31.27,74.12],[31.34,74.05],[31.40,74.11],[31.46,74.19],[31.52,74.25],[31.59,74.29],[31.63,74.33]];
  const cut = (f) => clip(LAHORE, f);
  const AREAS = {
    full: ['Lahore district (full)', LAHORE],
    north: ['North zone', cut(p => p[0] - 31.50)],
    south: ['South zone', cut(p => 31.40 - p[0])],
    east: ['East zone', cut(p => p[1] - 74.42)]
  };
  // Approximate main road lines
  const ROADS = [
    [[31.62,74.29],[31.58,74.33],[31.585,74.42],[31.60,74.55]],
    [[31.57,74.31],[31.50,74.33],[31.42,74.36],[31.25,74.40]],
    [[31.57,74.31],[31.50,74.26],[31.42,74.16],[31.33,74.06]],
    [[31.48,74.31],[31.38,74.24],[31.25,74.21]],
    [[31.62,74.35],[31.60,74.44],[31.50,74.46],[31.42,74.42],[31.39,74.33],[31.41,74.24],[31.50,74.26]]
  ];
  function clip(poly, f) {
    const out = [];
    poly.forEach((a, i) => {
      const b = poly[(i + 1) % poly.length], fa = f(a), fb = f(b);
      if (fa >= 0) out.push(a);
      if (fa * fb < 0) { const t = fa / (fa - fb); out.push([a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]); }
    });
    return out;
  }
  const hash = (x, y, s) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(s, 982451653); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  function noise(x, y, s) {
    const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
    const m = (p, q, t) => p + (q - p) * t;
    return m(m(hash(i, j, s), hash(i + 1, j, s), a), m(hash(i, j + 1, s), hash(i + 1, j + 1, s), a), b);
  }
  const fbm = (x, y, s) => noise(x, y, s) * .5 + noise(x * 2.1, y * 2.1, s + 1) * .3 + noise(x * 4.3, y * 4.3, s + 2) * .2;
  const lat = r => NO - (r + .5) / N * (NO - S), lng = c => W + (c + .5) / N * (E - W);
  const K = Math.cos(31.46 * Math.PI / 180);
  const CELL = ((NO - S) / N * 110.9) * ((E - W) / N * 111.32 * K); // sq km per cell
  function inside(poly, y, x) {
    let o = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const [yi, xi] = poly[i], [yj, xj] = poly[j];
      if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) o = !o;
    }
    return o;
  }
  function segDist(y, x, [ay, ax], [by, bx]) {
    const dx = (bx - ax) * K, dy = by - ay, px = (x - ax) * K, py = y - ay;
    const t = Math.max(0, Math.min(1, (px * dx + py * dy) / (dx * dx + dy * dy)));
    return Math.hypot(px - t * dx, py - t * dy);
  }
  // Fixed layers, one value per cell
  const roadD = new Float32Array(N * N), suit = new Float32Array(N * N), veg = new Uint8Array(N * N), order = [];
  const CENTRES = [[31.555,74.335,1,.085],[31.47,74.31,.75,.07],[31.47,74.41,.6,.05],[31.60,74.31,.45,.04],[31.25,74.22,.35,.03],[31.38,74.23,.3,.035],[31.58,74.48,.35,.035]];
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) {
    const i = r * N + c, y = lat(r), x = lng(c);
    let d = 1; ROADS.forEach(l => l.slice(1).forEach((p, k) => d = Math.min(d, segDist(y, x, l[k], p))));
    roadD[i] = d;
    let s = 0; CENTRES.forEach(([a, b, w, q]) => s = Math.max(s, w * Math.exp(-(((y - a) ** 2 + ((x - b) * K) ** 2) / (2 * q * q)))));
    suit[i] = s * .62 + Math.exp(-d / .018) * .16 + fbm(c / 11, r / 11, 7) * .42;
    veg[i] = fbm(c / 14, r / 14, 31) > .36 ? 1 : 0;
    if (inside(LAHORE, y, x)) order.push(i);
  }
  order.sort((a, b) => suit[b] - suit[a]);
  const rank = new Float32Array(N * N).fill(2); order.forEach((i, k) => rank[i] = k / order.length);
  const base = (i, built) => roadD[i] < .0019 ? ROAD : built ? BUILT : veg[i] ? VEG : OTHER;
  // Sample land cover for a historical year
  function landCover(year) {
    const share = .20 + (year - 2015) * .0125, g = new Uint8Array(N * N);
    for (let i = 0; i < g.length; i++) g[i] = base(i, rank[i] < share);
    return g;
  }
  function maskOf(poly) {
    const m = new Uint8Array(N * N);
    for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if (inside(poly, lat(r), lng(c))) m[r * N + c] = 1;
    return m;
  }
  // Drawing
  function raster(fn, cv = document.createElement('canvas')) {
    cv.width = cv.height = N; const x = cv.getContext('2d'), im = x.createImageData(N, N);
    for (let i = 0; i < N * N; i++) { const p = fn(i); if (p) { im.data[i * 4] = p[0]; im.data[i * 4 + 1] = p[1]; im.data[i * 4 + 2] = p[2]; im.data[i * 4 + 3] = p[3] ?? 255; } }
    x.putImageData(im, 0, 0); return cv;
  }
  const TONE = [[88,99,66],[150,146,140],[70,98,52],[186,182,172],[143,125,92]];
  function satellite(g, o = {}) { // natural-colour look of the sample scene
    return i => {
      const r = i / N | 0, c = i % N, t = rank[i] > 1 || o.land ? (fbm(c / 14, r / 14, 31) > .4 ? TONE[2] : TONE[4]) : TONE[g[i]];
      const n = (hash(c, r, 5) - .5) * 34 + (fbm(c / 5, r / 5, 12) - .5) * 36;
      return t.map(v => v + n);
    };
  }
  return { N, BOUNDS, LAHORE, AREAS, CELL, VEG, landCover, maskOf, raster, satellite };
})();
