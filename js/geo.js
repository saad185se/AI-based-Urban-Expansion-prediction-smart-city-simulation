/* Map files: IP-02 (boundary as GeoJSON) and IP-04 (GeoTIFF upload). */
const Geo = (() => {
  // IP-02: our boundary is [lat, lng]. GeoJSON needs [lng, lat], and the last point must repeat the first.
  const toGeoJSON = (poly, name) => {
    const ring = poly.map(([lat, lng]) => [lng, lat]);
    ring.push(ring[0]);
    return { type: 'Feature', properties: { name }, geometry: { type: 'Polygon', coordinates: [ring] } };
  };

  // UTM metres to [lat, lng] (WGS 84). Landsat and Sentinel images of Lahore use UTM zone 43N.
  function utm(x, y, zone, south) {
    const a = 6378137, e = 0.00669438, k = 0.9996, e1 = 0.00167922, p = e / (1 - e);
    const mu = (south ? y - 1e7 : y) / k / (a * (1 - e / 4 - 3 * e * e / 64));
    const f = mu + 1.5 * e1 * Math.sin(2 * mu) + 21 / 16 * e1 * e1 * Math.sin(4 * mu);
    const s = Math.sin(f), c = Math.cos(f), t = Math.tan(f) ** 2, h = p * c * c;
    const n = a / Math.sqrt(1 - e * s * s), r = a * (1 - e) / (1 - e * s * s) ** 1.5, d = (x - 5e5) / (n * k);
    const lat = f - n * Math.tan(f) / r * (d * d / 2 - (5 + 3 * t + 10 * h - 4 * h * h - 9 * p) * d ** 4 / 24);
    const lng = (d - (1 + 2 * t + h) * d ** 3 / 6) / c;
    return [lat * 180 / Math.PI, lng * 180 / Math.PI + zone * 6 - 183];
  }

  // IP-04: read a GeoTIFF in the browser. Returns its size, bands, map position and a small picture.
  async function readTiff(file) {
    if (!/\.tiff?$/i.test(file.name)) throw Error('is not supported. Choose a .tif or .tiff file.');
    if (file.size > 100 * 1048576) throw Error('is larger than 100 MB. Choose a smaller file.');
    let img;
    try { img = await (await GeoTIFF.fromBlob(file)).getImage(); } catch (e) { throw Error('is not a valid TIFF image.'); }

    // Where is it on the map?
    const code = img.getGeoKeys()?.ProjectedCSTypeGeoKey, zone = code % 100, north = code > 32600 && code <= 32660, south = code > 32700 && code <= 32760;
    let box; try { box = img.getBoundingBox(); } catch (e) { throw Error('has no map location, so it cannot be placed on Lahore.'); }
    const [x0, y0, x1, y1] = box;
    if (!code && (Math.abs(x0) > 180 || Math.abs(x1) > 180 || Math.abs(y0) > 90 || Math.abs(y1) > 90)) throw Error('has no map location, so it cannot be placed on Lahore.');
    if (code && !north && !south) throw Error('uses a map projection this page cannot read. Use WGS 84 or UTM.');
    const pts = [[x0, y0], [x0, y1], [x1, y0], [x1, y1]].map(([x, y]) => code ? utm(x, y, zone, south) : [y, x]);
    const la = pts.map(p => p[0]), ln = pts.map(p => p[1]);
    const bounds = [[Math.min(...la), Math.min(...ln)], [Math.max(...la), Math.max(...ln)]];
    const [[S, W], [N, E]] = Model.BOUNDS;
    if (bounds[1][0] < S || bounds[0][0] > N || bounds[1][1] < W || bounds[0][1] > E) throw Error('does not cover Lahore.');

    // Small picture: first three bands as red, green, blue (or grey when there are fewer)
    const width = img.getWidth(), height = img.getHeight(), bands = img.getSamplesPerPixel();
    const s = Math.min(1, 360 / Math.max(width, height)), w = Math.max(1, Math.round(width * s)), h = Math.max(1, Math.round(height * s));
    let data; try { data = await img.readRasters({ width: w, height: h, samples: bands >= 3 ? [0, 1, 2] : [0] }); } catch (e) { throw Error('could not be read. The file may be damaged.'); }
    const none = img.getGDALNoData() ?? 0, empty = i => data.every(b => b[i] === none || !Number.isFinite(b[i]));
    const range = data.map(b => { const v = [...b].filter(n => n !== none && Number.isFinite(n)).sort((p, q) => p - q); return [v[Math.floor(v.length * .02)] ?? 0, v[Math.floor(v.length * .98)] ?? 1]; });
    const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
    const x = cv.getContext('2d'), out = x.createImageData(w, h);
    for (let i = 0; i < w * h; i++) {
      if (empty(i)) continue;
      for (let c = 0; c < 3; c++) { const b = data.length > 1 ? c : 0, [lo, hi] = range[b]; out.data[i * 4 + c] = (data[b][i] - lo) / (hi - lo || 1) * 255; }
      out.data[i * 4 + 3] = 255;
    }
    x.putImageData(out, 0, 0);
    return { name: file.name, mb: +(file.size / 1048576).toFixed(2), width, height, bands, bounds, img: cv.toDataURL('image/png') };
  }
  return { toGeoJSON, readTiff };
})();
