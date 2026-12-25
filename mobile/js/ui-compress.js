// Pestaña "Comprimir Experimental": misma disposición que la app de escritorio
// (lista Archivo / Tamaño / Estado, marco "Opciones por tipo", "Iniciar Compresión" y barra de progreso)
import { h, tb, lf, menu, fmtSize, kindOf, kindGroup, GROUP_NAME, saveBlob, saveResults, shareBlob, canShareFiles, pickFiles, toast, native } from './util.js';
import { prefs, savePrefs, recentsAdd } from './store.js';
import { t } from './i18n.js';
import { compressFile, zipMany } from './compress.js';

let root = null;
let queue = []; // {id, file, kind, state:'wait'|'run'|'ok'|'err'|'kept', progress, result, error}
let selected = new Set();
let running = false, cancel = false, seq = 0;

export function addFiles(files) {
  let last = null;
  for (const file of files) {
    if (!file || !file.size) continue;
    last = { id: ++seq, file, kind: kindOf(file), state: 'wait', progress: 0 };
    queue.push(last);
  }
  if (last && selected.size <= 1) selected = new Set([last.id]);
  if (root) render(root);
}

const pct = (a, b) => (a > 0 ? Math.min(b > 0 ? 99 : 100, Math.round((1 - b / a) * 100)) : 0);
const isDone = (q) => q.state === 'ok' || q.state === 'kept';

function stateText(q) {
  if (q.state === 'wait') return t('Pendiente');
  if (q.state === 'run') return `${t('Comprimiendo…')}${q.progress > 0 ? ' ' + Math.round(q.progress * 100) + '%' : ''}`;
  if (q.state === 'err') return t('Error');
  if (q.state === 'kept') return t('Sin cambios');
  return `✓ −${pct(q.file.size, q.result.blob.size)}%`;
}

// Opciones por tipo: mismos textos que la app de escritorio
const OPTIONS = {
  image: ['Imagen:', 'imgFormat', [['auto', 'Compresión IA (Mejor)'], ['jpeg', 'Convertir + comprimir a JPG (JPEG)'], ['png', 'Convertir + comprimir a PNG'], ['webp', 'Convertir + comprimir a WEBP']]],
  video: ['Video:', 'videoAction', [['ai_best', 'Compresión IA (Mejor)'], ['keep_codec', 'Compresión (Compatibilidad 100%)'], ['mp4_solo', 'Cambiar formato a MP4'], ['mkv_solo', 'Cambiar formato a MKV']]],
  audio: ['Audio:', 'audioFormat', [['auto', 'Compresión IA (Mejor)'], ['aac', 'Convertir + comprimir a M4A (AAC)'], ['opus', 'Convertir + comprimir a OPUS']]],
  doc: ['Documento:', 'docMode', [['auto', 'Compresión IA (Mejor)'], ['raster', 'PDF: compresión máxima (páginas como imagen)'], ['ultra', 'Forzar salida ULTRA (.ultra)']]],
};
const LEVELS = ['Nivel:', 'level', [['high', 'Alta calidad'], ['balanced', 'Equilibrado'], ['max', 'Máxima compresión']]];

function radioGroup([title, key, options]) {
  return h('div', { class: 'group' }, h('div', null, t(title)),
    options.map(([value, label]) => h('label', { class: 'radio' },
      h('input', { type: 'radio', name: 'opt-' + key, checked: prefs[key] === value, disabled: running, onchange: () => { prefs[key] = value; savePrefs(); } }),
      t(label))));
}

function optionsFrame() {
  const sel = queue.filter((q) => selected.has(q.id));
  const groups = [...new Set(sel.map((q) => kindGroup(q.kind)))];
  const one = sel.length === 1 ? sel[0] : null;
  const typeLine = !groups.length ? t('Tipo: -') : `${t(groups.length > 1 ? 'Tipos:' : 'Tipo:')} ${groups.map((g) => t(GROUP_NAME[g])).join(', ')}`;
  const fileLine = `${t('Archivo:')} ${one ? one.file.name : sel.length > 1 ? `${sel.length} ${t('archivo(s)')}` : '-'}`;
  return lf(t('Opciones por tipo'),
    h('div', { class: 'info' }, typeLine),
    h('div', { class: 'info' }, fileLine),
    groups.map((g) => radioGroup(OPTIONS[g])),
    groups.length ? radioGroup(LEVELS) : null,
    one && one.state === 'err' && h('div', { class: 'info', style: 'margin-top:6px' }, `${t('Error')}: ${one.error}`),
    one && isDone(one) && h('div', { class: 'info', style: 'margin-top:6px' }, `${t('Resultado:')} ${one.state === 'ok' ? `${fmtSize(one.file.size)} → ${fmtSize(one.result.blob.size)} · ` : ''}${one.result.method}`),
    one && one.state === 'ok' && h('div', { class: 'row center' },
      tb(t('Guardar'), () => saveResults([resultItem(one)])),
      canShareFiles() && tb(t('Compartir'), async () => { if (!(await shareBlob(one.result.blob, one.result.name))) toast(t('No se pudo compartir')); })));
}

function rowEl(q) {
  return h('tr', { class: selected.has(q.id) ? 'sel' : '', dataset: { id: q.id }, onclick: () => { selected = new Set([q.id]); render(root); } },
    h('td', { title: q.file.name }, q.state === 'ok' ? q.result.name : q.file.name),
    h('td', { class: 'num' }, fmtSize(q.file.size)),
    h('td', null, stateText(q)));
}

function overall() {
  if (!queue.length) return 0;
  const done = queue.filter((q) => q.state !== 'wait' && q.state !== 'run').length;
  const cur = queue.find((q) => q.state === 'run');
  return (done + (cur ? cur.progress : 0)) / queue.length;
}

export function render(el) {
  root = el;
  const pending = queue.filter((q) => q.state === 'wait').length;
  const done = queue.filter(isDone);
  const saved = queue.filter((q) => q.state === 'ok');
  const orig = done.reduce((s, q) => s + q.file.size, 0), out = done.reduce((s, q) => s + q.result.blob.size, 0);

  const left = h('div', { class: 'left' },
    h('div', null, t('Archivos para compresión experimental:')),
    h('div', { class: 'row' },
      menu(t('Agregar ▾'), [
        [t('Archivos...'), async () => { if (!running) addFiles(await pickFiles()); }],
        [t('Fotos y videos...'), async () => { if (!running) addFiles(await pickFiles({ accept: 'image/*,video/*' })); }],
      ]),
      tb(t('Limpiar'), () => { queue = []; selected = new Set(); render(root); }, { disabled: running }),
      tb(t('Seleccionar todo'), () => { selected = new Set(queue.map((q) => q.id)); render(root); })),
    h('div', { class: 'tablebox' },
      h('table', { class: 'grid' },
        h('colgroup', null, h('col', { style: 'width:44%' }), h('col', { style: 'width:22%' }), h('col', { style: 'width:34%' })),
        h('thead', null, h('tr', null, h('th', null, t('Archivo')), h('th', null, t('Tamaño')), h('th', null, t('Estado')))),
        h('tbody', null, queue.map(rowEl)))));

  const right = h('div', { class: 'right' },
    optionsFrame(),
    h('div', { class: 'row center', style: 'margin-top:8px' },
      running
        ? tb(t('Cancelar'), () => { cancel = true; toast(t('Se detiene al terminar el archivo actual')); })
        : tb(t('Iniciar Compresión'), start, { id: 'btnStart', disabled: !pending })),
    h('div', { class: 'pbar', id: 'pbar' }, h('i', { style: `width:${Math.round(overall() * 100)}%` })),
    done.length && !running ? h('div', { class: 'center', id: 'summary', style: 'margin-top:6px' },
      `${t('Ahorro total')}: ${fmtSize(orig - out)} (${pct(orig, out)}%) · ${fmtSize(orig)} → ${fmtSize(out)}`) : null,
    saved.length > 1 && !running ? h('div', { class: 'row center' }, tb(t('Guardar todo'), saveAll)) : null);

  el.replaceChildren(h('div', { class: 'cols' }, left, right));
}

function refreshRow(q) {
  const old = root && root.querySelector(`tr[data-id="${q.id}"]`);
  if (old) old.replaceWith(rowEl(q));
  const bar = root && root.querySelector('#pbar > i');
  if (bar) bar.style.width = Math.round(overall() * 100) + '%';
}

const resultItem = (q) => ({ blob: q.result.blob, name: q.result.name, orig: { name: q.file.name, size: q.file.size, lastModified: q.file.lastModified } });

async function saveAll() {
  const done = queue.filter((q) => q.state === 'ok');
  if (done.length > 6 && !native) {
    toast(t('Armando ZIP…'));
    const blob = await zipMany(done.map((q) => ({ name: q.result.name, blob: q.result.blob })));
    await saveBlob(blob, `ultra-compresor-${new Date().toISOString().slice(0, 10)}.zip`);
  } else {
    await saveResults(done.map(resultItem));
  }
}

async function start() {
  if (running) return;
  running = true; cancel = false;
  let lock = null;
  try { lock = await navigator.wakeLock?.request('screen'); } catch { /* no disponible */ }
  try { native?.keepAwake(true); } catch { /* ignorar */ }
  render(root);
  const opts = {
    level: prefs.level, imgFormat: prefs.imgFormat, imgMax: 0, videoAction: prefs.videoAction, videoMax: 0, audioFormat: prefs.audioFormat,
    pdfMode: prefs.docMode === 'raster' ? 'raster' : 'lossless', forceUltra: prefs.docMode === 'ultra', otherMode: 'zip',
  };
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
        recentsAdd({ name: r.name, origName: q.file.name, kind: q.kind, origSize: q.file.size, origDate: q.file.lastModified, size: r.blob.size, method: r.method, blob: r.blob });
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
  if (queue.some((q) => q.state === 'ok')) toast(t('¡Listo!'));
}
