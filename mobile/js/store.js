// Preferencias (localStorage) y archivos recientes (IndexedDB)
const PREF_KEY = 'ultra.prefs.v2';
const DEFAULTS = {
  lang: 'es',
  skipDone: true,              // saltear lo que ya viene comprimido (WhatsApp, etc.)
  nativeVideo: false,          // video con el motor de Android (experimental)
  fast: false,                 // modo rápido: en fotos prueba un solo formato
  level: 'balanced',           // high | balanced | max
  imgFormat: 'auto',           // auto | jpeg | png | webp
  videoAction: 'ai_best',      // ai_best | keep_codec | mp4_solo | mkv_solo
  audioFormat: 'auto',         // auto | aac | opus
  docMode: 'auto',             // auto | raster | ultra
};

export const prefs = { ...DEFAULTS };
try { Object.assign(prefs, JSON.parse(localStorage.getItem(PREF_KEY) || '{}')); } catch { /* sin almacenamiento */ }
if (!localStorage.getItem(PREF_KEY) && !/^es/i.test(navigator.language || 'es')) prefs.lang = 'en';

export function savePrefs() {
  try { localStorage.setItem(PREF_KEY, JSON.stringify(prefs)); } catch { /* ignorar */ }
}

// ---------- Recientes ----------
const MAX_ENTRIES = 60;
const MAX_BLOB_BYTES = 400 * 1024 * 1024; // tope de archivos guardados en el teléfono

let dbp = null;
function db() {
  if (!dbp) {
    dbp = new Promise((res, rej) => {
      const r = indexedDB.open('ultra-compresor', 1);
      r.onupgradeneeded = () => r.result.createObjectStore('recents', { keyPath: 'id' });
      r.onsuccess = () => res(r.result);
      r.onerror = () => rej(r.error);
    });
  }
  return dbp;
}
function tx(mode, fn) {
  return db().then((d) => new Promise((res, rej) => {
    const t = d.transaction('recents', mode);
    const out = fn(t.objectStore('recents'));
    t.oncomplete = () => res(out && 'result' in out ? out.result : undefined);
    t.onerror = t.onabort = () => rej(t.error);
  }));
}

export async function recentsAll() {
  try { return ((await tx('readonly', (s) => s.getAll())) || []).sort((a, b) => b.date - a.date); }
  catch { return []; }
}

export async function recentsAdd(entry) {
  const e = { id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`, date: Date.now(), ...entry };
  try {
    await tx('readwrite', (s) => s.put(e));
    await prune();
  } catch {
    // Sin espacio: guardar solo los datos, sin el archivo
    try { await tx('readwrite', (s) => s.put({ ...e, blob: null })); } catch { /* ignorar */ }
  }
  return e;
}

async function prune() {
  const all = await recentsAll();
  let bytes = 0;
  for (let i = 0; i < all.length; i++) {
    const e = all[i];
    if (i >= MAX_ENTRIES) { await tx('readwrite', (s) => s.delete(e.id)); continue; }
    if (!e.blob) continue;
    bytes += e.blob.size;
    if (bytes > MAX_BLOB_BYTES) await tx('readwrite', (s) => s.put({ ...e, blob: null }));
  }
}

export const recentsDelete = (id) => tx('readwrite', (s) => s.delete(id)).catch(() => {});
export const recentsClear = () => tx('readwrite', (s) => s.clear()).catch(() => {});
