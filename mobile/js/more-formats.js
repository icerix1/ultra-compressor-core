// Más tipos de archivo: documentos de Office / EPUB / CBZ con imágenes, PDF con imágenes (sin tocar el texto),
// GIF animado, fotos con movimiento, TIFF, SVG y empaquetado 7z.
// Regla general: apuntar a un 90 % de ahorro; se aprieta por pasos hasta llegar o hasta el piso del nivel elegido.
import { extOf, baseOf, canvasToBlob, makeCanvas, loadScript } from './util.js';
import { t } from './i18n.js';
import { lib } from './compress.js';

export const TARGET = 0.10; // el resultado debería pesar como mucho el 10 % del original
// Pasos cada vez más fuertes: lado mayor de las imágenes internas y calidad JPEG
const STEPS = [{ max: 1600, q: 0.72 }, { max: 1280, q: 0.6 }, { max: 1024, q: 0.5 }, { max: 800, q: 0.42 }, { max: 640, q: 0.35 }];
const RANGE = { high: [0, 2], balanced: [1, 3], max: [2, 4] }; // [primer paso, piso] según el nivel
const stepsFor = (level) => { const [a, b] = RANGE[level] || RANGE.balanced; return STEPS.slice(a, b + 1); };

const promisify = (fn, ...args) => new Promise((res, rej) => fn(...args, (err, out) => (err ? rej(err) : res(out))));

/** Dibuja en un canvas reducido. src: ImageBitmap | canvas. */
function drawScaled(src, sw, sh, max, white) {
  const k = Math.min(1, max / Math.max(sw, sh));
  const w = Math.max(1, Math.round(sw * k)), hh = Math.max(1, Math.round(sh * k));
  const c = makeCanvas(w, hh), g = c.getContext('2d');
  if (white) { g.fillStyle = '#fff'; g.fillRect(0, 0, w, hh); }
  g.imageSmoothingQuality = 'high';
  g.drawImage(src, 0, 0, w, hh);
  return c;
}

function hasAlpha(bmp) {
  const c = makeCanvas(48, 48), g = c.getContext('2d', { willReadFrequently: true });
  g.drawImage(bmp, 0, 0, 48, 48);
  const d = g.getImageData(0, 0, 48, 48).data;
  for (let i = 3; i < d.length; i += 4) if (d[i] < 250) return true;
  return false;
}

/** Recomprime una imagen suelta. Devuelve {bytes, ext} o null si no se pudo o no conviene. */
/** Corre fn sobre cada elemento, hasta n a la vez. */
export async function pool(items, n, fn) {
  let i = 0;
  const run = async () => { while (i < items.length) { const k = i++; await fn(items[k], k); } };
  await Promise.all(Array.from({ length: Math.min(n, items.length) }, run));
}
const PAR = Math.max(1, Math.min(3, (navigator.hardwareConcurrency || 4) - 1));

async function shrinkImage(bytes, mime, step) {
  let bmp;
  try { bmp = await createImageBitmap(new Blob([bytes], { type: mime })); } catch { return null; }
  try {
    const alpha = mime !== 'image/jpeg' && hasAlpha(bmp);
    const c = drawScaled(bmp, bmp.width, bmp.height, step.max, !alpha);
    const blob = await canvasToBlob(c, alpha ? 'image/png' : 'image/jpeg', step.q);
    return { bytes: new Uint8Array(await blob.arrayBuffer()), ext: alpha ? 'png' : 'jpg' };
  } finally { bmp.close?.(); }
}

// ============================================================ ZIP con imágenes (docx, pptx, xlsx, odt, epub, cbz…)
const IMG_MIME = { jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', bmp: 'image/bmp', webp: 'image/webp' };
const TEXT_EXT = new Set(['xml', 'rels', 'opf', 'xhtml', 'html', 'htm', 'ncx', 'css', 'vml']);
const STORE = new Set(['jpg', 'jpeg', 'png', 'gif', 'webp', 'mp3', 'mp4', 'm4a', 'm4v', 'mov', 'avi', 'wmv']);

export async function compressZipImages(file, opts, onProgress = () => {}) {
  const F = await lib.fflate();
  let entries;
  try { entries = await promisify(F.unzip, new Uint8Array(await file.arrayBuffer())); }
  catch { throw new Error(t('El archivo está dañado o protegido')); }
  const names = Object.keys(entries);
  const images = names.filter((n) => IMG_MIME[extOf(n)] && entries[n].length >= 6000);
  const JUNK = /^(docProps\/thumbnail\.[a-z]+|Thumbnails\/.*)$/i;
  const hasJunk = names.some((n) => JUNK.test(n));
  const build = async (repl, renames) => {
    const tree = {};
    const pairs = Object.entries(renames).map(([a, b]) => [a.split('/').pop(), b.split('/').pop()]);
    for (const n of names) {
      if (JUNK.test(n)) continue; // miniatura de vista previa: no forma parte del documento
      let data = repl[n] ? repl[n].bytes : entries[n];
      let name = renames[n] || n;
      if (hasJunk && (n === '_rels/.rels' || n === 'META-INF/manifest.xml')) {
        // Se quita también la mención a la miniatura, para que el documento quede coherente
        const txt = new TextDecoder().decode(data);
        const neu = txt.replace(/<Relationship\b[^>]*Target="\/?docProps\/thumbnail\.[a-z]+"[^>]*\/>/gi, '')
          .replace(/<manifest:file-entry\b[^>]*manifest:full-path="Thumbnails\/[^"]*"[^>]*\/>/gi, '');
        if (neu !== txt) data = new TextEncoder().encode(neu);
      }
      // Si una imagen cambió de nombre (PNG -> JPG), se corrigen las referencias en el documento
      if (pairs.length && !n.endsWith('/') && (TEXT_EXT.has(extOf(n)) || n === '[Content_Types].xml' || n === 'META-INF/manifest.xml')) {
        let txt = new TextDecoder().decode(data), changed = false;
        for (const [a, b] of pairs) if (txt.includes(a)) { txt = txt.split(a).join(b); changed = true; }
        if (n === '[Content_Types].xml' && !/Extension="jpg"/i.test(txt)) { txt = txt.replace('</Types>', '<Default Extension="jpg" ContentType="image/jpeg"/></Types>'); changed = true; }
        if (changed) data = new TextEncoder().encode(txt);
      }
      const store = n === 'mimetype' || n.endsWith('/') || STORE.has(extOf(name)); // "mimetype" (epub/odf) va primero y sin comprimir
      tree[name] = [data, { level: store ? 0 : 9 }];
    }
    return promisify(F.zip, tree, { consume: false });
  };
  if (!images.length) {
    return { blob: new Blob([await build({}, {})], { type: file.type || 'application/zip' }), name: file.name, method: t('Contenedor recomprimido sin pérdida') };
  }
  const steps = stepsFor(opts.level);
  let best = null;
  for (let s = 0; s < steps.length; s++) {
    const repl = {}, renames = {}, used = new Set(names);
    let n = 0;
    const done = {};
    await pool(images, PAR, async (name) => { // varias imágenes a la vez
      done[name] = await shrinkImage(entries[name], IMG_MIME[extOf(name)], steps[s]);
      onProgress((s + ++n / images.length) / steps.length);
    });
    for (const name of images) {
      const src = entries[name], ext = extOf(name), r = done[name];
      if (!r || r.bytes.length >= src.length) continue;
      repl[name] = r;
      const same = r.ext === ext || (r.ext === 'jpg' && ext === 'jpeg');
      if (!same) {
        let neu = name.replace(/\.[^.]+$/, `.${r.ext}`);
        while (used.has(neu)) neu = neu.replace(/\.[^.]+$/, `-c.${r.ext}`);
        used.add(neu); renames[name] = neu;
      }
    }
    const out = await build(repl, renames);
    if (!best || out.length < best.out.length) best = { out, count: Object.keys(repl).length, step: steps[s] };
    if (best.out.length <= file.size * TARGET) break; // objetivo cumplido: no hace falta apretar más
  }
  onProgress(1);
  return { blob: new Blob([best.out], { type: file.type || 'application/zip' }), name: file.name,
    method: `${t('Imágenes internas recomprimidas')} (${best.count}) · ${best.step.max} px` };
}

// ============================================================ PDF: recomprimir las imágenes, el texto queda igual
function unfilterPng(data, w, h, bpp) {
  const stride = w * bpp, out = new Uint8Array(stride * h);
  for (let y = 0, p = 0; y < h; y++) {
    const ft = data[p++], o = y * stride;
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? out[o + x - bpp] : 0, b = y ? out[o + x - stride] : 0, c = x >= bpp && y ? out[o + x - stride - bpp] : 0;
      let v = data[p++];
      if (ft === 1) v += a; else if (ft === 2) v += b; else if (ft === 3) v += (a + b) >> 1;
      else if (ft === 4) { const pa = Math.abs(b - c), pb = Math.abs(a - c), pc = Math.abs(a + b - 2 * c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      out[o + x] = v;
    }
  }
  return out;
}

/** Decodifica ASCII85 (algunos programas guardan así las imágenes dentro del PDF). */
function ascii85(src) {
  const out = [];
  let acc = 0, n = 0;
  for (let i = 0; i < src.length; i++) {
    const c = src[i];
    if (c === 0x7e) break; // "~>" fin
    if (c <= 0x20) continue;
    if (c === 0x7a && n === 0) { out.push(0, 0, 0, 0); continue; } // "z" = cuatro ceros
    if (c < 0x21 || c > 0x75) throw new Error('a85');
    acc = acc * 85 + (c - 33);
    if (++n === 5) { out.push((acc >>> 24) & 255, (acc >>> 16) & 255, (acc >>> 8) & 255, acc & 255); acc = 0; n = 0; }
  }
  if (n > 1) {
    for (let k = n; k < 5; k++) acc = acc * 85 + 84;
    const b = [(acc >>> 24) & 255, (acc >>> 16) & 255, (acc >>> 8) & 255, acc & 255];
    out.push(...b.slice(0, n - 1));
  }
  return new Uint8Array(out);
}

export async function compressPdfImages(file, bytes, opts, onProgress = () => {}) {
  const P = await lib.pdflib(), F = await lib.fflate();
  const { PDFDocument, PDFName, PDFNumber, PDFRawStream, PDFArray, PDFDict } = P;
  const N = (s) => PDFName.of(s);
  const load = async () => {
    try { return await PDFDocument.load(bytes, { updateMetadata: false }); }
    catch (e) {
      if (/encrypt/i.test(String(e && e.message))) throw new Error(t('El PDF está protegido con contraseña'));
      throw new Error(t('No se pudo leer el PDF'));
    }
  };
  const steps = stepsFor(opts.level);
  let best = null;
  for (let s = 0; s < steps.length; s++) {
    const doc = await load(), ctx = doc.context;
    const num = (d, k) => { const v = ctx.lookup(d.get(N(k))); return v && typeof v.asNumber === 'function' ? v.asNumber() : undefined; };
    const all = ctx.enumerateIndirectObjects().filter(([, o]) => o instanceof PDFRawStream && ctx.lookup(o.dict.get(N('Subtype'))) === N('Image'));
    // Las máscaras de transparencia no se tocan
    const masks = new Set();
    for (const [, o] of all) for (const k of ['SMask', 'Mask']) { const m = o.dict.get(N(k)); if (m && m.toString) masks.add(m.toString()); }
    let count = 0, i = 0;
    await pool(all, PAR, async ([ref, o]) => { // varias imágenes a la vez
      onProgress((s + ++i / all.length) / steps.length);
      const d = o.dict;
      if (masks.has(ref.toString()) || d.has(N('ImageMask')) || d.has(N('Decode')) || o.contents.length < 6000) return;
      const w = num(d, 'Width'), hh = num(d, 'Height'), bpc = num(d, 'BitsPerComponent');
      if (!w || !hh || bpc !== 8) return;
      // Filtros en cadena: se deshacen los de "envoltorio" hasta llegar al de la imagen
      let filter = ctx.lookup(d.get(N('Filter'))), body = o.contents;
      if (filter instanceof PDFArray) {
        const chain = filter.asArray().map((f) => ctx.lookup(f));
        try {
          while (chain.length > 1) {
            const f = chain.shift();
            if (f === N('ASCII85Decode')) body = ascii85(body); else if (f === N('FlateDecode')) body = F.unzlibSync(body); else { chain.length = 0; }
          }
        } catch { return; }
        if (chain.length !== 1) return;
        filter = chain[0];
      }
      let cs = ctx.lookup(d.get(N('ColorSpace'))), comps = 0;
      if (cs === N('DeviceRGB')) comps = 3; else if (cs === N('DeviceGray')) comps = 1;
      else if (cs instanceof PDFArray && ctx.lookup(cs.get(0)) === N('ICCBased')) { const icc = ctx.lookup(cs.get(1)); comps = icc && icc.dict ? num(icc.dict, 'N') : 0; }
      if (comps !== 1 && comps !== 3) return; // CMYK, paleta, etc.: se dejan como están
      let src = null; // canvas con la imagen original
      try {
        if (filter === N('DCTDecode')) {
          const bmp = await createImageBitmap(new Blob([body], { type: 'image/jpeg' }));
          src = makeCanvas(bmp.width, bmp.height); src.getContext('2d').drawImage(bmp, 0, 0); bmp.close?.();
        } else if (filter === N('FlateDecode')) {
          let raw = F.unzlibSync(body);
          let parms = ctx.lookup(d.get(N('DecodeParms')));
          if (parms instanceof PDFArray) parms = ctx.lookup(parms.get(0));
          const pred = parms instanceof PDFDict ? num(parms, 'Predictor') || 1 : 1;
          if (pred >= 10) raw = unfilterPng(raw, w, hh, comps); else if (pred !== 1) return;
          if (raw.length < w * hh * comps) return;
          src = makeCanvas(w, hh);
          const g = src.getContext('2d'), img = g.createImageData(w, hh), px = img.data;
          for (let p = 0, q = 0, n = w * hh; p < n; p++, q += 4) {
            if (comps === 3) { px[q] = raw[p * 3]; px[q + 1] = raw[p * 3 + 1]; px[q + 2] = raw[p * 3 + 2]; } else px[q] = px[q + 1] = px[q + 2] = raw[p];
            px[q + 3] = 255;
          }
          g.putImageData(img, 0, 0);
        } else return;
      } catch { return; }
      const c = drawScaled(src, src.width, src.height, steps[s].max, true);
      const jpg = new Uint8Array(await (await canvasToBlob(c, 'image/jpeg', steps[s].q)).arrayBuffer());
      if (jpg.length >= o.contents.length) return;
      d.set(N('Filter'), N('DCTDecode')); d.set(N('ColorSpace'), N('DeviceRGB')); d.set(N('BitsPerComponent'), PDFNumber.of(8));
      d.set(N('Width'), PDFNumber.of(c.width)); d.set(N('Height'), PDFNumber.of(c.height)); d.set(N('Length'), PDFNumber.of(jpg.length));
      d.delete(N('DecodeParms'));
      ctx.assign(ref, PDFRawStream.of(d, jpg));
      count++;
    });
    const out = await doc.save({ useObjectStreams: true, addDefaultPage: false });
    if (!best || out.length < best.out.length) best = { out, count, step: steps[s] };
    if (!all.length || best.out.length <= file.size * TARGET) break;
  }
  onProgress(1);
  return { blob: new Blob([best.out], { type: 'application/pdf' }), name: file.name,
    method: best.count ? `${t('Imágenes del PDF recomprimidas')} (${best.count}) · ${best.step.max} px · ${t('texto intacto')}` : t('PDF sin pérdida (reempaquetado)') };
}

// ============================================================ GIF animado -> video MP4 (sin sonido)
export async function gifToVideo(file, opts, onProgress = () => {}) {
  if (typeof ImageDecoder === 'undefined') throw new Error(t('Este teléfono no puede convertir GIF'));
  const M = await lib.media();
  const dec = new ImageDecoder({ data: await file.arrayBuffer(), type: 'image/gif' });
  await dec.tracks.ready;
  const count = dec.tracks.selectedTrack.frameCount;
  const first = (await dec.decode({ frameIndex: 0 })).image;
  const k = Math.min(1, 720 / Math.max(first.displayWidth, first.displayHeight));
  const w = Math.max(2, Math.round((first.displayWidth * k) / 2) * 2), hh = Math.max(2, Math.round((first.displayHeight * k) / 2) * 2);
  first.close();
  let codec = null, mp4 = true;
  for (const c of ['avc', 'vp9', 'vp8']) { try { if (await M.canEncode(c)) { codec = c; mp4 = c === 'avc'; break; } } catch { /* seguir */ } }
  if (!codec) throw new Error(t('Este teléfono no tiene codificador de video disponible'));
  const canvas = makeCanvas(w, hh), g = canvas.getContext('2d');
  const format = mp4 ? new M.Mp4OutputFormat({ fastStart: 'in-memory' }) : new M.WebMOutputFormat();
  const output = new M.Output({ format, target: new M.BufferTarget() });
  const bpp = { high: 0.09, balanced: 0.06, max: 0.04 }[opts.level] || 0.06;
  const source = new M.CanvasSource(canvas, { codec, bitrate: Math.round(Math.max(60e3, w * hh * 15 * bpp)) });
  output.addVideoTrack(source);
  await output.start();
  let ts = 0;
  for (let i = 0; i < count; i++) {
    const { image } = await dec.decode({ frameIndex: i });
    const dur = Math.max(0.02, (image.duration || 100000) / 1e6);
    g.fillStyle = '#fff'; g.fillRect(0, 0, w, hh); g.drawImage(image, 0, 0, w, hh); image.close();
    await source.add(ts, dur);
    ts += dur;
    onProgress(((i + 1) / count) * 0.95);
  }
  await output.finalize();
  dec.close?.();
  onProgress(1);
  const ext = mp4 ? 'mp4' : 'webm';
  return { blob: new Blob([output.target.buffer], { type: `video/${ext}` }), name: `${baseOf(file.name)}.${ext}`,
    method: `GIF → ${ext.toUpperCase()} ${w}×${hh} · ${count} ${t('cuadros')}`, converted: true };
}

// ============================================================ Fotos con movimiento: quitar el video escondido
const find = (b, sig, from, to) => {
  outer: for (let i = from; i <= to - sig.length; i++) { for (let j = 0; j < sig.length; j++) if (b[i + j] !== sig[j]) continue outer; return i; }
  return -1;
};
/** Devuelve {blob, removed} con la foto sola, o null si no es una foto con movimiento. */
export async function stillFromMotion(file) {
  const b = new Uint8Array(await file.arrayBuffer());
  if (b[0] !== 0xff || b[1] !== 0xd8) return null;
  // Un MP4 pegado al final empieza con una caja "ftyp"
  let at = -1, from = 1024;
  for (;;) {
    const p = find(b, [0x66, 0x74, 0x79, 0x70], from, b.length);
    if (p < 0) break;
    const size = ((b[p - 4] << 24) | (b[p - 3] << 16) | (b[p - 2] << 8) | b[p - 1]) >>> 0;
    if (size >= 8 && size <= 64) { at = p - 4; break; }
    from = p + 4;
  }
  if (at < 0) return null;
  // La foto termina en el último marcador FF D9 anterior al video
  let end = -1;
  for (let i = at - 2; i >= Math.max(2, at - 262144); i--) if (b[i] === 0xff && b[i + 1] === 0xd9) { end = i + 2; break; }
  if (end < 0) return null;
  const still = b.slice(0, end);
  // Que la galería no la siga tratando como foto con movimiento
  const enc = (s) => [...s].map((ch) => ch.charCodeAt(0));
  for (const [a, z] of [['MotionPhoto="1"', 'MotionPhoto="0"'], ['MicroVideo="1"', 'MicroVideo="0"']]) {
    const p = find(still, enc(a), 0, Math.min(still.length, 262144));
    if (p >= 0) still.set(enc(z), p);
  }
  return { blob: new Blob([still], { type: 'image/jpeg' }), removed: b.length - end };
}

// ============================================================ TIFF (una o varias páginas) -> PDF liviano
export async function tiffToPdf(file, opts, onProgress = () => {}) {
  if (!self.UTIF) await loadScript(new URL('../vendor/utif.js', import.meta.url).href);
  const UTIF = self.UTIF, buf = await file.arrayBuffer();
  let ifds;
  try { ifds = UTIF.decode(buf); } catch { throw new Error(t('No se pudo leer el TIFF')); }
  const { PDFDocument } = await lib.pdflib();
  const pdf = await PDFDocument.create();
  const steps = stepsFor(opts.level), step = steps[steps.length - 1];
  let pages = 0;
  for (let i = 0; i < ifds.length; i++) {
    const ifd = ifds[i];
    try {
      UTIF.decodeImage(buf, ifd);
      const rgba = UTIF.toRGBA8(ifd);
      if (!ifd.width || !ifd.height || !rgba.length) continue;
      const src = makeCanvas(ifd.width, ifd.height);
      src.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(rgba.buffer, rgba.byteOffset, rgba.length), ifd.width, ifd.height), 0, 0);
      const bilevel = ifd.t258 && ifd.t258[0] === 1 && (!ifd.t277 || ifd.t277[0] === 1); // escaneo en blanco y negro puro
      const c = drawScaled(src, ifd.width, ifd.height, bilevel ? 2200 : Math.max(1280, step.max), true);
      const blob = await canvasToBlob(c, bilevel ? 'image/png' : 'image/jpeg', Math.max(0.5, step.q));
      const data = new Uint8Array(await blob.arrayBuffer());
      const im = bilevel ? await pdf.embedPng(data) : await pdf.embedJpg(data);
      const pw = c.width > c.height ? 841.89 : 595.28, ph = pw * c.height / c.width;
      pdf.addPage([pw, ph]).drawImage(im, { x: 0, y: 0, width: pw, height: ph });
      pages++;
    } catch { /* página ilegible: se saltea */ }
    onProgress((i + 1) / ifds.length);
  }
  if (!pages) throw new Error(t('No se pudo leer el TIFF'));
  return { blob: new Blob([await pdf.save()], { type: 'application/pdf' }), name: `${baseOf(file.name)}.pdf`, method: `TIFF → PDF · ${pages} ${t('página(s)')}`, converted: true };
}

// ============================================================ SVG: limpieza
export async function minifySvg(file, opts) {
  let s = await file.text();
  if (!/<svg[\s>]/i.test(s)) return null;
  const steps = stepsFor(opts.level), step = steps[steps.length - 1];
  // Fotos incrustadas (suelen ser casi todo el peso)
  const embedded = [...s.matchAll(/data:image\/(png|jpe?g);base64,([A-Za-z0-9+/=\s]+)/g)];
  for (const m of embedded) {
    try {
      const bin = atob(m[2].replace(/\s+/g, '')), bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      if (bytes.length < 6000) continue;
      const r = await shrinkImage(bytes, m[1] === 'png' ? 'image/png' : 'image/jpeg', step);
      if (!r || r.bytes.length >= bytes.length) continue;
      let out = ''; for (let i = 0; i < r.bytes.length; i += 0x8000) out += String.fromCharCode(...r.bytes.subarray(i, i + 0x8000));
      s = s.replace(m[0], `data:image/${r.ext === 'png' ? 'png' : 'jpeg'};base64,${btoa(out)}`);
    } catch { /* se deja como estaba */ }
  }
  s = s.replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<\?xml-stylesheet[\s\S]*?\?>/g, '').replace(/<!DOCTYPE[^>]*>/gi, '')
    .replace(/<metadata[\s\S]*?<\/metadata>/gi, '')
    .replace(/<(sodipodi|inkscape):[\w-]+(\s[^>]*)?\/>/g, '').replace(/<(sodipodi|inkscape):([\w-]+)[\s\S]*?<\/\1:\2>/g, '')
    .replace(/\s(sodipodi|inkscape):[\w-]+="[^"]*"/g, '')
    .replace(/="([^"]*)"/g, (all, v) => (v.length > 4096 && v.startsWith('data:') ? all : `="${v.replace(/(-?\d+\.\d{3,})(?!\d)/g, (n) => String(+(+n).toFixed(2))).replace(/\s+/g, ' ').trim()}"`))
    .replace(/>\s+</g, '><').trim();
  if (!/(sodipodi|inkscape):/.test(s.replace(/xmlns:(sodipodi|inkscape)="[^"]*"/g, ''))) s = s.replace(/\sxmlns:(sodipodi|inkscape)="[^"]*"/g, '');
  return { blob: new Blob([s], { type: 'image/svg+xml' }), name: file.name, method: t('SVG optimizado') };
}

// ============================================================ 7-Zip (empaquetar con LZMA2 y extraer 7z / RAR / TAR…)
let seq = 0;
function sevenZip(op, files) {
  return new Promise((resolve, reject) => {
    let w;
    try { w = new Worker(new URL('./worker-7z.js', import.meta.url), { type: 'module' }); } catch (e) { reject(e); return; }
    const id = ++seq;
    w.onmessage = (e) => { if (e.data.id !== id) return; w.terminate(); if (e.data.ok) resolve(e.data.files); else reject(new Error(e.data.error)); };
    w.onerror = (e) => { w.terminate(); reject(new Error(e.message || '7z')); };
    w.postMessage({ id, op, files }, files.map((f) => f.data.buffer));
  });
}
/** Empaqueta en .7z (LZMA2, máxima compresión). items: [{name, blob}] */
export async function pack7z(items) {
  const files = [];
  for (const it of items) files.push({ name: it.name, data: new Uint8Array(await it.blob.arrayBuffer()) });
  const out = await sevenZip('pack', files);
  return new Blob([out[0].data], { type: 'application/x-7z-compressed' });
}
/** Extrae 7z, RAR, TAR, GZ, XZ, BZ2, etc. Devuelve [{name, blob}] */
export async function extractArchive(file) {
  let out;
  try { out = await sevenZip('extract', [{ name: file.name, data: new Uint8Array(await file.arrayBuffer()) }]); }
  catch { throw new Error(t('No se pudo extraer (¿está dañado o tiene contraseña?)')); }
  // .tar.gz y parecidos: adentro viene un .tar, que se abre también
  if (out.length === 1 && extOf(out[0].name) === 'tar') {
    try { out = await sevenZip('extract', [{ name: out[0].name, data: out[0].data }]); } catch { /* se entrega el .tar */ }
  }
  return out.map((f) => ({ name: f.name, blob: new Blob([f.data]) }));
}

// ============================================================ AVIF (más chico que WebP, mucho más lento)
let avifWorker = null, avifSeq = 0;
const avifWait = new Map();
/** Codifica un canvas a AVIF. quality 0-100. Devuelve un Blob o null si el teléfono no puede. */
export function encodeAvif(canvas, quality, speed) {
  return new Promise((resolve) => {
    try {
      if (!avifWorker) {
        avifWorker = new Worker(new URL('./worker-avif.js', import.meta.url), { type: 'module' });
        avifWorker.onmessage = (e) => { const r = avifWait.get(e.data.id); avifWait.delete(e.data.id); if (r) r(e.data.ok ? new Blob([e.data.data], { type: 'image/avif' }) : null); };
        avifWorker.onerror = () => { for (const r of avifWait.values()) r(null); avifWait.clear(); avifWorker = null; };
      }
      const img = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height);
      const data = new Uint8Array(img.data.buffer), id = ++avifSeq;
      avifWait.set(id, resolve);
      avifWorker.postMessage({ id, data, width: canvas.width, height: canvas.height, quality, speed }, [data.buffer]);
    } catch { resolve(null); }
  });
}
