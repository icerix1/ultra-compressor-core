// Pestaña "Comprimir": cola de archivos, opciones por tipo y resultados
import { h, fmtSize, kindOf, KIND_ICON, saveBlob, shareBlob, canShareFiles, pickFiles, toast, native } from './util.js';
import { prefs, savePrefs, recentsAdd } from './store.js';
import { t } from './i18n.js';
import { compressFile, zipMany } from './compress.js';

let root = null;
let queue = []; // {id, file, kind, state:'wait'|'run'|'ok'|'err'|'kept', progress, result, error}
let running = false, cancel = false, seq = 0;

export function addFiles(files) {
  for (const file of files) {
    if (!file || !file.size) continue;
    queue.push({ id: ++seq, file, kind: kindOf(file), state: 'wait', progress: 0 });
  }
  if (root) render(root);
}

const pct = (a, b) => (a > 0 ? Math.min(b > 0 ? 99 : 100, Math.round((1 - b / a) * 100)) : 0);

function select(key, options) {
  return h('select', { onchange: (e) => { const v = e.target.value; prefs[key] = /^\d+$/.test(v) ? Number(v) : v; savePrefs(); } },
    options.map(([v, label]) => h('option', { value: String(v), selected: String(prefs[key]) === String(v) }, t(label))));
}
const opt = (label, control, hint) => h('div', { class: 'opt' }, h('label', null, t(label)), control, hint && h('div', { class: 'muted' }, t(hint)));

function optionsCard() {
  const kinds = new Set(queue.map((q) => q.kind));
  const any = (...k) => !queue.length || k.some((x) => kinds.has(x));
  const levels = [['high', 'Alta calidad'], ['balanced', 'Equilibrado'], ['max', 'Máxima compresión']];
  const seg = h('div', { class: 'seg' }, levels.map(([v, label]) => h('button', {
    'aria-pressed': String(prefs.level === v), onclick: () => { prefs.level = v; savePrefs(); render(root); },
  }, t(label))));
  return h('details', { class: 'card', open: optionsOpen, ontoggle: (e) => { optionsOpen = e.target.open; } },
    h('summary', null, t('Opciones por tipo')),
    opt('Nivel', seg),
    any('image') && opt('Imágenes', h('div', { class: 'row' },
      h('div', { class: 'grow' }, select('imgFormat', [['auto', 'Automático (el más liviano)'], ['jpeg', 'JPEG (máxima compatibilidad)'], ['webp', 'WebP'], ['same', 'Mismo formato que el original']])),
      h('div', { class: 'grow' }, select('imgMax', [[0, 'Tamaño original'], [3840, 'Hasta 3840 px'], [1920, 'Hasta 1920 px'], [1280, 'Hasta 1280 px'], [800, 'Hasta 800 px']])))),
    any('video') && opt('Video', h('div', { class: 'row' },
      h('div', { class: 'grow' }, select('videoAction', [['ai_best', 'Compresión IA (Mejor)'], ['keep_codec', 'Compresión (Compatibilidad 100%)'], ['mp4_solo', 'Cambiar formato a MP4'], ['mkv_solo', 'Cambiar formato a MKV']])),
      h('div', { class: 'grow' }, select('videoMax', [[0, 'Resolución automática'], [1080, 'Hasta 1080p'], [720, 'Hasta 720p'], [480, 'Hasta 480p']])))),
    any('audio') && opt('Audio', select('audioFormat', [['aac', 'M4A (AAC) — compatible'], ['opus', 'Opus — más liviano']])),
    any('pdf') && opt('PDF', select('pdfMode', [['lossless', 'Sin pérdida (mantiene el texto)'], ['raster', 'Máxima: páginas como imagen (escaneos)']]),
      prefs.pdfMode === 'raster' ? 'En modo máximo el texto del PDF deja de poder seleccionarse.' : ''),
    any('text', 'other') && opt('Otros archivos', select('otherMode', [['zip', 'ZIP (se abre en cualquier lado)'], ['ultra', '.ultra (compatible con la app de escritorio)']])),
    h('label', { class: 'check' }, h('input', { type: 'checkbox', checked: prefs.bundleZip, onchange: (e) => { prefs.bundleZip = e.target.checked; savePrefs(); } }), t('Al terminar, juntar todo en un solo ZIP')),
  );
}
let optionsOpen = false;

function itemRow(q) {
  const r = q.result;
  let state;
  if (q.state === 'wait') state = t('Pendiente');
  else if (q.state === 'run') state = `${t('Comprimiendo…')} ${q.progress > 0 ? Math.round(q.progress * 100) + '%' : ''}`;
  else if (q.state === 'err') state = `${t('Error')}: ${q.error}`;
  else if (q.state === 'kept') state = r.method;
  else state = `${fmtSize(q.file.size)} → ${fmtSize(r.blob.size)}`;
  const saving = q.state === 'ok' ? pct(q.file.size, r.blob.size) : null;
  return h('div', { class: `item ${q.state === 'ok' ? 'ok' : q.state === 'err' ? 'err' : q.state === 'run' ? 'active' : ''}`, dataset: { id: q.id } },
    h('div', { class: 'head' },
      h('div', { class: 'ico' }, KIND_ICON[q.kind]),
      h('div', { class: 'grow' },
        h('div', { class: 'name' }, r && q.state === 'ok' ? r.name : q.file.name),
        h('div', { class: 'sub state' }, state, saving != null && h('span', null, ' ', h('span', { class: 'badge' }, saving >= 0 ? `−${saving}%` : `+${-saving}%`))),
        q.state === 'wait' && h('div', { class: 'sub' }, fmtSize(q.file.size)),
        q.state === 'ok' && h('div', { class: 'sub' }, r.method)),
      !running && h('button', { class: 'x', 'aria-label': t('Quitar'), onclick: () => { queue = queue.filter((x) => x !== q); render(root); } }, '✕')),
    q.state === 'run' && h('div', { class: `bar ${q.progress > 0 ? '' : 'pulse'}` }, h('i', { style: `width:${Math.round(q.progress * 100)}%` })),
    (q.state === 'ok') && h('div', { class: 'row' },
      h('button', { class: 'btn small primary', onclick: () => saveBlob(r.blob, r.name) }, '⬇ ', t('Guardar')),
      canShareFiles() && h('button', { class: 'btn small', onclick: async () => { if (!(await shareBlob(r.blob, r.name))) toast(t('No se pudo compartir')); } }, '↗ ', t('Compartir'))),
  );
}

function summaryCard() {
  const done = queue.filter((q) => q.state === 'ok' || q.state === 'kept');
  if (!done.length || running) return null;
  const orig = done.reduce((s, q) => s + q.file.size, 0);
  const out = done.reduce((s, q) => s + q.result.blob.size, 0);
  return h('div', { class: 'summary' },
    h('div', null, t('Ahorro total'), ': ', h('b', null, fmtSize(orig - out)), ` (${pct(orig, out)}%)`),
    h('div', { class: 'muted' }, `${fmtSize(orig)} → ${fmtSize(out)} · ${done.length} ${t('archivo(s)')}`));
}

export function render(el) {
  root = el;
  const pending = queue.filter((q) => q.state === 'wait').length;
  const done = queue.filter((q) => q.state === 'ok' || q.state === 'kept');
  const drop = h('div', { class: 'drop' },
    h('div', { class: 'btns' },
      h('button', { class: 'btn primary big', disabled: running, onclick: async () => addFiles(await pickFiles({ accept: 'image/*,video/*' })) }, '🖼️ ', t('Fotos y videos')),
      h('button', { class: 'btn big', disabled: running, onclick: async () => addFiles(await pickFiles()) }, '📁 ', t('Archivos'))),
    h('div', { class: 'hint' }, t('Fotos, videos, audio, PDF, Word, Excel, ZIP… Todo se procesa en tu teléfono: nada se sube a internet.')));
  drop.addEventListener('dragover', (e) => { e.preventDefault(); drop.classList.add('over'); });
  drop.addEventListener('dragleave', () => drop.classList.remove('over'));
  drop.addEventListener('drop', (e) => { e.preventDefault(); drop.classList.remove('over'); if (!running) addFiles(Array.from(e.dataTransfer.files || [])); });

  el.replaceChildren(
    drop,
    optionsCard(),
    queue.length ? h('div', { class: 'list' }, queue.map(itemRow)) : h('div', { class: 'muted center' }, t('Todavía no agregaste archivos.')),
    queue.length ? h('div', { class: 'sticky' },
      summaryCard(),
      running
        ? h('button', { class: 'btn big danger', onclick: () => { cancel = true; toast(t('Se detiene al terminar el archivo actual')); } }, t('Cancelar'))
        : pending
          ? h('button', { class: 'btn primary big', id: 'btnStart', onclick: start }, `${t('Comprimir')} (${pending})`)
          : null,
      !running && h('div', { class: 'row' },
        done.length > 1 && h('button', { class: 'btn grow', onclick: saveAll }, '⬇ ', t('Guardar todo')),
        h('button', { class: 'btn grow', onclick: () => { queue = []; render(root); } }, t('Limpiar')))) : null,
  );
}

function refreshRow(q) {
  const old = root && root.querySelector(`.item[data-id="${q.id}"]`);
  if (old) old.replaceWith(itemRow(q));
}

async function saveAll() {
  const done = queue.filter((q) => q.state === 'ok' || q.state === 'kept');
  if (prefs.bundleZip || done.length > 6) {
    toast(t('Armando ZIP…'));
    const blob = await zipMany(done.map((q) => ({ name: q.result.name, blob: q.result.blob })));
    await saveBlob(blob, `ultra-compresor-${new Date().toISOString().slice(0, 10)}.zip`);
  } else {
    for (const q of done) { await saveBlob(q.result.blob, q.result.name); await new Promise((r) => setTimeout(r, 350)); }
  }
}

async function start() {
  if (running) return;
  running = true; cancel = false;
  let lock = null;
  try { lock = await navigator.wakeLock?.request('screen'); } catch { /* no disponible */ }
  try { native?.keepAwake(true); } catch { /* ignorar */ }
  render(root);
  const opts = { ...prefs };
  for (const q of queue) {
    if (cancel) break;
    if (q.state !== 'wait') continue;
    q.state = 'run'; q.progress = 0; refreshRow(q);
    let last = 0;
    try {
      const r = await compressFile(q.file, opts, (p) => {
        q.progress = Math.max(0, Math.min(1, p));
        const now = performance.now();
        if (now - last > 200) { last = now; refreshRow(q); }
      });
      q.result = r;
      q.state = r.kept ? 'kept' : 'ok';
      if (!r.kept) {
        recentsAdd({ name: r.name, origName: q.file.name, kind: q.kind, origSize: q.file.size, size: r.blob.size, method: r.method, blob: r.blob });
      }
    } catch (e) {
      q.state = 'err';
      q.error = (e && e.message) || String(e);
    }
    refreshRow(q);
  }
  try { lock && lock.release(); } catch { /* ignorar */ }
  try { native?.keepAwake(false); } catch { /* ignorar */ }
  running = false;
  render(root);
  const ok = queue.filter((q) => q.state === 'ok');
  if (ok.length && prefs.bundleZip && ok.length > 1) saveAll();
  if (ok.length) toast(t('¡Listo!'));
}
