// Motores de compresión por tipo de archivo. Todo corre en el teléfono: nada se sube a internet.
import { extOf, baseOf, kindOf, canvasToBlob, makeCanvas, uniqueName } from './util.js';
import { t } from './i18n.js';
import { encodeGif } from './gif.js';
import { stripMetadata } from './metadata.js';
import { compressZipImages, compressPdfImages, gifToVideo, stillFromMotion, tiffToPdf, minifySvg, pack7z, encodeAvif } from './more-formats.js';
import { native } from './util.js';

const lib = {
  fflate: () => import('../vendor/fflate.js'),
  fzstd: () => import('../vendor/fzstd.js'),
  pdflib: () => import('../vendor/pdf-lib.esm.min.js'),
  media: () => import('../vendor/mediabunny.min.mjs'),
  pdfjs: async () => {
    const m = await import('../vendor/pdf.min.mjs');
    m.GlobalWorkerOptions.workerSrc = new URL('../vendor/pdf.worker.min.mjs', import.meta.url).href;
    return m;
  },
};
export { lib };

const promisify = (fn, ...args) => new Promise((res, rej) => fn(...args, (err, out) => (err ? rej(err) : res(out))));

/**
 * Comprime un archivo según su tipo.
 * Devuelve { blob, name, method, kept } — kept=true si no se pudo reducir y se deja el original.
 */
export async function compressFile(file, opts, onProgress = () => {}) {
  const kind = kindOf(file);
  let r;
  const ext = extOf(file.name);
  if (kind === 'image' && opts.imgFormat === 'strip') r = await cleanImage(file);
  else if (kind === 'image' && opts.imgFormat === 'still') r = await motionStill(file);
  else if (kind === 'image' && (ext === 'tif' || ext === 'tiff')) r = await tiffToPdf(file, opts, onProgress);
  else if (kind === 'image') r = await compressImage(file, opts);
  else if (kind === 'gif') r = await gifToVideo(file, opts, onProgress);
  else if (kind === 'video' && opts.videoAction === 'audio_only') r = await videoToAudio(file, opts, onProgress);
  else if (kind === 'video' && opts.videoAction === 'gif') r = await videoToGif(file, opts, onProgress);
  else if (kind === 'video') r = await compressVideo(file, opts, onProgress);
  else if (kind === 'audio') r = await compressAudio(file, opts, onProgress);
  else if (opts.forceUltra && kind !== 'ultra') r = await packUltra(file); // "Forzar salida ULTRA"
  else if (kind === 'pdf') r = await compressPdf(file, opts, onProgress);
  else if (kind === 'office' || ext === 'cbz') r = await compressZipImages(file, opts, onProgress); // recomprime las fotos de adentro
  else if (kind === 'zip') r = await recompressZip(file);
  else if (kind === 'ultra' || kind === 'archive') r = { blob: file, name: file.name, method: t(kind === 'ultra' ? 'Ya es .ultra' : 'Ya está comprimido'), kept: true };
  else if (ext === 'svg') r = (await minifySvg(file, opts)) || (await packOther(file, opts));
  else r = await packOther(file, opts);

  // Nunca entregar algo más grande que el original (salvo cambio de formato pedido)
  if (!r.kept && !r.converted && r.blob.size >= file.size) {
    return { blob: file, name: file.name, method: t('Ya estaba optimizado'), kept: true };
  }
  return r;
}

/** Archivos sin compresor propio (texto, planos DWG/DXF, CSV…): 7z con LZMA2, que comprime bastante más que ZIP. */
async function packOther(file, opts) {
  if (opts.otherMode === 'ultra') return packUltra(file);
  try {
    const blob = await pack7z([{ name: file.name, blob: file }]);
    return { blob, name: `${file.name}.7z`, method: '7z (LZMA2)' };
  } catch {
    return zipSingle(file); // sin soporte de 7-Zip en este teléfono
  }
}

/** "Quitar el video de las fotos con movimiento": deja solo la foto, sin recomprimirla. */
async function motionStill(file) {
  const r = await stillFromMotion(file);
  if (!r) return { blob: file, name: file.name, method: t('No es una foto con movimiento'), kept: true };
  return { blob: r.blob, name: file.name, method: t('Foto con movimiento: se quitó el video'), converted: true };
}

// ============================================================ IMÁGENES
const IMG_Q = { high: { jpeg: 0.86, webp: 0.84 }, balanced: { jpeg: 0.74, webp: 0.72 }, max: { jpeg: 0.55, webp: 0.5 } };
const MAX_PIXELS = 40e6;

async function decodeImage(file) {
  try {
    return await createImageBitmap(file, { imageOrientation: 'from-image' });
  } catch {
    const url = URL.createObjectURL(file);
    try {
      const img = new Image();
      img.src = url;
      await img.decode();
      return img;
    } catch {
      // App Android: el sistema sabe abrir formatos que el motor web no (HEIC/HEIF)
      if (native && native.canDecode && native.canDecode()) {
        try {
          const r = await fetch(`/__orig?name=${encodeURIComponent(file.name)}&size=${file.size}`);
          if (r.ok) return await createImageBitmap(await r.blob());
        } catch { /* sigue al error */ }
      }
      throw new Error(t('Este teléfono no puede abrir ese formato de imagen'));
    } finally {
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
  }
}

/** Análisis rápido del contenido: ¿foto o gráfico?, ¿tiene transparencia? */
function analyzeImage(src, w, h) {
  const P = 64, c = makeCanvas(P * 2, P * 2);
  const ctx = c.getContext('2d', { willReadFrequently: true });
  // Cuatro recortes a tamaño real (sin escalar, para no inventar colores intermedios)
  const spots = [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]];
  spots.forEach(([fx, fy], i) => {
    const sx = Math.max(0, Math.min(w - P, Math.round(w * fx - P / 2)));
    const sy = Math.max(0, Math.min(h - P, Math.round(h * fy - P / 2)));
    ctx.drawImage(src, sx, sy, Math.min(P, w), Math.min(P, h), (i % 2) * P, (i >> 1) * P, P, P);
  });
  const d = ctx.getImageData(0, 0, P * 2, P * 2).data;
  const colors = new Set();
  let edges = 0, n = 0;
  for (let i = 0; i < d.length; i += 4) {
    colors.add((d[i] << 16) | (d[i + 1] << 8) | d[i + 2]);
    if (i + 4 < d.length) {
      const l1 = d[i] * 0.299 + d[i + 1] * 0.587 + d[i + 2] * 0.114;
      const l2 = d[i + 4] * 0.299 + d[i + 5] * 0.587 + d[i + 6] * 0.114;
      if (Math.abs(l1 - l2) > 24) edges++;
    }
    n++;
  }
  // La transparencia se mira en una miniatura de la imagen completa
  const T = 48, c2 = makeCanvas(T, T), ctx2 = c2.getContext('2d', { willReadFrequently: true });
  ctx2.drawImage(src, 0, 0, T, T);
  const a = ctx2.getImageData(0, 0, T, T).data;
  let alpha = false;
  for (let i = 3; i < a.length; i += 4) if (a[i] < 250) { alpha = true; break; }
  const uniqueRatio = colors.size / n;
  return { alpha, uniqueRatio, edgeDensity: edges / n, graphic: uniqueRatio < 0.12 };
}

async function encodeCanvas(canvas, type, q) {
  const b = await canvasToBlob(canvas, type, q);
  return b && b.type === type ? b : null; // algunos navegadores devuelven PNG si no soportan el formato
}

export async function compressImage(file, opts) {
  const src = await decodeImage(file);
  const sw = src.width || src.naturalWidth, sh = src.height || src.naturalHeight;
  let scale = 1;
  if (opts.imgMax > 0) scale = Math.min(1, opts.imgMax / Math.max(sw, sh));
  if (sw * sh * scale * scale > MAX_PIXELS) scale = Math.sqrt(MAX_PIXELS / (sw * sh));
  const w = Math.max(1, Math.round(sw * scale)), hh = Math.max(1, Math.round(sh * scale));

  const feat = analyzeImage(src, sw, sh);
  const draw = (flatten) => {
    const c = makeCanvas(w, hh), ctx = c.getContext('2d');
    if (flatten) { ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, w, hh); }
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(src, 0, 0, w, hh);
    return c;
  };
  const canvas = draw(false);
  const q = IMG_Q[opts.level] || IMG_Q.balanced;
  const srcExt = extOf(file.name);
  const srcFmt = srcExt === 'png' ? 'png' : srcExt === 'webp' ? 'webp' : ['jpg', 'jpeg'].includes(srcExt) ? 'jpeg' : '';

  const cands = [];
  const add = (blob, ext, method) => { if (blob) cands.push({ blob, ext, method }); };
  const tryJpeg = async () => add(await encodeCanvas(feat.alpha ? draw(true) : canvas, 'image/jpeg', q.jpeg), 'jpg', `JPEG q${Math.round(q.jpeg * 100)}`);
  const tryWebp = async () => add(await encodeCanvas(canvas, 'image/webp', q.webp), 'webp', `WebP q${Math.round(q.webp * 100)}`);
  const tryWebpLossless = async () => add(await encodeCanvas(canvas, 'image/webp', 1), 'webp', t('WebP sin pérdida'));
  const AVIF_Q = { high: 64, balanced: 54, max: 44 };
  const tryAvif = async () => add(await encodeAvif(feat.alpha ? draw(true) : canvas, AVIF_Q[opts.level] || 54), 'avif', `AVIF q${AVIF_Q[opts.level] || 54}`);
  const tryPng = async () => add(await encodeCanvas(canvas, 'image/png'), 'png', 'PNG');

  let fmt = opts.imgFormat || 'auto';
  if (fmt === 'same') fmt = srcFmt || 'auto';
  // Las pruebas de formato corren a la vez (cada codificación usa su propio hilo del teléfono)
  const jobs = [];
  if (fmt === 'jpeg') jobs.push(tryJpeg());
  else if (fmt === 'webp') { jobs.push(tryWebp()); if (feat.graphic && !opts.fast) jobs.push(tryWebpLossless()); }
  else if (fmt === 'png') jobs.push(tryPng());
  else if (fmt === 'avif') jobs.push(tryAvif());
  else if (opts.fast) jobs.push(tryWebp()); // modo rápido: un solo formato
  else {
    // Automático: probar varias técnicas y quedarse con la más chica
    jobs.push(tryWebp());
    if (!feat.alpha) jobs.push(tryJpeg());
    if (feat.graphic) jobs.push(tryWebpLossless(), tryPng());
  }
  await Promise.all(jobs);
  if (!cands.length && fmt === 'avif') await tryWebp(); // el teléfono no pudo con AVIF
  if (!cands.length) await tryJpeg();
  if (!cands.length) throw new Error(t('No se pudo codificar la imagen'));
  try { src.close && src.close(); } catch { /* ignorar */ }

  const best = cands.reduce((a, b) => (b.blob.size < a.blob.size ? b : a));
  const kindTxt = feat.graphic ? t('gráfico') : t('foto');
  const resized = scale < 1 ? ` · ${w}×${hh}` : '';
  const converted = ['jpeg', 'webp', 'png', 'avif'].includes(opts.imgFormat) && best.ext !== (srcFmt === 'jpeg' ? 'jpg' : srcFmt);
  return { blob: best.blob, name: `${baseOf(file.name)}.${best.ext}`, method: `${best.method} (${kindTxt})${resized}`, converted };
}

// ============================================================ SALTEAR LO QUE NO VA A RENDIR
const WA_NAME = /^(IMG|VID|AUD|PTT|STK)-\d{8}-WA\d+/i;
/**
 * ¿Este archivo ya viene tan comprimido que no vale la pena procesarlo? Se decide sin leerlo:
 * por el nombre (lo que manda WhatsApp ya está comprimido) y por cuánto pesa para su tamaño y duración.
 */
export function likelyNoGain(f, kind, opts) {
  const e = extOf(f.name), d = f.dev || {};
  if (kind === 'image') {
    if (opts.imgFormat !== 'auto' || !['jpg', 'jpeg', 'webp', 'avif'].includes(e)) return false;
    if (e === 'avif' || WA_NAME.test(f.name)) return true;
    return d.w > 0 && d.h > 0 && (f.size * 8) / (d.w * d.h) < 0.7; // bits por píxel
  }
  if (kind === 'video') {
    if ((opts.videoAction || 'ai_best') !== 'ai_best' || opts.trim) return false;
    if (WA_NAME.test(f.name)) return true;
    const secs = (d.dur || 0) / 1000;
    if (!(secs > 1 && d.w > 0 && d.h > 0)) return false;
    const want = d.w * d.h * 30 * (BPP[opts.level] || BPP.balanced);
    return (f.size * 8) / secs < want * 1.2;
  }
  if (kind === 'audio') {
    if (opts.audioFormat === 'voice') return /^PTT-/i.test(f.name) || (e === 'opus' && (d.dur || 0) > 1000 && (f.size * 8) / (d.dur / 1000) < 40e3);
    if ((opts.audioFormat || 'auto') !== 'auto') return false;
    if (/^(AUD|PTT)-\d{8}-WA/i.test(f.name) || e === 'opus') return true;
    const secs = (d.dur || 0) / 1000;
    return secs > 1 && (f.size * 8) / secs < (AUDIO_BR[opts.level] || AUDIO_BR.balanced) * 1.15;
  }
  return false;
}

// ============================================================ VIDEO CON EL MOTOR DE ANDROID
/**
 * Comprime el video con el codificador propio del teléfono, leyendo y escribiendo directo en disco
 * (el original nunca se carga en memoria). f: archivo o {name, size}. Devuelve el resultado, o null
 * si no se pudo o no achicó (entonces sigue el motor web de siempre).
 */
export async function nativeVideo(f, opts, onProgress = () => {}) {
  if (!native || !native.transcode || (opts.videoAction || 'ai_best') !== 'ai_best' || opts.trim) return null;
  const lv = opts.level in BPP ? opts.level : 'balanced';
  let ok = false;
  try { ok = native.transcode(f.name, String(f.size), { high: 0.75, balanced: 0.62, max: 0.48 }[lv], BPP[lv]); } catch { ok = false; }
  if (!ok) return null;
  for (;;) {
    await new Promise((r) => setTimeout(r, 400));
    let st = '';
    try { st = String(native.transcodeStatus()); } catch { return null; }
    if (st.startsWith('run:')) { onProgress(Math.min(0.99, parseFloat(st.slice(4)) || 0)); continue; }
    if (!st.startsWith('ok:')) return null;
    const info = st.split(':'); // ok:<bytes>:<ancho>:<alto>:<kbps>
    if (+info[1] >= f.size * 0.95) return null;
    const res = await fetch(`/__tmp/video?t=${Date.now()}`);
    if (!res.ok) return null;
    const blob = new Blob([await res.blob()], { type: 'video/mp4' });
    try { native.transcodeClear(); } catch { /* ignorar */ }
    onProgress(1);
    return { blob, name: `${baseOf(f.name)}.mp4`, method: `H.264 ${info[2]}×${info[3]} · ${info[4]} kbps · ${t('motor de Android')}` };
  }
}

// ============================================================ VIDEO Y AUDIO
const BPP = { high: 0.1, balanced: 0.07, max: 0.045 }; // bits por píxel y por cuadro (H.264)
const AUDIO_BR = { high: 160e3, balanced: 112e3, max: 64e3 };

/**
 * Estimación rápida (sin leer el archivo) de cuánto va a pesar el comprimido. Es aproximada.
 * f: File u objeto liviano con {name, size} y, si viene del teléfono, dev.{dur (ms), w, h}.
 */
export function estimateSize(f, kind, opts) {
  const e = extOf(f.name), lv = opts.level || 'balanced';
  let ratio = 0.8;
  if (kind === 'image') {
    if (opts.imgFormat === 'strip') return Math.round(f.size * 0.995);
    if (opts.imgFormat === 'still') return Math.round(f.size * 0.6);
    if (['jpg', 'jpeg'].includes(e)) ratio = opts.imgFormat === 'png' ? 1 : { high: 0.7, balanced: 0.5, max: 0.35 }[lv];
    else if (['png', 'bmp', 'tif', 'tiff'].includes(e)) ratio = opts.imgFormat === 'png' ? 0.9 : 0.55;
    else ratio = 0.9; // webp, heic, avif: ya vienen comprimidas
  } else if (kind === 'video') {
    const action = opts.videoAction || 'ai_best';
    if (action === 'mp4_solo' || action === 'mkv_solo') return f.size;
    if (action === 'audio_only') return Math.round(f.size * 0.08);
    if (action === 'gif') return Math.min(f.size, 4e6);
    const d = f.dev || {};
    ratio = { high: 0.75, balanced: 0.6, max: 0.45 }[lv];
    if (d.dur > 0 && d.w > 0 && d.h > 0) {
      // Misma cuenta que hace compressVideo
      const dur = d.dur / 1000, srcTotal = (f.size * 8) / dur, srcAudio = Math.min(128e3, srcTotal * 0.2);
      const scale = Math.min(1, (lv === 'max' ? 720 : 1080) / Math.min(d.w, d.h));
      const ideal = d.w * d.h * scale * scale * 30 * (BPP[lv] || BPP.balanced) * (action === 'ai_best' ? 0.65 : 1);
      const first = { high: 0.75, balanced: 0.62, max: 0.48 }[lv] || 0.62;
      const bitrate = Math.max(80e3, Math.min(ideal, (srcTotal - srcAudio) * first));
      return Math.round(Math.min(f.size * 0.9, ((bitrate + Math.min(srcAudio, AUDIO_BR[lv] || AUDIO_BR.balanced)) * dur) / 8));
    }
  } else if (kind === 'audio') {
    if (opts.audioFormat === 'voice') return Math.round(f.size * (['wav', 'flac', 'wma'].includes(e) ? 0.03 : 0.25));
    ratio = ['wav', 'flac', 'wma'].includes(e) ? 0.12 : ['ogg', 'oga', 'opus', 'amr'].includes(e) ? 1 : 0.75;
  } else if (kind === 'gif') {
    ratio = 0.12;
  } else if (kind === 'pdf' && opts.pdfMode === 'bw') {
    ratio = 0.15;
  } else if (kind === 'pdf') {
    ratio = opts.pdfMode === 'raster' ? 0.3 : 0.4;
  } else if (kind === 'office') {
    ratio = 0.35;
  } else if (kind === 'zip') {
    ratio = 0.95;
  } else if (kind === 'archive') {
    ratio = 1;
  } else if (kind === 'ultra') {
    ratio = 1;
  } else {
    ratio = 0.2;
  }
  return Math.round(f.size * ratio);
}

async function firstEncodable(M, codecs) {
  for (const c of codecs) { try { if (await M.canEncode(c)) return c; } catch { /* seguir */ } }
  return null;
}

async function runConversion(M, file, makeFormat, options, onProgress) {
  const input = new M.Input({ source: new M.BlobSource(file), formats: M.ALL_FORMATS });
  const format = makeFormat();
  const output = new M.Output({ format, target: new M.BufferTarget() });
  try {
    const conv = await M.Conversion.init({ input, output, ...options });
    if (!conv.isValid) return null;
    conv.onProgress = (p) => onProgress(p);
    await conv.execute();
    return { buffer: output.target.buffer, mime: format.mimeType, ext: format.fileExtension.replace(/^\./, '') };
  } finally {
    try { input.dispose(); } catch { /* ignorar */ }
  }
}

async function probeVideo(M, file) {
  const input = new M.Input({ source: new M.BlobSource(file), formats: M.ALL_FORMATS });
  try {
    const vt = await input.getPrimaryVideoTrack();
    if (!vt) return null;
    const [w, hh, dur, codec] = await Promise.all([vt.getDisplayWidth(), vt.getDisplayHeight(), input.computeDuration(), vt.getCodec()]);
    let fps = 30;
    try { fps = (await vt.computePacketStats(120)).averagePacketRate || 30; } catch { /* usar 30 */ }
    // Bitrate real del audio (para no "comprimirlo" a un valor más alto que el que ya tiene)
    let audioBitrate = 0;
    try {
      const at = await input.getPrimaryAudioTrack();
      if (at) audioBitrate = (await at.computePacketStats(300)).averageBitrate || 0;
    } catch { /* sin dato */ }
    return { w, h: hh, dur, fps: Math.min(60, Math.max(10, fps)), codec, audioBitrate };
  } catch {
    return null;
  } finally {
    try { input.dispose(); } catch { /* ignorar */ }
  }
}

export async function compressVideo(file, opts, onProgress = () => {}) {
  const M = await lib.media();
  const action = opts.videoAction || 'ai_best';
  // Recorte: solo el tramo elegido (segundos)
  const trim = opts.trim && opts.trim.end > opts.trim.start ? { start: opts.trim.start, end: opts.trim.end } : null;
  const cut = trim ? { trim } : {};
  const base = baseOf(file.name) + (trim ? '-recorte' : '');
  const done = (r, method, converted) => ({ blob: new Blob([r.buffer], { type: r.mime }), name: `${base}.${r.ext}`, method, converted });

  // Solo cambiar de contenedor: copia las pistas sin recodificar cuando el formato lo permite
  if (action === 'mp4_solo' || action === 'mkv_solo') {
    const toMkv = action === 'mkv_solo';
    const r = await runConversion(M, file, () => (toMkv ? new M.MkvOutputFormat() : new M.Mp4OutputFormat({ fastStart: 'in-memory' })), cut, onProgress);
    if (!r) throw new Error(t('Este teléfono no puede convertir ese video'));
    return done(r, toMkv ? t('Cambio de formato a MKV') : t('Cambio de formato a MP4'), true);
  }

  const info = await probeVideo(M, file);
  if (!info) throw new Error(t('No se pudo leer el video'));

  // Resolución de salida: la elegida, o un tope automático según el nivel
  const autoMax = { high: 1080, balanced: 1080, max: 720 }[opts.level] || 1080;
  const maxH = opts.videoMax > 0 ? opts.videoMax : autoMax;
  const shortSide = Math.min(info.w, info.h);

  // "IA (Mejor)": HEVC si el teléfono lo codifica (≈35% menos peso); si no, H.264.
  // "Compatibilidad 100%": siempre H.264 + AAC en MP4.
  const mp4Codecs = action === 'ai_best' ? ['hevc', 'avc'] : ['avc'];
  let codec = await firstEncodable(M, mp4Codecs);
  let makeFormat = () => new M.Mp4OutputFormat({ fastStart: 'in-memory' });
  if (!codec) {
    // Navegador sin codificador H.264: salida WebM
    codec = await firstEncodable(M, ['vp9', 'vp8']);
    makeFormat = () => new M.WebMOutputFormat();
  }
  if (!codec) throw new Error(t('Este teléfono no tiene codificador de video disponible'));
  const eff = { hevc: 0.65, vp9: 0.7, av1: 0.6, avc: 1, vp8: 1.15 }[codec] || 1;
  const label = { hevc: 'H.265', avc: 'H.264', vp9: 'VP9', vp8: 'VP8' }[codec];
  const bpp = BPP[opts.level] || BPP.balanced;

  // Cuánto pesa hoy cada parte del video original
  const srcTotal = info.dur > 0 ? (file.size * 8) / info.dur : Infinity;
  const srcAudio = Math.min(info.audioBitrate || 0, srcTotal * 0.5);
  const srcVideo = Math.max(60e3, srcTotal - srcAudio);

  // Audio: si ya es liviano se copia tal cual; recodificarlo solo lo agrandaría
  const audioTarget = AUDIO_BR[opts.level] || AUDIO_BR.balanced;
  const audio = srcAudio > 0 && srcAudio <= audioTarget * 1.25 ? {} : { bitrate: audioTarget };

  // Los codificadores de los teléfonos a veces se pasan del bitrate pedido. Si el resultado no
  // baja de verdad, se reintenta con menos bitrate (sin tocar la resolución).
  const first = { high: 0.75, balanced: 0.62, max: 0.48 }[opts.level] || 0.62;
  const attempts = [
    { cap: maxH, factor: first },
    { cap: maxH, factor: first * 0.72 }, // se mantiene la resolución: solo se ajusta el bitrate
    { cap: maxH, factor: first * 0.52 },
  ];
  // Con recorte se compara contra lo que pesaba ese tramo del original
  const part = trim && info.dur > 0 ? Math.min(1, (trim.end - trim.start) / info.dur) : 1;
  const expected = file.size * part;
  const plan = (at) => {
    const scale = Math.min(1, at.cap / shortSide);
    const even = (v) => Math.max(2, Math.round((v * scale) / 2) * 2);
    const outW = even(info.w), outH = even(info.h);
    const ideal = outW * outH * info.fps * bpp * eff;
    const bitrate = Math.round(Math.max(80e3, Math.min(ideal, srcVideo * at.factor))); // siempre por debajo del original
    return { outW, outH, bitrate };
  };
  // Se pide el codificador por hardware (el chip de video del teléfono); si no acepta, el que haya
  let hw = true;
  const encode = async (p, extra, progress) => {
    const run = (accel) => runConversion(M, file, makeFormat, {
      video: { codec, width: p.outW, height: p.outH, fit: 'contain', bitrate: p.bitrate, forceTranscode: true, ...(accel ? { hardwareAcceleration: 'prefer-hardware' } : {}) },
      ...extra,
    }, progress);
    if (hw) {
      try { const r = await run(true); if (r) return r; } catch { /* probar sin pedirlo */ }
      hw = false;
    }
    return run(false);
  };

  // Antes de comprimir todo el video se comprimen unos segundos de muestra para ver cuánto rinde este
  // teléfono con cada ajuste. Así se acierta de entrada en vez de recomprimir el video entero varias veces.
  const from = trim ? trim.start : 0, span = (trim ? trim.end - trim.start : info.dur) || 0;
  let startAt = 0, noGain = false;
  if (span > 24) {
    const SAMPLE = 4, s0 = from + span * 0.4;
    const audioBps = audio.bitrate ? audio.bitrate : srcAudio;
    let bestPred = Infinity;
    for (let i = 0; i < attempts.length; i++) {
      let r = null;
      try { r = await encode(plan(attempts[i]), { audio: { discard: true }, trim: { start: s0, end: s0 + SAMPLE } }, () => {}); } catch { r = null; }
      if (!r) break;
      const pred = ((r.buffer.byteLength * 8) / SAMPLE + audioBps) * span / 8;
      if (pred < bestPred) { bestPred = pred; startAt = i; }
      onProgress(0.01 * (i + 1));
      if (pred <= expected * 0.85) break; // con margen, por si la muestra era más fácil que el resto
      if (i === attempts.length - 1 && bestPred > expected * 1.25) noGain = true; // ni el ajuste más fuerte lo achica
    }
  }
  // Ya está muy comprimido: no se pierde tiempo recomprimiéndolo entero
  if (noGain) return { blob: file, name: file.name, method: t('Este video ya estaba muy comprimido: no se pudo achicar más'), kept: true };
  let best = null;
  for (const at of attempts.slice(startAt)) {
    const { outW, outH, bitrate } = plan(at);
    const r = await encode({ outW, outH, bitrate }, { audio, ...cut }, onProgress);
    if (!r) { if (best) break; throw new Error(t('Este teléfono no puede convertir ese video')); }
    const size = r.buffer.byteLength;
    if (!best || size < best.size) best = { r, size, method: `${label} ${outW}×${outH} · ${Math.round(bitrate / 1000)} kbps` };
    if (size <= expected * 0.9) break; // ahorro real: listo
  }
  if (trim) return done(best.r, `${t('Recortado')} · ${best.method}`, true);
  if (best.size >= file.size) {
    return { blob: file, name: file.name, method: t('Este video ya estaba muy comprimido: no se pudo achicar más'), kept: true };
  }
  return done(best.r, best.method);
}

export async function compressAudio(file, opts, onProgress = () => {}) {
  const M = await lib.media();
  const br = AUDIO_BR[opts.level] || AUDIO_BR.balanced;
  const voice = opts.audioFormat === 'voice'; // grabaciones de voz: mono y bitrate bajo
  const wantOpus = opts.audioFormat === 'opus';
  const tries = wantOpus
    ? [['opus', () => new M.OggOutputFormat(), 'opus'], ['aac', () => new M.Mp4OutputFormat({ fastStart: 'in-memory' }), 'm4a']]
    : [['aac', () => new M.Mp4OutputFormat({ fastStart: 'in-memory' }), 'm4a'], ['opus', () => new M.OggOutputFormat(), 'opus']];
  for (const [codec, makeFormat, ext] of tries) {
    let ok = false;
    try { ok = await M.canEncode(codec); } catch { ok = false; }
    if (!ok) continue;
    const rate = voice ? (codec === 'opus' ? 20e3 : 32e3) : codec === 'opus' ? Math.round(br * 0.8) : br; // Opus rinde más a igual calidad
    const r = await runConversion(M, file, makeFormat, {
      video: { discard: true },
      audio: { codec, bitrate: rate, forceTranscode: true, ...(voice ? { numberOfChannels: 1 } : {}) },
      ...(opts.trim && opts.trim.end > opts.trim.start ? { trim: { start: opts.trim.start, end: opts.trim.end } } : {}),
    }, onProgress);
    if (!r) continue;
    const mime = ext === 'm4a' ? 'audio/mp4' : 'audio/ogg';
    return { blob: new Blob([r.buffer], { type: mime }), name: `${baseOf(file.name)}.${ext}`, method: `${voice ? t('Voz (mono)') + ' · ' : ''}${codec.toUpperCase()} ${Math.round(rate / 1000)} kbps` };
  }
  throw new Error(t('Este teléfono no puede convertir ese audio'));
}

/** "Extraer solo el audio": deja la pista de sonido de un video en un archivo M4A (u Opus). */
async function videoToAudio(file, opts, onProgress) {
  let r;
  try { r = await compressAudio(file, { ...opts, audioFormat: 'aac' }, onProgress); }
  catch { throw new Error(t('No se pudo extraer el audio (¿el video tiene sonido?)')); }
  return { ...r, method: `${t('Solo audio')} · ${r.method}`, converted: true };
}

/** "Convertir a GIF": hasta 12 segundos (o el tramo recortado), 10 cuadros por segundo, 360 px de lado mayor. */
async function videoToGif(file, opts, onProgress) {
  const M = await lib.media();
  const input = new M.Input({ source: new M.BlobSource(file), formats: M.ALL_FORMATS });
  try {
    const track = await input.getPrimaryVideoTrack();
    if (!track) throw new Error(t('No se pudo leer el video'));
    const [vw, vh, dur, first] = await Promise.all([track.getDisplayWidth(), track.getDisplayHeight(), input.computeDuration(), track.getFirstTimestamp()]);
    const MAX_SECS = 12, FPS = 10;
    const start = opts.trim ? opts.trim.start : Math.max(0, first);
    const end = Math.min(dur, opts.trim ? opts.trim.end : Infinity, start + MAX_SECS);
    const k = Math.min(1, 360 / Math.max(vw, vh));
    const w = Math.max(2, Math.round(vw * k)), hh = Math.max(2, Math.round(vh * k));
    const times = [];
    for (let s = start; s < end - 0.001; s += 1 / FPS) times.push(s);
    if (!times.length) throw new Error(t('No se pudo leer el video'));
    const sink = new M.CanvasSink(track, { width: w, height: hh, fit: 'fill' });
    const c = makeCanvas(w, hh), ctx = c.getContext('2d', { willReadFrequently: true });
    const frames = [];
    for await (const got of sink.canvasesAtTimestamps(times)) {
      if (got) { ctx.drawImage(got.canvas, 0, 0, w, hh); frames.push(ctx.getImageData(0, 0, w, hh).data); }
      onProgress(Math.min(0.9, (frames.length / times.length) * 0.9));
    }
    if (!frames.length) throw new Error(t('Este teléfono no puede convertir ese video'));
    const blob = encodeGif(frames, w, hh, Math.round(100 / FPS));
    onProgress(1);
    return { blob, name: `${baseOf(file.name)}.gif`, method: `GIF ${w}×${hh} · ${(frames.length / FPS).toFixed(1)} s`, converted: true };
  } finally {
    try { input.dispose(); } catch { /* ignorar */ }
  }
}

/** "Solo borrar datos ocultos": saca ubicación, modelo de cámara, etc. La imagen no se toca. */
async function cleanImage(file) {
  const r = await stripMetadata(file);
  if (!r) throw new Error(t('Ese formato no se puede limpiar sin recomprimir: usá la compresión normal, que también borra esos datos'));
  if (r.removed <= 0) return { blob: file, name: file.name, method: t('No tenía datos ocultos'), kept: true };
  return { blob: r.blob, name: file.name, method: `${t('Datos ocultos borrados')}${r.gps ? ` (${t('tenía ubicación GPS')})` : ''}`, converted: true };
}

// ============================================================ PDF
const PDF_RASTER = { high: { dpi: 150, q: 0.78 }, balanced: { dpi: 115, q: 0.66 }, max: { dpi: 85, q: 0.5 } };

export async function compressPdf(file, opts, onProgress = () => {}) {
  const bytes = new Uint8Array(await file.arrayBuffer());
  if (opts.pdfMode === 'raster' || opts.pdfMode === 'bw') return rasterizePdf(file, bytes, opts, onProgress);
  return compressPdfImages(file, bytes, opts, onProgress); // recomprime las imágenes; el texto queda intacto
}

/** Compresión fuerte: cada página pasa a ser una imagen JPEG (ideal para escaneos). */
async function rasterizePdf(file, bytes, opts, onProgress) {
  const [pdfjs, { PDFDocument }] = await Promise.all([lib.pdfjs(), lib.pdflib()]);
  const bw = opts.pdfMode === 'bw'; // hojas escaneadas: blanco y negro puro, a buena resolución
  const cfg = bw ? { dpi: 200 } : PDF_RASTER[opts.level] || PDF_RASTER.balanced;
  const applyMode = bw ? (await import('./ui-scan.js')).applyMode : null;
  let src;
  try {
    src = await pdfjs.getDocument({ data: bytes.slice() }).promise;
  } catch (e) {
    if (e && e.name === 'PasswordException') throw new Error(t('El PDF está protegido con contraseña'));
    throw new Error(t('No se pudo leer el PDF'));
  }
  const out = await PDFDocument.create();
  try {
    for (let i = 1; i <= src.numPages; i++) {
      const page = await src.getPage(i);
      const vp1 = page.getViewport({ scale: 1 });
      let scale = cfg.dpi / 72;
      const maxSide = 4000;
      scale = Math.min(scale, maxSide / Math.max(vp1.width, vp1.height));
      const vp = page.getViewport({ scale });
      const canvas = document.createElement('canvas');
      canvas.width = Math.ceil(vp.width); canvas.height = Math.ceil(vp.height);
      const ctx = canvas.getContext('2d');
      ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, canvas.width, canvas.height);
      await page.render({ canvasContext: ctx, canvas, viewport: vp }).promise;
      let img;
      if (bw) img = await out.embedPng(new Uint8Array(await (await canvasToBlob(applyMode(canvas, 'bw'), 'image/png')).arrayBuffer()));
      else img = await out.embedJpg(new Uint8Array(await (await canvasToBlob(canvas, 'image/jpeg', cfg.q)).arrayBuffer()));
      out.addPage([vp1.width, vp1.height]).drawImage(img, { x: 0, y: 0, width: vp1.width, height: vp1.height });
      canvas.width = canvas.height = 0;
      page.cleanup();
      onProgress(i / src.numPages);
    }
  } finally {
    try { await src.destroy(); } catch { /* ignorar */ }
  }
  const data = await out.save({ useObjectStreams: true });
  return { blob: new Blob([data], { type: 'application/pdf' }), name: file.name, method: `${t(bw ? 'PDF en blanco y negro' : 'PDF como imagen')} ${cfg.dpi} dpi` };
}

// ============================================================ ZIP / OFFICE
// Extensiones que ya vienen comprimidas: se guardan sin recomprimir (igual que el núcleo Rust)
const STORE_EXT = new Set(['jpg', 'jpeg', 'png', 'gif', 'webp', 'avif', 'heic', 'mp3', 'm4a', 'aac', 'ogg', 'opus', 'flac', 'mp4', 'm4v', 'mov', 'mkv', 'webm', 'avi', 'zip', 'rar', '7z', 'gz', 'bz2', 'xz', 'zst', 'br', 'ultra', 'docx', 'xlsx', 'pptx', 'pdf']);
const zipLevel = (name) => (STORE_EXT.has(extOf(name)) ? 0 : 9);

/** Recomprime un contenedor ZIP (docx, xlsx, pptx, epub, zip…) sin tocar el contenido. */
export async function recompressZip(file) {
  const F = await lib.fflate();
  const bytes = new Uint8Array(await file.arrayBuffer());
  let entries;
  try { entries = await promisify(F.unzip, bytes); }
  catch { throw new Error(t('El archivo está dañado o protegido')); }
  const tree = {};
  for (const [name, data] of Object.entries(entries)) {
    // "mimetype" (epub/odf) debe ir primero y sin comprimir
    const store = name === 'mimetype' || name.endsWith('/') || STORE_EXT.has(extOf(name));
    tree[name] = [data, { level: store ? 0 : 9 }];
  }
  const out = await promisify(F.zip, tree, { consume: false });
  return { blob: new Blob([out], { type: file.type || 'application/zip' }), name: file.name, method: t('Contenedor recomprimido sin pérdida') };
}

async function zipSingle(file) {
  const F = await lib.fflate();
  const data = new Uint8Array(await file.arrayBuffer());
  const out = await promisify(F.zip, { [file.name]: [data, { level: 9 }] });
  return { blob: new Blob([out], { type: 'application/zip' }), name: `${file.name}.zip`, method: 'ZIP (deflate 9)' };
}

/** Junta varios archivos en un único ZIP. items: [{name, blob}] */
export async function zipMany(items) {
  const F = await lib.fflate();
  const tree = {}, used = new Set();
  for (const it of items) {
    const name = uniqueName(it.name, used);
    tree[name] = [new Uint8Array(await it.blob.arrayBuffer()), { level: zipLevel(name) }];
  }
  const out = await promisify(F.zip, tree);
  return new Blob([out], { type: 'application/zip' });
}

/** Lista y extrae el contenido de un ZIP. Devuelve [{name, blob}] */
export async function unzipAll(file) {
  const F = await lib.fflate();
  let entries;
  try { entries = await promisify(F.unzip, new Uint8Array(await file.arrayBuffer())); }
  catch { throw new Error(t('El archivo está dañado o protegido')); }
  return Object.entries(entries)
    .filter(([name]) => !name.endsWith('/'))
    .map(([name, data]) => ({ name, blob: new Blob([data]) }));
}

// ============================================================ FORMATO .ULTRA
// Mismo contenedor que la app de escritorio: "ULTRA1\0\0" + largo(u32 BE) + cabecera JSON + datos comprimidos
const ULTRA_MAGIC = [0x55, 0x4c, 0x54, 0x52, 0x41, 0x31, 0, 0];

export async function packUltra(file) {
  const F = await lib.fflate();
  const payload = await promisify(F.zlib, new Uint8Array(await file.arrayBuffer()), { level: 9, mem: 12 });
  const ext = extOf(file.name);
  const header = new TextEncoder().encode(JSON.stringify({ e: ext ? '.' + ext : '', n: file.name, c: 'zlib' }));
  const len = new Uint8Array(4);
  new DataView(len.buffer).setUint32(0, header.length, false);
  return {
    blob: new Blob([new Uint8Array(ULTRA_MAGIC), len, header, payload], { type: 'application/octet-stream' }),
    name: `${baseOf(file.name)}.ultra`,
    method: '.ultra (zlib 9)',
  };
}

export async function unpackUltra(file) {
  const u = new Uint8Array(await file.arrayBuffer());
  if (u.length < 13 || ULTRA_MAGIC.some((b, i) => u[i] !== b)) throw new Error(t('No es un archivo .ultra válido'));
  const hl = new DataView(u.buffer, u.byteOffset).getUint32(8, false);
  if (hl > 16e6 || u.length <= 12 + hl) throw new Error(t('Archivo .ultra dañado'));
  let meta = {};
  try { meta = JSON.parse(new TextDecoder().decode(u.subarray(12, 12 + hl)) || '{}') || {}; } catch { meta = {}; }
  const body = u.subarray(12 + hl);
  const codec = String(meta.c || '').toLowerCase();
  const isZstd = body[0] === 0x28 && body[1] === 0xb5 && body[2] === 0x2f && body[3] === 0xfd;
  let payload;
  try {
    if (String(meta.f || '').toLowerCase() === 'raw') throw new Error('raw');
    if (codec === 'zstd' || (!codec && isZstd)) payload = (await lib.fzstd()).decompress(body);
    else if (codec === 'zlib' || codec === 'gz' || !codec) payload = await promisify((await lib.fflate()).decompress, body);
    else throw new Error('codec');
  } catch {
    const shown = { lzma: 'LZMA/XZ', bz2: 'BZip2', br: 'Brotli', brotli: 'Brotli' }[codec] || codec || '?';
    throw new Error(`${t('Este .ultra usa un método que solo abre la app de escritorio')} (${shown})`);
  }
  let ext = String(meta.e || meta.original_ext || '').trim();
  if (ext && !ext.startsWith('.')) ext = '.' + ext;
  const name = meta.n && typeof meta.n === 'string' ? meta.n.replace(/[\\/]/g, '_') : baseOf(file.name) + (ext || '.bin');
  return { blob: new Blob([payload]), name, meta };
}

/** Convierte una imagen a otro formato (reconversión). */
export async function convertImage(file, fmt) {
  const r = await compressImage(file, { imgFormat: fmt, imgMax: 0, level: 'high' });
  return { ...r, method: `${t('Convertido a')} ${fmt.toUpperCase()}` };
}
