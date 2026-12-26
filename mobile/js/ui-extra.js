// Ventanas extra de "Comprimir": comparar original / comprimido, recortar video, y búsqueda en el teléfono (app Android)
import { h, tb, fmtSize, fmtTime, kindOf, kindGroup, native, openModal } from './util.js';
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
export async function scanDevice(kinds, { all = false } = {}) {
  const wait = once('ultra-scan');
  if (kinds === 'folder') native.scanFolder(); else native.scan(kinds);
  await wait;
  let res = {};
  try { res = JSON.parse(native.scanResult() || '{}'); } catch { res = {}; }
  if (!res.ok) return { files: [], denied: false, cancelled: !!res.cancel };
  const allowed = kinds === 'folder' ? ['image', 'gif', 'video', 'audio', 'pdf', 'office', 'text', 'other'] : ['image', 'gif', 'video', 'audio'];
  const s = skipSet();
  const files = [];
  for (const it of res.items || []) {
    const f = { name: it.name, size: it.size, type: it.type || '', lastModified: it.date || 0, dev: { id: it.id, key: it.key, url: it.url, doc: !!it.doc, path: String(it.path || '').replace(/\/+$/, ''), dur: it.dur || 0, w: it.w || 0, h: it.h || 0 } };
    if (!all && (!allowed.includes(kindOf(f)) || s.has(`${f.name}|${f.size}`))) continue; // all: para limpieza, sin filtrar por tipo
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

// ------------------------------------------------------------ Papelera (la del teléfono: guarda 30 días)
// Android no deja listar lo que otra app mandó a la papelera, así que la app anota lo que mandó ella.
const TRASH_KEY = 'ultra.trash.v1';
export const TRASH_DAYS = 30;
export function trashList() {
  let list = [];
  try { list = JSON.parse(localStorage.getItem(TRASH_KEY) || '[]'); } catch { list = []; }
  const limit = Date.now() - TRASH_DAYS * 864e5;
  return list.filter((x) => x && x.key && x.at > limit); // pasados los 30 días Android ya los borró
}
const trashSave = (list) => { try { localStorage.setItem(TRASH_KEY, JSON.stringify(list.slice(-5000))); } catch { /* ignorar */ } };
export function trashAdd(items) {
  const list = trashList(), have = new Set(list.map((x) => x.key));
  for (const it of items) if (it.key && !have.has(it.key)) list.push({ key: it.key, name: it.name, size: it.size, at: Date.now() });
  trashSave(list);
}
export function trashForget(keys) {
  const gone = new Set(keys);
  trashSave(trashList().filter((x) => !gone.has(x.key)));
}
// "Reemplazar" al guardar un solo archivo: la parte nativa avisa qué originales mandó a la papelera
if (native && native.lastReplaced) {
  window.addEventListener('ultra-replaced', () => { try { trashAdd(JSON.parse(native.lastReplaced() || '[]')); } catch { /* ignorar */ } });
}

/**
 * Pide a Android (que muestra su confirmación) mandar a la papelera, restaurar o borrar fotos, videos o audio.
 * items: [{key, name, size}]; mode: 'trash' | 'restore' | 'delete'. Devuelve cuántos se procesaron.
 */
export async function mediaRequest(items, mode) {
  if (!native || !native.mediaRequest) return 0;
  let done = 0;
  const CHUNK = 1500; // cada pedido tiene un límite de tamaño
  for (let i = 0; i < items.length; i += CHUNK) {
    if (!native.isForeground()) await once('ultra-resume'); // la confirmación solo se puede mostrar con la app a la vista
    const part = items.slice(i, i + CHUNK);
    const wait = once('ultra-deleted-ok', 'ultra-deleted-fail');
    native.mediaRequest(mode, JSON.stringify(part.map((x) => x.key)));
    if ((await wait) !== 'ultra-deleted-ok') break;
    done += part.length;
    if (mode === 'trash') trashAdd(part); else trashForget(part.map((x) => x.key));
  }
  return done;
}
export const devItem = (f) => ({ key: f.dev.key, name: f.name, size: f.size });

// ------------------------------------------------------------ Filtros de la búsqueda
const FILTER_KEY = 'ultra.filter.v1';
const SIZES = [[0, 'Cualquier tamaño'], [500e3, 'Más de 500 KB'], [1e6, 'Más de 1 MB'], [5e6, 'Más de 5 MB'], [20e6, 'Más de 20 MB'], [100e6, 'Más de 100 MB']];
const AGES = [[0, 'Cualquier fecha'], [30, 'Más de 1 mes'], [182, 'Más de 6 meses'], [365, 'Más de 1 año'], [730, 'Más de 2 años']];

/** Deja elegir qué se agrega de lo encontrado: tamaño mínimo, antigüedad y carpetas. Devuelve la lista filtrada, o null. */
export function filterDialog(files) {
  return new Promise((resolve) => {
    let f = { min: 0, age: 0, off: [] };
    try { Object.assign(f, JSON.parse(localStorage.getItem(FILTER_KEY) || '{}')); } catch { /* usar valores por defecto */ }
    const off = new Set(f.off || []);
    const folderOf = (x) => x.dev.path || t('(sin carpeta)');
    const folders = new Map();
    for (const x of files) { const k = folderOf(x), v = folders.get(k) || { n: 0, size: 0 }; v.n++; v.size += x.size; folders.set(k, v); }
    const list = [...folders.entries()].sort((a, b) => b[1].size - a[1].size);
    const pass = () => {
      const limit = f.age ? Date.now() - f.age * 864e5 : 0;
      return files.filter((x) => x.size >= f.min && (!limit || !x.lastModified || x.lastModified <= limit) && !off.has(folderOf(x)));
    };
    const summary = h('div', { class: 'center', id: 'filterSummary', style: 'margin:8px 0;font-weight:700' });
    const update = () => {
      const r = pass();
      const kinds = {};
      for (const x of r) { const g = kindGroup(kindOf(x)); kinds[g] = (kinds[g] || 0) + 1; }
      const names = { image: 'fotos', video: 'videos', audio: 'de audio', doc: 'documentos' };
      const detail = Object.entries(kinds).map(([g, n]) => `${n} ${t(names[g])}`).join(', ');
      summary.textContent = `${t('Se agregan')} ${r.length} ${t('archivo(s)')} · ${fmtSize(r.reduce((s, x) => s + x.size, 0))}${detail ? ` (${detail})` : ''}`;
    };
    const select = (options, key) => h('select', { onchange: (e) => { f[key] = +e.target.value; update(); } },
      options.map(([v, label]) => h('option', { value: v, selected: f[key] === v }, t(label))));
    const boxes = list.map(([name, v]) => h('label', null,
      h('input', { type: 'checkbox', checked: !off.has(name), onchange: (e) => { if (e.target.checked) off.delete(name); else off.add(name); update(); } }),
      `${name} (${v.n} · ${fmtSize(v.size)})`));
    const setAll = (on) => { list.forEach(([name], i) => { if (on) off.delete(name); else off.add(name); boxes[i].firstChild.checked = on; }); update(); };
    const finish = (v) => {
      if (v) { try { localStorage.setItem(FILTER_KEY, JSON.stringify({ min: f.min, age: f.age, off: [...off].slice(0, 300) })); } catch { /* ignorar */ } }
      resolve(v); close();
    };
    const close = openModal(h('div', null,
      h('div', { class: 'title' }, t('¿Qué archivos agrego?')),
      h('div', { class: 'row', style: 'margin-top:6px' }, h('span', null, t('Tamaño:')), select(SIZES, 'min')),
      h('div', { class: 'row', style: 'margin-top:6px' }, h('span', null, t('Antigüedad:')), select(AGES, 'age')),
      h('div', { class: 'row', style: 'margin-top:6px' }, h('span', { class: 'grow' }, t('Carpetas:')), tb(t('Todas'), () => setAll(true)), tb(t('Ninguna'), () => setAll(false))),
      h('div', { class: 'filter-folders' }, boxes),
      summary,
      h('div', { class: 'row center' }, tb(t('Agregar'), () => finish(pass()), { id: 'filterOk' }), tb(t('Cancelar'), () => finish(null)))),
      { wide: true, onclose: () => resolve(null) });
    update();
  });
}

// ------------------------------------------------------------ Tiempo estimado
// Velocidad (bytes de original por segundo) por tipo; se va ajustando con lo que tarda este teléfono
const SPEED_KEY = 'ultra.speed.v1';
const speed = { image: 3e6, video: 2e6, audio: 8e6, doc: 4e6 };
try { Object.assign(speed, JSON.parse(localStorage.getItem(SPEED_KEY) || '{}')); } catch { /* usar valores por defecto */ }
export const secondsFor = (kind, bytes) => bytes / (speed[kindGroup(kind)] || 3e6);
export function learnSpeed(kind, bytes, secs) {
  if (!(secs > 0.05) || !(bytes > 0)) return;
  const g = kindGroup(kind);
  speed[g] = Math.max(2e4, speed[g] * 0.7 + (bytes / secs) * 0.3);
  try { localStorage.setItem(SPEED_KEY, JSON.stringify(speed)); } catch { /* ignorar */ }
}
export function fmtDuration(secs) {
  if (secs < 50) return t('menos de 1 min');
  const m = Math.round(secs / 60);
  return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${m % 60} min`;
}
