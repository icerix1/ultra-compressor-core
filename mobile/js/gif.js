// Codificador de GIF animado (paleta global por corte de mediana + LZW). Sin dependencias.

/** Elige hasta 256 colores representativos. frames: lista de Uint8ClampedArray RGBA. Devuelve Uint8Array RGB. */
export function buildPalette(frames, maxColors = 256) {
  // Muestra de píxeles de todos los cuadros
  const total = frames.reduce((s, f) => s + f.length / 4, 0);
  const step = Math.max(1, Math.floor(total / 60000));
  const px = [];
  for (const f of frames) for (let i = 0; i < f.length; i += 4 * step) px.push((f[i] << 16) | (f[i + 1] << 8) | f[i + 2]);
  const ch = (c, k) => (c >> (16 - 8 * k)) & 255;
  const range = (box) => {
    let best = 0, bestK = 0;
    for (let k = 0; k < 3; k++) {
      let lo = 255, hi = 0;
      for (const c of box) { const v = ch(c, k); if (v < lo) lo = v; if (v > hi) hi = v; }
      if (hi - lo > best) { best = hi - lo; bestK = k; }
    }
    return [best, bestK];
  };
  let boxes = [{ px, r: null }];
  while (boxes.length < maxColors) {
    let pick = -1, score = 0;
    boxes.forEach((b, i) => {
      if (!b.r) b.r = range(b.px);
      const s = b.r[0] * Math.sqrt(b.px.length);
      if (b.px.length > 1 && b.r[0] > 0 && s > score) { score = s; pick = i; }
    });
    if (pick < 0) break;
    const b = boxes[pick], k = b.r[1];
    b.px.sort((a, c) => ch(a, k) - ch(c, k));
    const mid = b.px.length >> 1;
    boxes.splice(pick, 1, { px: b.px.slice(0, mid), r: null }, { px: b.px.slice(mid), r: null });
  }
  const pal = new Uint8Array(maxColors * 3);
  boxes.forEach((b, i) => {
    let r = 0, g = 0, bl = 0;
    for (const c of b.px) { r += c >> 16; g += (c >> 8) & 255; bl += c & 255; }
    const n = b.px.length || 1;
    pal[i * 3] = r / n; pal[i * 3 + 1] = g / n; pal[i * 3 + 2] = bl / n;
  });
  return { palette: pal, count: boxes.length };
}

/** Compresión LZW de GIF. Agrega los sub-bloques a out (array de bytes). */
function lzw(minCode, idx, out) {
  const clear = 1 << minCode, eoi = clear + 1;
  let next = eoi + 1, size = minCode + 1, cur = 0, bits = 0;
  let block = [];
  const emit = (code) => {
    cur |= code << bits; bits += size;
    while (bits >= 8) {
      block.push(cur & 255); cur >>>= 8; bits -= 8;
      if (block.length === 255) { out.push(255, ...block); block = []; }
    }
  };
  let dict = new Map();
  emit(clear);
  let prefix = idx[0];
  for (let i = 1; i < idx.length; i++) {
    const k = idx[i], key = (prefix << 8) | k, hit = dict.get(key);
    if (hit !== undefined) { prefix = hit; continue; }
    emit(prefix);
    if (next === 4096) { emit(clear); next = eoi + 1; size = minCode + 1; dict = new Map(); }
    else { if (next >= (1 << size)) size++; dict.set(key, next++); }
    prefix = k;
  }
  emit(prefix); emit(eoi);
  if (bits > 0) block.push(cur & 255);
  if (block.length) out.push(block.length, ...block);
  out.push(0);
}

/** Arma el GIF. frames: Uint8ClampedArray RGBA de w×h cada uno; delayCs: centésimas de segundo por cuadro. */
export function encodeGif(frames, w, h, delayCs) {
  const { palette, count } = buildPalette(frames);
  // Color más cercano, con memoria por color reducido a 15 bits
  const cache = new Int16Array(32768).fill(-1);
  const nearest = (r, g, b) => {
    const key = ((r >> 3) << 10) | ((g >> 3) << 5) | (b >> 3);
    let v = cache[key];
    if (v >= 0) return v;
    let best = Infinity;
    for (let i = 0; i < count; i++) {
      const dr = r - palette[i * 3], dg = g - palette[i * 3 + 1], db = b - palette[i * 3 + 2];
      const d = dr * dr * 2 + dg * dg * 4 + db * db;
      if (d < best) { best = d; v = i; }
    }
    cache[key] = v;
    return v;
  };
  const parts = [];
  const head = [0x47, 0x49, 0x46, 0x38, 0x39, 0x61, w & 255, w >> 8, h & 255, h >> 8, 0xf7, 0, 0];
  parts.push(new Uint8Array(head), palette);
  parts.push(new Uint8Array([0x21, 0xff, 0x0b, ...[...'NETSCAPE2.0'].map((c) => c.charCodeAt(0)), 3, 1, 0, 0, 0])); // repetir siempre
  const idx = new Uint8Array(w * h);
  for (const f of frames) {
    for (let i = 0, p = 0; i < idx.length; i++, p += 4) idx[i] = nearest(f[p], f[p + 1], f[p + 2]);
    const out = [0x21, 0xf9, 4, 0, delayCs & 255, delayCs >> 8, 0, 0, 0x2c, 0, 0, 0, 0, w & 255, w >> 8, h & 255, h >> 8, 0, 8];
    lzw(8, idx, out);
    parts.push(new Uint8Array(out));
  }
  parts.push(new Uint8Array([0x3b]));
  return new Blob(parts, { type: 'image/gif' });
}
