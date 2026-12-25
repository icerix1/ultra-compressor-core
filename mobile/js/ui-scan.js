// "Escanear documento": foto con la cámara -> recorte y enderezado -> blanco y negro -> PDF liviano
import { h, tb, fmtSize, pickFiles, openModal, saveBlob, toast, native, canvasToBlob } from './util.js';
import { recentsAdd } from './store.js';
import { t } from './i18n.js';
import { lib } from './compress.js';

const MAX_SRC = 2400;  // lado mayor de la foto con la que se trabaja
const MAX_OUT = 2000;  // lado mayor de cada página (≈170 puntos por pulgada en A4)

const newCanvas = (w, hh) => { const c = document.createElement('canvas'); c.width = w; c.height = hh; return c; };

async function photoToCanvas(file) {
  const bmp = await createImageBitmap(file, { imageOrientation: 'from-image' });
  const k = Math.min(1, MAX_SRC / Math.max(bmp.width, bmp.height));
  const c = newCanvas(Math.round(bmp.width * k), Math.round(bmp.height * k));
  c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
  bmp.close?.();
  return c;
}

function rotate90(src) {
  const c = newCanvas(src.height, src.width), g = c.getContext('2d');
  g.translate(c.width, 0); g.rotate(Math.PI / 2); g.drawImage(src, 0, 0);
  return c;
}

/** Busca la hoja (zona clara más grande) y devuelve sus 4 esquinas [TL, TR, BR, BL] en píxeles de la foto. */
export function detectCorners(src) {
  const k = 200 / Math.max(src.width, src.height);
  const w = Math.max(8, Math.round(src.width * k)), hh = Math.max(8, Math.round(src.height * k));
  const c = newCanvas(w, hh), g = c.getContext('2d', { willReadFrequently: true });
  g.drawImage(src, 0, 0, w, hh);
  const d = g.getImageData(0, 0, w, hh).data, n = w * hh;
  const gray = new Uint8Array(n), hist = new Uint32Array(256);
  for (let i = 0; i < n; i++) { gray[i] = (d[i * 4] * 77 + d[i * 4 + 1] * 150 + d[i * 4 + 2] * 29) >> 8; hist[gray[i]]++; }
  // Umbral de Otsu: separa "hoja" de "mesa"
  let sum = 0; for (let i = 0; i < 256; i++) sum += i * hist[i];
  let sumB = 0, wB = 0, best = 0, thr = 127;
  for (let i = 0; i < 256; i++) {
    wB += hist[i]; if (!wB) continue;
    const wF = n - wB; if (!wF) break;
    sumB += i * hist[i];
    const diff = sumB / wB - (sum - sumB) / wF, v = wB * wF * diff * diff;
    if (v > best) { best = v; thr = i; }
  }
  // Mayor región clara conectada
  const label = new Int32Array(n), stack = new Int32Array(n);
  let bestCount = 0, bestLabel = 0, cur = 0;
  for (let s = 0; s < n; s++) {
    if (gray[s] <= thr || label[s]) continue;
    let top = 0, count = 0; stack[top++] = s; label[s] = ++cur;
    while (top) {
      const p = stack[--top]; count++;
      const x = p % w;
      if (x > 0 && gray[p - 1] > thr && !label[p - 1]) { label[p - 1] = cur; stack[top++] = p - 1; }
      if (x < w - 1 && gray[p + 1] > thr && !label[p + 1]) { label[p + 1] = cur; stack[top++] = p + 1; }
      if (p >= w && gray[p - w] > thr && !label[p - w]) { label[p - w] = cur; stack[top++] = p - w; }
      if (p < n - w && gray[p + w] > thr && !label[p + w]) { label[p + w] = cur; stack[top++] = p + w; }
    }
    if (count > bestCount) { bestCount = count; bestLabel = cur; }
  }
  const m = 0.04, W = src.width, H = src.height;
  const fallback = [[W * m, H * m], [W * (1 - m), H * m], [W * (1 - m), H * (1 - m)], [W * m, H * (1 - m)]];
  if (bestCount < n * 0.12 || bestCount > n * 0.97) return fallback;
  let tl = [0, 0, Infinity], tr = [0, 0, -Infinity], br = [0, 0, -Infinity], bl = [0, 0, Infinity];
  for (let p = 0; p < n; p++) {
    if (label[p] !== bestLabel) continue;
    const x = p % w, y = (p / w) | 0;
    if (x + y < tl[2]) tl = [x, y, x + y];
    if (x + y > br[2]) br = [x, y, x + y];
    if (x - y > tr[2]) tr = [x, y, x - y];
    if (x - y < bl[2]) bl = [x, y, x - y];
  }
  return [tl, tr, br, bl].map(([x, y]) => [(x + 0.5) / k, (y + 0.5) / k]);
}

/** Resuelve el sistema lineal A·x = b (eliminación de Gauss con pivoteo). */
function solve(A, b) {
  const n = b.length;
  for (let i = 0; i < n; i++) {
    let p = i;
    for (let r = i + 1; r < n; r++) if (Math.abs(A[r][i]) > Math.abs(A[p][i])) p = r;
    [A[i], A[p]] = [A[p], A[i]]; [b[i], b[p]] = [b[p], b[i]];
    if (Math.abs(A[i][i]) < 1e-12) return null;
    for (let r = i + 1; r < n; r++) {
      const f = A[r][i] / A[i][i];
      for (let c = i; c < n; c++) A[r][c] -= f * A[i][c];
      b[r] -= f * b[i];
    }
  }
  const x = new Array(n);
  for (let i = n - 1; i >= 0; i--) {
    let s = b[i];
    for (let c = i + 1; c < n; c++) s -= A[i][c] * x[c];
    x[i] = s / A[i][i];
  }
  return x;
}

/** Endereza: lleva el cuadrilátero marcado a un rectángulo (corrección de perspectiva). */
export function warp(src, corners) {
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  const [tl, tr, br, bl] = corners;
  let W = Math.max(dist(tl, tr), dist(bl, br)), H = Math.max(dist(tl, bl), dist(tr, br));
  const k = Math.min(1, MAX_OUT / Math.max(W, H));
  W = Math.max(16, Math.round(W * k)); H = Math.max(16, Math.round(H * k));
  const dst = [[0, 0], [W, 0], [W, H], [0, H]];
  const A = [], b = [];
  for (let i = 0; i < 4; i++) {
    const [x, y] = dst[i], [u, v] = corners[i];
    A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u);
    A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v);
  }
  const m = solve(A, b);
  const out = newCanvas(W, H), g = out.getContext('2d');
  if (!m) { g.drawImage(src, 0, 0, W, H); return out; }
  const sw = src.width, sh = src.height;
  const s = src.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, sw, sh).data;
  const img = g.createImageData(W, H), o = img.data;
  for (let y = 0, q = 0; y < H; y++) {
    for (let x = 0; x < W; x++, q += 4) {
      const den = m[6] * x + m[7] * y + 1;
      let u = (m[0] * x + m[1] * y + m[2]) / den, v = (m[3] * x + m[4] * y + m[5]) / den;
      u = u < 0 ? 0 : u > sw - 1.001 ? sw - 1.001 : u; v = v < 0 ? 0 : v > sh - 1.001 ? sh - 1.001 : v;
      const x0 = u | 0, y0 = v | 0, fx = u - x0, fy = v - y0, p = (y0 * sw + x0) * 4, p2 = p + sw * 4;
      for (let c = 0; c < 3; c++) {
        const a = s[p + c] + (s[p + 4 + c] - s[p + c]) * fx, bb = s[p2 + c] + (s[p2 + 4 + c] - s[p2 + c]) * fx;
        o[q + c] = a + (bb - a) * fy;
      }
      o[q + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  return out;
}

/** Aplica el modo sobre el canvas: 'bw' (blanco y negro), 'gray' (gris con papel blanco) o 'color'. */
export function applyMode(canvas, mode) {
  if (mode === 'color') return canvas;
  const W = canvas.width, H = canvas.height, g = canvas.getContext('2d', { willReadFrequently: true });
  const img = g.getImageData(0, 0, W, H), d = img.data, n = W * H;
  const gray = new Uint8Array(n);
  for (let i = 0; i < n; i++) gray[i] = (d[i * 4] * 77 + d[i * 4 + 1] * 150 + d[i * 4 + 2] * 29) >> 8;
  // Brillo del papel alrededor de cada punto (promedio local): empareja sombras e iluminación despareja
  const iw = W + 1, integ = new Uint32Array(iw * (H + 1));
  for (let y = 0; y < H; y++) {
    let row = 0;
    for (let x = 0; x < W; x++) { row += gray[y * W + x]; integ[(y + 1) * iw + x + 1] = integ[y * iw + x + 1] + row; }
  }
  const r = Math.max(8, Math.round(Math.max(W, H) / 24));
  for (let y = 0; y < H; y++) {
    const y0 = Math.max(0, y - r), y1 = Math.min(H, y + r + 1);
    for (let x = 0; x < W; x++) {
      const x0 = Math.max(0, x - r), x1 = Math.min(W, x + r + 1);
      const bg = (integ[y1 * iw + x1] - integ[y0 * iw + x1] - integ[y1 * iw + x0] + integ[y0 * iw + x0]) / ((x1 - x0) * (y1 - y0));
      const norm = gray[y * W + x] / (bg || 1);
      let v;
      if (mode === 'bw') v = norm < 0.86 ? 0 : 255;
      else v = norm >= 0.93 ? 255 : Math.max(0, (norm - 0.3) / 0.63) * 255;
      const q = (y * W + x) * 4;
      d[q] = d[q + 1] = d[q + 2] = v;
    }
  }
  g.putImageData(img, 0, 0);
  return canvas;
}

async function blobToCanvas(blob, maxSide = 0) {
  const bmp = await createImageBitmap(blob);
  const k = maxSide ? Math.min(1, maxSide / Math.max(bmp.width, bmp.height)) : 1;
  const c = newCanvas(Math.max(1, Math.round(bmp.width * k)), Math.max(1, Math.round(bmp.height * k)));
  c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
  bmp.close?.();
  return c;
}

/** Arma el PDF: una página por hoja escaneada. pages = [{blob (JPEG enderezado)}]. */
export async function buildPdf(pages, mode) {
  const { PDFDocument } = await lib.pdflib();
  const pdf = await PDFDocument.create();
  for (const pg of pages) {
    const c = applyMode(await blobToCanvas(pg.blob), mode);
    const png = mode === 'bw'; // en blanco y negro el PNG pesa menos y no ensucia las letras
    const bytes = new Uint8Array(await (await canvasToBlob(c, png ? 'image/png' : 'image/jpeg', mode === 'gray' ? 0.55 : 0.7)).arrayBuffer());
    const im = png ? await pdf.embedPng(bytes) : await pdf.embedJpg(bytes);
    const landscape = c.width > c.height;
    const pw = landscape ? 841.89 : 595.28, ph = pw * c.height / c.width; // ancho A4
    pdf.addPage([pw, ph]).drawImage(im, { x: 0, y: 0, width: pw, height: ph });
  }
  return new Blob([await pdf.save()], { type: 'application/pdf' });
}

/** Paso de recorte: la foto con 4 esquinas para arrastrar. Devuelve el canvas enderezado o null. */
function cropStep(box, src0) {
  return new Promise((resolve) => {
    let src = src0, corners = detectCorners(src), drag = -1;
    const NS = 'http://www.w3.org/2000/svg';
    const draw = () => {
      const svg = document.createElementNS(NS, 'svg');
      svg.setAttribute('viewBox', `0 0 ${src.width} ${src.height}`);
      svg.setAttribute('class', 'crop-svg');
      const poly = document.createElementNS(NS, 'polygon');
      const dots = corners.map(() => document.createElementNS(NS, 'circle'));
      const rad = Math.max(src.width, src.height) * 0.035;
      const paint = () => {
        poly.setAttribute('points', corners.map((p) => p.join(',')).join(' '));
        dots.forEach((dd, i) => { dd.setAttribute('cx', corners[i][0]); dd.setAttribute('cy', corners[i][1]); dd.setAttribute('r', rad); });
      };
      svg.append(poly, ...dots); paint();
      const at = (e) => { const r = svg.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * src.width, (e.clientY - r.top) / r.height * src.height]; };
      svg.addEventListener('pointerdown', (e) => {
        const p = at(e); let best = Infinity;
        corners.forEach((c, i) => { const dd = Math.hypot(c[0] - p[0], c[1] - p[1]); if (dd < best) { best = dd; drag = i; } });
        svg.setPointerCapture(e.pointerId); e.preventDefault();
      });
      svg.addEventListener('pointermove', (e) => {
        if (drag < 0) return;
        const p = at(e);
        corners[drag] = [Math.max(0, Math.min(src.width, p[0])), Math.max(0, Math.min(src.height, p[1]))];
        paint();
      });
      const end = () => { drag = -1; };
      svg.addEventListener('pointerup', end); svg.addEventListener('pointercancel', end);
      src.className = 'crop-img';
      box.replaceChildren(
        h('div', { class: 'center', style: 'margin-bottom:6px' }, t('Arrastrá las esquinas hasta los bordes de la hoja')),
        h('div', { class: 'crop', style: `aspect-ratio:${src.width}/${src.height};max-width:calc(62vh * ${src.width / src.height})` }, src, svg),
        h('div', { class: 'row center' },
          tb(t('Aceptar'), () => resolve(warp(src, corners))),
          tb(t('Girar'), () => { src = rotate90(src); corners = detectCorners(src); draw(); }),
          tb(t('Toda la foto'), () => { corners = [[0, 0], [src.width, 0], [src.width, src.height], [0, src.height]]; paint(); }),
          tb(t('Cancelar'), () => resolve(null))));
    };
    draw();
  });
}

/** Abre el escáner. Al guardar llama a onSaved(File) con el PDF. */
export function scanDocument(onSaved) {
  const pages = []; // {blob: JPEG enderezado, size: peso de la foto original}
  let mode = 'bw', busy = false;
  const box = h('div');
  const close = openModal(box, { wide: true, onclose: () => { try { native?.dropCaptures?.(); } catch { /* ignorar */ } } });

  const add = async (capture) => {
    if (busy) return;
    const files = await pickFiles({ accept: 'image/*', multiple: !capture, capture });
    for (const f of files) {
      busy = true;
      try {
        const out = await cropStep(box, await photoToCanvas(f));
        if (out) pages.push({ blob: await canvasToBlob(out, 'image/jpeg', 0.9), size: f.size });
      } catch { toast(t('No se pudo abrir la foto')); }
      busy = false;
    }
    main();
  };

  const thumb = async (pg, holder) => {
    try { holder.replaceChildren(applyMode(await blobToCanvas(pg.blob, 420), mode)); } catch { /* sin miniatura */ }
  };

  const save = async () => {
    if (busy || !pages.length) return;
    busy = true; toast(t('Armando PDF…'));
    try {
      const blob = await buildPdf(pages, mode);
      const d = new Date(), z = (v) => String(v).padStart(2, '0');
      const name = `escaneo-${d.getFullYear()}-${z(d.getMonth() + 1)}-${z(d.getDate())}-${z(d.getHours())}${z(d.getMinutes())}.pdf`;
      await saveBlob(blob, name);
      recentsAdd({ name, origName: name, kind: 'pdf', origSize: pages.reduce((s, p) => s + p.size, 0), size: blob.size, method: t('Escaneo'), blob });
      close();
      if (onSaved) onSaved(new File([blob], name, { type: 'application/pdf' }));
    } catch (e) {
      toast(`${t('No se pudo armar el PDF')}: ${(e && e.message) || e}`);
    }
    busy = false;
  };

  function main() {
    const strip = h('div', { class: 'scan-strip' }, pages.map((pg, i) => {
      const holder = h('div', { class: 'scan-thumb' });
      thumb(pg, holder);
      return h('div', { class: 'scan-page' }, holder,
        h('div', { class: 'row center' }, h('span', null, `${t('Página')} ${i + 1}`), tb('✕', () => { pages.splice(i, 1); main(); }, { 'aria-label': t('Quitar') })));
    }));
    const radio = (value, label) => h('label', { class: 'radio' },
      h('input', { type: 'radio', name: 'scan-mode', checked: mode === value, onchange: () => { mode = value; main(); } }), t(label));
    box.replaceChildren(
      h('div', { class: 'title' }, t('Escanear documento')),
      pages.length ? strip : h('div', { class: 'center', style: 'margin:18px 0' }, t('Sacale una foto a cada hoja. Después se arma un PDF liviano.')),
      h('div', { class: 'group' }, radio('bw', 'Blanco y negro (más liviano)'), radio('gray', 'Gris'), radio('color', 'Color')),
      h('div', { class: 'row center' },
        tb(t(pages.length ? 'Sacar otra foto' : 'Sacar foto'), () => add('environment')),
        tb(t('Elegir imagen'), () => add(null))),
      h('div', { class: 'row center' },
        tb(t('Guardar PDF'), save, { disabled: !pages.length, id: 'scanSave' }),
        tb(t('Cerrar'), () => close())));
  }
  main();
}
