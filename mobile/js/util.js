// Utilidades compartidas
import { t } from './i18n.js';
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

/** Crea un elemento: h('button', {class:'x', onclick:fn}, 'texto', otroNodo) */
export function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'class') el.className = v;
    else if (k === 'dataset') Object.assign(el.dataset, v);
    else if (k in el && k !== 'list') el[k] = v;
    else el.setAttribute(k, v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

export function fmtSize(b) {
  b = Number(b) || 0;
  const u = ['B', 'KB', 'MB', 'GB'];
  let i = 0;
  while (b >= 1024 && i < u.length - 1) { b /= 1024; i++; }
  return (i === 0 ? b.toFixed(0) : b.toFixed(b >= 100 ? 0 : b >= 10 ? 1 : 2)) + ' ' + u[i];
}

/** mm:ss como en la app de escritorio (00:00) */
export function fmtTime(s) {
  s = Math.max(0, Math.floor(Number(s) || 0));
  const m = Math.floor(s / 60), ss = String(s % 60).padStart(2, '0');
  return m >= 60 ? `${Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')}:${ss}` : `${String(m).padStart(2, '0')}:${ss}`;
}

export function extOf(name) {
  const m = /\.([^./\\]+)$/.exec(String(name || ''));
  return m ? m[1].toLowerCase() : '';
}
export function baseOf(name) {
  return String(name || 'archivo').replace(/\.[^./\\]+$/, '') || 'archivo';
}

const EXT = {
  image: ['jpg', 'jpeg', 'png', 'webp', 'bmp', 'avif', 'heic', 'heif', 'tif', 'tiff'],
  video: ['mp4', 'm4v', 'mov', 'mkv', 'webm', 'avi', '3gp', 'ts', 'mts', 'flv', 'wmv'],
  audio: ['mp3', 'wav', 'm4a', 'aac', 'ogg', 'oga', 'opus', 'flac', 'wma', 'amr'],
  pdf: ['pdf'],
  office: ['docx', 'xlsx', 'pptx', 'odt', 'ods', 'odp', 'epub'],
  zip: ['zip', 'jar', 'apk', 'cbz'],
  ultra: ['ultra'],
  text: ['txt', 'md', 'csv', 'json', 'xml', 'html', 'htm', 'log', 'ini', 'yml', 'yaml', 'py', 'js', 'css', 'svg', 'srt', 'tsv', 'rtf'],
};

/** Tipo de archivo según extensión (y MIME como respaldo). */
export function kindOf(file) {
  const e = extOf(file.name);
  for (const [k, list] of Object.entries(EXT)) if (list.includes(e)) return k;
  const t = String(file.type || '');
  if (t === 'image/gif') return 'other';
  if (t.startsWith('image/')) return 'image';
  if (t.startsWith('video/')) return 'video';
  if (t.startsWith('audio/')) return 'audio';
  if (t.startsWith('text/')) return 'text';
  return 'other';
}

/** Nombre del tipo como lo muestra la app de escritorio. */
export function kindGroup(kind) {
  return kind === 'image' ? 'image' : kind === 'video' ? 'video' : kind === 'audio' ? 'audio' : 'doc';
}
export const GROUP_NAME = { image: 'Imagen', video: 'Video', audio: 'Audio', doc: 'Documento' };

/** Botón de solo texto. */
export const tb = (label, onclick, attrs = {}) => h('button', { class: 'tb', onclick, ...attrs }, label);

/** Marco con título (Labelframe). */
export const lf = (title, ...kids) => h('div', { class: 'lf' }, h('div', { class: 'lf-title' }, title), h('div', { class: 'lf-body' }, kids));

/** Menú desplegable: items = [[texto, fn], null (separador), ...] */
export function menu(label, items) {
  const list = h('div', { class: 'menu-list', hidden: true });
  const close = () => { list.hidden = true; document.removeEventListener('pointerdown', outside, true); };
  const outside = (e) => { if (!box.contains(e.target)) close(); };
  for (const it of items) {
    if (!it) { list.append(h('hr')); continue; }
    list.append(h('button', { onclick: () => { close(); it[1](); } }, it[0]));
  }
  const btn = tb(label, () => { if (list.hidden) { list.hidden = false; document.addEventListener('pointerdown', outside, true); } else close(); });
  const box = h('div', { class: 'menu' }, btn, list);
  return box;
}

export const KIND_ICON = { image: '🖼️', video: '🎬', audio: '🎵', pdf: '📕', office: '📄', zip: '🗜️', ultra: '📦', text: '📝', other: '📁' };

/** Dentro de la app Android existe este puente nativo (ver android/); en el navegador es null. */
export const native = window.UltraAndroid || null;

const blobToBase64 = (blob) => new Promise((res, rej) => {
  const fr = new FileReader();
  fr.onload = () => res(String(fr.result).slice(String(fr.result).indexOf(',') + 1));
  fr.onerror = () => rej(fr.error);
  fr.readAsDataURL(blob);
});

/** Android: escribe el archivo en Descargas/UltraCompresor, de a bloques. */
async function nativeWrite(blob, name, share) {
  const id = native.begin(name, blob.type || '');
  if (id < 0) return false;
  const CHUNK = 3 * 256 * 1024; // múltiplo de 3: los bloques base64 se pueden concatenar
  try {
    for (let off = 0; off < blob.size; off += CHUNK) {
      if (!native.append(id, await blobToBase64(blob.slice(off, off + CHUNK)))) return false;
    }
    return !!native.finish(id, !!share);
  } catch {
    native.abort(id);
    return false;
  }
}

/** Guarda un archivo. Devuelve true si se pudo. */
export async function saveBlob(blob, name) {
  if (native) {
    const ok = await nativeWrite(blob, name, false);
    toast(ok ? `${t('Guardado en Descargas/UltraCompresor')}: ${name}` : t('No se pudo guardar el archivo'));
    return ok;
  }
  const url = URL.createObjectURL(blob);
  const a = h('a', { href: url, download: name, style: 'display:none' });
  document.body.append(a);
  a.click();
  setTimeout(() => { a.remove(); URL.revokeObjectURL(url); }, 30000);
  return true;
}

export function canShareFiles() {
  if (native) return true;
  try {
    return !!navigator.canShare && navigator.canShare({ files: [new File(['x'], 'x.txt', { type: 'text/plain' })] });
  } catch { return false; }
}

/** Abre el menú "Compartir" del teléfono. Devuelve false si no se pudo. */
export async function shareBlob(blob, name) {
  if (native) return nativeWrite(blob, name, true);
  try {
    const file = new File([blob], name, { type: blob.type || 'application/octet-stream' });
    if (!navigator.canShare || !navigator.canShare({ files: [file] })) return false;
    await navigator.share({ files: [file], title: name });
    return true;
  } catch (e) {
    return e && e.name === 'AbortError';
  }
}

let toastTimer = null;
export function toast(msg, ms = 2600) {
  const el = $('#toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), ms);
}

/** Pide archivos al usuario con el selector del sistema. */
export function pickFiles({ accept = '', multiple = true } = {}) {
  return new Promise((resolve) => {
    const inp = h('input', { type: 'file', accept, multiple, style: 'display:none' });
    inp.addEventListener('change', () => { resolve(Array.from(inp.files || [])); inp.remove(); });
    inp.addEventListener('cancel', () => { resolve([]); inp.remove(); });
    document.body.append(inp);
    inp.click();
  });
}

export function canvasToBlob(canvas, type, quality) {
  if (canvas.convertToBlob) return canvas.convertToBlob({ type, quality });
  return new Promise((res, rej) => canvas.toBlob((b) => (b ? res(b) : rej(new Error('toBlob'))), type, quality));
}

export function makeCanvas(w, h2) {
  if (typeof OffscreenCanvas !== 'undefined') return new OffscreenCanvas(w, h2);
  const c = document.createElement('canvas');
  c.width = w; c.height = h2;
  return c;
}

const scripts = new Map();
/** Carga un script clásico (UMD) una sola vez. */
export function loadScript(src) {
  if (!scripts.has(src)) {
    scripts.set(src, new Promise((res, rej) => {
      const s = h('script', { src });
      s.onload = res;
      s.onerror = () => rej(new Error('No se pudo cargar ' + src));
      document.head.append(s);
    }));
  }
  return scripts.get(src);
}

export function uniqueName(name, used) {
  if (!used.has(name)) { used.add(name); return name; }
  const b = baseOf(name), e = extOf(name);
  for (let i = 2; ; i++) {
    const n = `${b} (${i})${e ? '.' + e : ''}`;
    if (!used.has(n)) { used.add(n); return n; }
  }
}
