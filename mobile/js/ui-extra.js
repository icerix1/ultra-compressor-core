// Ventanas extra de "Comprimir": comparar original / comprimido, recortar video, y búsqueda en el teléfono (app Android)
import { h, tb, fmtSize, fmtTime, kindOf, native, openModal } from './util.js';
import { t } from './i18n.js';

/** Muestra original y comprimido para decidir antes de guardar. kind: 'image' | 'video'. */
export function compareDialog(kind, orig, result) {
  const a = URL.createObjectURL(orig), b = URL.createObjectURL(result);
  let body;
  if (kind === 'image') {
    // Una imagen sobre la otra: la barra corre la línea divisoria
    const top = h('img', { src: a, class: 'cmp-top', alt: '' });
    const set = (v) => { top.style.clipPath = `inset(0 ${100 - v}% 0 0)`; line.style.left = v + '%'; };
    const line = h('div', { class: 'cmp-line' });
    body = h('div', null,
      h('div', { class: 'cmp-img' }, h('img', { src: b, alt: '' }), top, line),
      h('input', { type: 'range', min: 0, max: 100, value: 50, class: 'wide', 'aria-label': t('Comparar'), oninput: (e) => set(+e.target.value) }),
      h('div', { class: 'cmp-labels' }, h('span', null, `◀ ${t('Original')} · ${fmtSize(orig.size)}`), h('span', null, `${t('Comprimido')} · ${fmtSize(result.size)} ▶`)));
    set(50);
  } else {
    // Dos reproductores sincronizados: el de arriba manda
    const v1 = h('video', { src: a, controls: true, playsinline: true, preload: 'metadata' });
    const v2 = h('video', { src: b, muted: true, playsinline: true, preload: 'metadata' });
    v1.addEventListener('play', () => { v2.currentTime = v1.currentTime; v2.play().catch(() => {}); });
    v1.addEventListener('pause', () => v2.pause());
    v1.addEventListener('seeked', () => { v2.currentTime = v1.currentTime; });
    body = h('div', null,
      h('div', { class: 'cmp-cap' }, `${t('Original')} · ${fmtSize(orig.size)}`), h('div', { class: 'cmp-video' }, v1),
      h('div', { class: 'cmp-cap' }, `${t('Comprimido')} · ${fmtSize(result.size)}`), h('div', { class: 'cmp-video' }, v2));
  }
  const close = openModal(h('div', null, body, h('div', { class: 'row center' }, tb(t('Cerrar'), () => close()))),
    { wide: true, onclose: () => { URL.revokeObjectURL(a); URL.revokeObjectURL(b); } });
}

/** Elegir inicio y fin de un video. Devuelve {start, end} en segundos, null (sin recorte) o undefined (cancelado). */
export function trimDialog(file, current) {
  return new Promise((resolve) => {
    const url = URL.createObjectURL(file);
    const video = h('video', { src: url, controls: true, playsinline: true, preload: 'metadata' });
    let start = current ? current.start : 0, end = current ? current.end : 0;
    const info = h('div', { class: 'center', style: 'margin:8px 0' });
    const show = () => {
      const dur = Number.isFinite(video.duration) ? video.duration : 0;
      const e = end > 0 ? end : dur;
      info.textContent = `${t('Inicio')}: ${fmtTime(start)} · ${t('Fin')}: ${fmtTime(e)} · ${t('Duración')}: ${fmtTime(Math.max(0, e - start))}`;
    };
    video.addEventListener('loadedmetadata', show);
    const finish = (v) => { resolve(v); close(); }; // primero la respuesta: al cerrar se da por cancelado
    const accept = () => {
      const dur = Number.isFinite(video.duration) ? video.duration : 0;
      const e = end > 0 ? end : dur;
      if (!(e > start + 0.2)) return finish(null);
      finish(start <= 0.05 && dur && e >= dur - 0.05 ? null : { start, end: e });
    };
    const close = openModal(h('div', null,
      h('div', { class: 'cmp-video' }, video),
      info,
      h('div', { class: 'row center' },
        tb(t('Marcar inicio'), () => { start = video.currentTime; if (end > 0 && end <= start) end = 0; show(); }),
        tb(t('Marcar fin'), () => { if (video.currentTime > start) end = video.currentTime; show(); })),
      h('div', { class: 'row center' },
        tb(t('Aceptar'), accept), tb(t('Quitar recorte'), () => finish(null)), tb(t('Cancelar'), () => finish(undefined)))),
      { wide: true, onclose: () => { URL.revokeObjectURL(url); resolve(undefined); } });
    show();
  });
}

// ------------------------------------------------------------ Buscar en el teléfono (solo app Android)
export const canScan = () => !!(native && native.scan);

const once = (...events) => new Promise((resolve) => {
  const on = (e) => { events.forEach((n) => window.removeEventListener(n, on)); resolve(e.type); };
  events.forEach((n) => window.addEventListener(n, on));
});

// Archivos que ya se probaron y no se pudieron achicar: no se vuelven a ofrecer
const SKIP_KEY = 'ultra.nogain.v1';
let skip = null;
const skipSet = () => {
  if (!skip) { try { skip = new Set(JSON.parse(localStorage.getItem(SKIP_KEY) || '[]')); } catch { skip = new Set(); } }
  return skip;
};
export function rememberNoGain(f) {
  const s = skipSet();
  s.add(`${f.name}|${f.size}`);
  try { localStorage.setItem(SKIP_KEY, JSON.stringify([...s].slice(-8000))); } catch { /* sin espacio: no importa */ }
}

/**
 * Pide al teléfono la lista de archivos. kinds: 'i', 'v', 'a' (combinables) o 'folder'.
 * Devuelve {files, denied}: solo los tipos que la app sabe comprimir, como archivos "livianos"
 * (nombre, tamaño y de dónde leerlos); el contenido se carga recién cuando le toca a cada uno.
 */
export async function scanDevice(kinds) {
  const wait = once('ultra-scan');
  if (kinds === 'folder') native.scanFolder(); else native.scan(kinds);
  await wait;
  let res = {};
  try { res = JSON.parse(native.scanResult() || '{}'); } catch { res = {}; }
  if (!res.ok) return { files: [], denied: false, cancelled: !!res.cancel };
  const allowed = kinds === 'folder' ? ['image', 'video', 'audio', 'pdf', 'office'] : ['image', 'video', 'audio'];
  const s = skipSet();
  const files = [];
  for (const it of res.items || []) {
    const f = { name: it.name, size: it.size, type: it.type || '', lastModified: it.date || 0, dev: { id: it.id, key: it.key, url: it.url, doc: !!it.doc } };
    if (!allowed.includes(kindOf(f)) || s.has(`${f.name}|${f.size}`)) continue;
    files.push(f);
  }
  return { files, denied: res.perm === false };
}

/** Lee del teléfono el contenido de un archivo encontrado con scanDevice. */
export async function loadDeviceFile(f) {
  const resp = await fetch(f.dev.url);
  if (!resp.ok) throw new Error(t('No se pudo leer el archivo'));
  return new File([await resp.blob()], f.name, { type: f.type, lastModified: f.lastModified || Date.now() });
}

/** Borra originales del teléfono (Android pide confirmación). Devuelve cuántos se borraron. */
export async function deleteDeviceFiles(ids) {
  let deleted = 0;
  const CHUNK = 1500; // cada pedido de borrado tiene un límite de tamaño
  for (let i = 0; i < ids.length; i += CHUNK) {
    if (!native.isForeground()) await once('ultra-resume'); // la confirmación solo se puede mostrar con la app a la vista
    const part = ids.slice(i, i + CHUNK);
    const wait = once('ultra-deleted-ok', 'ultra-deleted-fail');
    native.deleteDevice(JSON.stringify(part));
    if ((await wait) === 'ultra-deleted-ok') deleted += part.length; else break;
  }
  return deleted;
}
