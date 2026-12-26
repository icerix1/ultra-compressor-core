// Quita los datos ocultos de una foto (ubicación GPS, modelo de teléfono, fecha, comentarios)
// sin volver a comprimirla: la imagen queda idéntica.

const u16 = (b, o, le) => (le ? b[o] | (b[o + 1] << 8) : (b[o] << 8) | b[o + 1]);
const u32 = (b, o, le) => (le ? (b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)) >>> 0 : ((b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3]) >>> 0);
const ascii = (b, o, n) => String.fromCharCode(...b.subarray(o, o + n));

/** Lee del bloque EXIF la orientación y si trae ubicación. */
function readExif(b, start, end) {
  const info = { orientation: 1, gps: false };
  try {
    if (ascii(b, start, 4) !== 'Exif') return info;
    const t = start + 6, le = b[t] === 0x49;
    let p = t + u32(b, t + 4, le);
    const n = u16(b, p, le); p += 2;
    for (let i = 0; i < n && p + 12 <= end; i++, p += 12) {
      const tag = u16(b, p, le);
      if (tag === 0x0112) info.orientation = u16(b, p + 8, le);
      if (tag === 0x8825) info.gps = true;
    }
  } catch { /* EXIF roto: se quita igual */ }
  return info;
}

function stripJpeg(b) {
  const keep = [];
  let p = 2, gps = false, orientation = 1, removed = 0;
  keep.push(b.subarray(0, 2));
  let insertAt = 1; // dónde iría el EXIF mínimo (después de JFIF si existe)
  while (p + 4 <= b.length) {
    if (b[p] !== 0xff) break;
    const m = b[p + 1];
    if (m === 0xda || m === 0xd9) break; // empieza la imagen: se copia el resto tal cual
    const len = u16(b, p + 2, false), end = p + 2 + len;
    if (end > b.length) break;
    const isExifOrXmp = m === 0xe1, isIptc = m === 0xed, isComment = m === 0xfe;
    if (isExifOrXmp) { const i = readExif(b, p + 4, end); if (i.gps) gps = true; if (i.orientation > 1) orientation = i.orientation; }
    if (isExifOrXmp || isIptc || isComment) removed += end - p;
    else { keep.push(b.subarray(p, end)); if (m === 0xe0 && keep.length === 2) insertAt = 2; }
    p = end;
  }
  keep.push(b.subarray(p));
  if (orientation >= 2 && orientation <= 8) {
    // Sin esto la foto podría verse acostada: se deja solo el dato de orientación
    const e = new Uint8Array([0xff, 0xe1, 0, 34, 0x45, 0x78, 0x69, 0x66, 0, 0, 0x4d, 0x4d, 0, 0x2a, 0, 0, 0, 8, 0, 1, 0x01, 0x12, 0, 3, 0, 0, 0, 1, 0, orientation, 0, 0, 0, 0, 0, 0]);
    keep.splice(insertAt, 0, e);
    removed -= e.length;
  }
  return { parts: keep, removed, gps };
}

function stripPng(b) {
  const DROP = ['tEXt', 'zTXt', 'iTXt', 'eXIf', 'tIME'];
  const keep = [b.subarray(0, 8)];
  let p = 8, removed = 0;
  while (p + 12 <= b.length) {
    const len = u32(b, p, false), type = ascii(b, p + 4, 4), end = p + 12 + len;
    if (end > b.length) break;
    if (DROP.includes(type)) removed += end - p; else keep.push(b.subarray(p, end));
    p = end;
  }
  keep.push(b.subarray(p));
  return { parts: keep, removed, gps: false };
}

function stripWebp(b) {
  const head = b.slice(0, 12), keep = [head];
  let p = 12, removed = 0;
  while (p + 8 <= b.length) {
    const type = ascii(b, p, 4), len = u32(b, p + 4, true), end = Math.min(b.length, p + 8 + len + (len & 1));
    if (type === 'EXIF' || type === 'XMP ') removed += end - p;
    else if (type === 'VP8X') { const c = b.slice(p, end); c[8] &= ~0x0c; keep.push(c); } // ya no anuncia EXIF ni XMP
    else keep.push(b.subarray(p, end));
    p = end;
  }
  const total = keep.reduce((s, k) => s + k.length, 0);
  new DataView(head.buffer).setUint32(4, total - 8, true);
  return { parts: keep, removed, gps: false };
}

/** Devuelve {blob, removed (bytes quitados), gps (tenía ubicación)} o null si el formato no se puede limpiar sin recomprimir. */
export async function stripMetadata(file) {
  const b = new Uint8Array(await file.arrayBuffer());
  let r = null, type = file.type;
  if (b[0] === 0xff && b[1] === 0xd8) { r = stripJpeg(b); type = 'image/jpeg'; }
  else if (b[0] === 0x89 && ascii(b, 1, 3) === 'PNG') { r = stripPng(b); type = 'image/png'; }
  else if (ascii(b, 0, 4) === 'RIFF' && ascii(b, 8, 4) === 'WEBP') { r = stripWebp(b); type = 'image/webp'; }
  if (!r) return null;
  return { blob: new Blob(r.parts, { type }), removed: r.removed, gps: r.gps };
}
