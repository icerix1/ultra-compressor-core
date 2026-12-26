// Pestaña "Comprimir Experimental": misma disposición que la app de escritorio
// (lista Archivo / Tamaño / Estado, marco "Opciones por tipo", "Iniciar Compresión" y barra de progreso)
import { h, tb, lf, menu, fmtSize, fmtTime, kindOf, kindGroup, GROUP_NAME, saveBlob, saveResults, nativeWrite, ask, shareBlob, canShareFiles, pickFiles, toast, native } from './util.js';
import { prefs, savePrefs, recentsAdd } from './store.js';
import { t } from './i18n.js';
import { duplicatesDialog, heaviestDialog, trashDialog, similarDialog } from './ui-clean.js';
import { compressFile, zipMany, estimateSize, likelyNoGain, nativeVideo } from './compress.js';
import { compareDialog, trimDialog, canScan, scanDevice, loadDeviceFile, mediaRequest, devItem, trashList, rememberNoGain, filterDialog, secondsFor, learnSpeed, fmtDuration } from './ui-extra.js';

let root = null;
// {id, file, kind, state:'wait'|'run'|'ok'|'err'|'kept', progress, result, outSize, error, trim, saved}
// file es un File, o (búsqueda en el teléfono) un objeto liviano {name, size, type, lastModified, dev} que se lee al comprimir.
let queue = [];
const BATCH = 1024 ** 3; // reemplazo por tandas: cada cuánto se borran originales
const MAX_ROWS = 250; // con miles de archivos solo se dibuja una ventana de la lista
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
  if (q.outSize > q.file.size) return `✓ ${t('convertido')}${q.saved ? ' · ' + t('guardado') : ''}`;
  return `✓ −${pct(q.file.size, q.outSize)}%${q.saved ? ' · ' + t('guardado') : ''}`;
}

// Opciones por tipo: mismos textos que la app de escritorio
const OPTIONS = {
  image: ['Imagen:', 'imgFormat', [['auto', 'Compresión IA (Mejor)'], ['jpeg', 'Convertir + comprimir a JPG (JPEG)'], ['png', 'Convertir + comprimir a PNG'], ['webp', 'Convertir + comprimir a WEBP'], ['avif', 'AVIF (pesa menos, tarda mucho más)'], ['strip', 'Solo borrar datos ocultos (ubicación, cámara)'], ['still', 'Fotos con movimiento: quitar el video']]],
  video: ['Video:', 'videoAction', [['ai_best', 'Compresión IA (Mejor)'], ['keep_codec', 'Compresión (Compatibilidad 100%)'], ['mp4_solo', 'Cambiar formato a MP4'], ['mkv_solo', 'Cambiar formato a MKV'], ['audio_only', 'Extraer solo el audio'], ['gif', 'Convertir a GIF (hasta 12 s)']]],
  audio: ['Audio:', 'audioFormat', [['auto', 'Compresión IA (Mejor)'], ['aac', 'Convertir + comprimir a M4A (AAC)'], ['opus', 'Convertir + comprimir a OPUS'], ['voice', 'Modo voz (reuniones, notas de voz)']]],
  doc: ['Documento:', 'docMode', [['auto', 'Compresión IA (Mejor)'], ['raster', 'PDF: compresión máxima (páginas como imagen)'], ['bw', 'PDF escaneado: pasar a blanco y negro'], ['ultra', 'Forzar salida ULTRA (.ultra)']]],
};
const LEVELS = ['Nivel:', 'level', [['high', 'Alta calidad'], ['balanced', 'Equilibrado'], ['max', 'Máxima compresión']]];

function radioGroup([title, key, options]) {
  return h('div', { class: 'group' }, h('div', null, t(title)),
    options.map(([value, label]) => h('label', { class: 'radio' },
      h('input', { type: 'radio', name: 'opt-' + key, checked: prefs[key] === value, disabled: running, onchange: () => { prefs[key] = value; savePrefs(); updateEstimate(); } }),
      t(label))));
}

const currentOpts = () => ({
  fast: !!prefs.fast,
  level: prefs.level, imgFormat: prefs.imgFormat, imgMax: 0, videoAction: prefs.videoAction, videoMax: 0, audioFormat: prefs.audioFormat,
  pdfMode: ['raster', 'bw'].includes(prefs.docMode) ? prefs.docMode : 'lossless', forceUltra: prefs.docMode === 'ultra', otherMode: 'zip',
});

/** Antes de empezar: ahorro y tiempo estimados de lo pendiente. Durante la compresión: cuánto falta. */
function estimateText() {
  const opts = currentOpts();
  let orig = 0, out = 0, secs = 0;
  for (const q of queue) {
    if (q.state === 'run') { secs += secondsFor(q.kind, q.file.size) * (1 - q.progress); continue; }
    if (q.state !== 'wait') continue;
    orig += q.file.size;
    if (prefs.skipDone !== false && likelyNoGain(q.file, q.kind, { ...opts, trim: q.trim })) { out += q.file.size; continue; }
    out += Math.min(q.file.size, estimateSize(q.file, q.kind, opts)); secs += secondsFor(q.kind, q.file.size);
  }
  if (running) return secs > 0 ? `${t('Falta aproximadamente')} ${fmtDuration(secs)}` : '';
  if (!orig) return '';
  return `${t('Estimado')}: ${t('ahorro')} ~${fmtSize(orig - out)} (${pct(orig, out)}%) · ${t('tiempo')} ~${fmtDuration(secs)}`;
}
function updateEstimate() {
  const el = root && root.querySelector('#estimate');
  if (el) el.textContent = estimateText();
}

function optionsFrame() {
  const sel = queue.filter((q) => selected.has(q.id));
  const groups = [...new Set(sel.map((q) => kindGroup(q.kind)))];
  const one = sel.length === 1 ? sel[0] : null;
  const typeLine = !groups.length ? t('Tipo: -') : `${t(groups.length > 1 ? 'Tipos:' : 'Tipo:')} ${groups.map((g) => t(GROUP_NAME[g])).join(', ')}`;
  const canTrim = one && one.kind === 'video' && one.state === 'wait' && !running && !one.file.dev;
  const fileLine = `${t('Archivo:')} ${one ? one.file.name : sel.length > 1 ? `${sel.length} ${t('archivo(s)')}` : '-'}`;
  return lf(t('Opciones por tipo'),
    h('div', { class: 'info' }, typeLine),
    h('div', { class: 'info' }, fileLine),
    groups.map((g) => radioGroup(OPTIONS[g])),
    groups.length ? radioGroup(LEVELS) : null,
    groups.includes('image') ? h('label', { class: 'radio' },
      h('input', { type: 'checkbox', id: 'optFast', checked: !!prefs.fast, disabled: running, onchange: (e) => { prefs.fast = e.target.checked; savePrefs(); } }),
      t('Modo rápido (fotos: un solo formato; quedan un poco más pesadas)')) : null,
    groups.some((g) => ['image', 'video', 'audio'].includes(g)) ? h('label', { class: 'radio' },
      h('input', { type: 'checkbox', id: 'optSkip', checked: prefs.skipDone !== false, disabled: running, onchange: (e) => { prefs.skipDone = e.target.checked; savePrefs(); updateEstimate(); } }),
      t('Saltear lo que ya viene comprimido (WhatsApp y parecidos)')) : null,
    groups.includes('video') && native && native.transcode ? h('label', { class: 'radio' },
      h('input', { type: 'checkbox', id: 'optNative', checked: !!prefs.nativeVideo, disabled: running, onchange: (e) => { prefs.nativeVideo = e.target.checked; savePrefs(); } }),
      t('Video con el motor de Android (experimental, más rápido)')) : null,
    one && one.state === 'err' && h('div', { class: 'info', style: 'margin-top:6px' }, `${t('Error')}: ${one.error}`),
    canTrim && h('div', { class: 'row', style: 'margin-top:6px' },
      tb(t('Recortar video...'), async () => {
        const r = await trimDialog(one.file, one.trim);
        if (r !== undefined) { one.trim = r; render(root); }
      }),
      h('span', null, one.trim ? `${fmtTime(one.trim.start)} → ${fmtTime(one.trim.end)}` : t('Completo'))),
    one && isDone(one) && h('div', { class: 'info', style: 'margin-top:6px' }, `${t('Resultado:')} ${one.state === 'ok' ? `${fmtSize(one.file.size)} → ${fmtSize(one.outSize)} · ` : ''}${one.result.method}`),
    one && one.state === 'ok' && one.result.blob && h('div', { class: 'row center' },
      (one.kind === 'image' || one.kind === 'video') && !one.file.dev && tb(t('Comparar'), () => compareDialog(one.kind, one.file, one.result.blob)),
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
  const cur = queue.reduce((s, q) => s + (q.state === 'run' ? q.progress : 0), 0); // puede haber varios a la vez
  return (done + cur) / queue.length;
}

export function render(el) {
  root = el;
  const pending = queue.filter((q) => q.state === 'wait').length;
  const done = queue.filter(isDone);
  const saved = queue.filter((q) => q.state === 'ok' && q.result.blob);
  const orig = done.reduce((s, q) => s + q.file.size, 0), out = done.reduce((s, q) => s + q.outSize, 0);
  // Lista larga: se muestra desde el archivo en curso
  let from = 0;
  if (queue.length > MAX_ROWS) {
    const cur = queue.findIndex((q) => q.state === 'wait' || q.state === 'run');
    from = Math.max(0, Math.min(queue.length - MAX_ROWS, (cur < 0 ? queue.length : cur) - 3));
  }
  const shown = queue.slice(from, from + MAX_ROWS);

  const left = h('div', { class: 'left' },
    h('div', null, t('Archivos para compresión experimental:')),
    h('div', { class: 'row' },
      menu(t('Agregar ▾'), [
        [t('Archivos...'), async () => { if (!running) addFiles(await pickFiles()); }],
        [t('Fotos y videos...'), async () => { if (!running) addFiles(await pickFiles({ accept: 'image/*,video/*' })); }],
      ]),
      tb(t('Limpiar'), () => { queue = []; selected = new Set(); render(root); }, { disabled: running }),
      tb(t('Seleccionar todo'), () => { selected = new Set(queue.map((q) => q.id)); render(root); })),
    canScan() ? h('div', { class: 'row' },
      menu(t('Buscar en el teléfono ▾'), [
        [t('Todo: fotos, videos y audio'), () => scan('iva')],
        [t('Todas las fotos'), () => scan('i')],
        [t('Todos los videos'), () => scan('v')],
        [t('Todo el audio'), () => scan('a')],
        null,
        [t('Una carpeta (incluye documentos)...'), () => scan('folder')],
        null,
        [t('Los más pesados...'), () => { if (!running) heaviestDialog(addScanned); }],
        [t('Buscar duplicados...'), () => { if (!running) duplicatesDialog(() => render(root)); }],
        [t('Fotos parecidas...'), () => { if (!running) similarDialog(() => render(root)); }],
      ]),
      tb(`${t('Papelera')} (${trashList().length})`, () => trashDialog(() => render(root)), { id: 'btnTrash' })) : null,
    h('div', { class: 'tablebox' },
      h('table', { class: 'grid' },
        h('colgroup', null, h('col', { style: 'width:44%' }), h('col', { style: 'width:22%' }), h('col', { style: 'width:34%' })),
        h('thead', null, h('tr', null, h('th', null, t('Archivo')), h('th', null, t('Tamaño')), h('th', null, t('Estado')))),
        h('tbody', null, shown.map(rowEl)))),
    queue.length ? h('div', { class: 'info', id: 'count' },
      `${queue.length} ${t('archivo(s)')} · ${fmtSize(queue.reduce((s, q) => s + q.file.size, 0))}${queue.length > shown.length ? ` · ${t('se muestran')} ${from + 1}–${from + shown.length}` : ''}`) : null);

  const right = h('div', { class: 'right' },
    optionsFrame(),
    h('div', { class: 'row center', style: 'margin-top:8px' },
      running
        ? tb(t('Cancelar'), () => { cancel = true; toast(t('Se detiene al terminar el archivo actual')); })
        : tb(t('Iniciar Compresión'), start, { id: 'btnStart', disabled: !pending })),
    h('div', { class: 'pbar', id: 'pbar' }, h('i', { style: `width:${Math.round(overall() * 100)}%` })),
    h('div', { class: 'center', id: 'estimate', style: 'margin-top:6px' }, estimateText()),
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
  updateEstimate();
}

/** App Android: agrega a la lista todo lo que el teléfono tiene de los tipos que la app sabe comprimir. */
async function scan(kinds) {
  if (running) return;
  toast(t('Buscando archivos…'));
  const { files, denied, cancelled } = await scanDevice(kinds);
  if (cancelled) return;
  const have = new Set(queue.filter((q) => q.file.dev).map((q) => q.file.dev.key));
  let fresh = files.filter((f) => !have.has(f.dev.key));
  if (fresh.length) {
    fresh = await filterDialog(fresh); // tamaño mínimo, antigüedad y carpetas
    if (!fresh) return;
    if (!fresh.length) { toast(t('Con esos filtros no queda ningún archivo')); return; }
  }
  if (!fresh.length) {
    toast(t(denied ? 'Sin permiso para ver los archivos del teléfono' : files.length ? 'Esos archivos ya están en la lista' : 'No se encontraron archivos para comprimir'));
    return;
  }
  addScanned(fresh);
}

/** Agrega archivos del teléfono a la lista y los deja elegidos (así se ven las opciones de todos los tipos). */
function addScanned(files) {
  const have = new Set(queue.filter((q) => q.file.dev).map((q) => q.file.dev.key));
  const fresh = files.filter((f) => !have.has(f.dev.key));
  if (!fresh.length) { toast(t('Esos archivos ya están en la lista')); return; }
  const first = seq + 1;
  addFiles(fresh);
  selected = new Set(queue.filter((q) => q.id >= first).map((q) => q.id));
  render(root);
  toast(`${fresh.length} ${t('archivo(s)')} · ${fmtSize(fresh.reduce((s, f) => s + f.size, 0))}. ${t('Elegí las opciones y tocá Iniciar Compresión')}`);
}

const resultItem = (q) => ({ blob: q.result.blob, name: q.result.name, orig: { name: q.file.name, size: q.file.size, lastModified: q.file.lastModified } });

async function saveAll() {
  const done = queue.filter((q) => q.state === 'ok' && q.result.blob);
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
  // Archivos encontrados en el teléfono: cada comprimido se guarda solo (no entrarían todos en memoria)
  const dev = queue.filter((q) => q.state === 'wait' && q.file.dev);
  let devMode = 'copy', batches = false;
  if (dev.length) {
    const lines = [`${dev.length} ${t('archivo(s) del teléfono')} (${fmtSize(dev.reduce((s, q) => s + q.file.size, 0))}).`,
      t('Cada comprimido se guarda solo al terminar. ¿Qué hago con los originales?')];
    if (dev.some((q) => q.file.dev.doc)) lines.push(t('Los archivos de una carpeta nunca se borran: el comprimido queda como copia.'));
    const canReplace = native.canReplace() && dev.some((q) => !q.file.dev.doc);
    if (canReplace) lines.push(t('A la papelera: se pueden recuperar durante 30 días, pero el espacio se libera recién al vaciarla.'));
    devMode = await ask(lines.join('\n'), [canReplace && ['trash', t('Reemplazar (originales a la papelera)')], canReplace && ['delete', t('Reemplazar y borrar ya')], ['copy', t('Conservar')], [null, t('Cancelar')]].filter(Boolean));
    if (!devMode) return;
    // Mucho para borrar: por tandas se libera espacio durante el proceso (hace falta si el teléfono está lleno)
    if (devMode === 'delete' && dev.reduce((s, q) => s + q.file.size, 0) > BATCH) {
      const when = await ask(`${t('¿Cuándo borro los originales?')}\n${t('Por tandas va liberando espacio, pero la compresión espera tu confirmación cada vez. Al final conviene si lo dejás trabajando solo.')}`,
        [['batch', `${t('Cada')} ${fmtSize(BATCH)}`], ['end', t('Todo al final')], [null, t('Cancelar')]]);
      if (!when) return;
      batches = when === 'batch';
    }
  }
  running = true; cancel = false;
  let lock = null;
  try { lock = await navigator.wakeLock?.request('screen'); } catch { /* no disponible */ }
  try { native?.keepAwake(true); } catch { /* ignorar */ }
  render(root);
  const opts = currentOpts();
  // Aviso de avance (app Android): notificación, y sigue trabajando aunque salgas de la app
  const total = queue.filter((q) => q.state === 'wait').length;
  let n = 0, lastNote = 0;
  const note = (q, force) => {
    const now = performance.now();
    if (!native || !native.work || (!force && now - lastNote < 1500)) return;
    lastNote = now;
    try { native.work(`${n}/${total} · ${q.file.name}`, Math.round(overall() * 100)); } catch { /* ignorar */ }
  };
  const toDelete = [];
  let saveFails = 0, waitingBytes = 0, deleted = 0, declined = false;
  // Borra los originales ya comprimidos y guardados (Android pide confirmación; con la app en segundo plano espera a que vuelvas)
  const flush = async (q) => {
    if (devMode === 'copy' || declined || !toDelete.length) return false;
    try { if (!native.isForeground()) native.work(t('Tocá para confirmar y liberar espacio'), Math.round(overall() * 100)); } catch { /* ignorar */ }
    const ids = toDelete.splice(0);
    const n = await mediaRequest(ids, devMode);
    deleted += n; waitingBytes = 0;
    if (n < ids.length) declined = true; // dijo que no: no se vuelve a preguntar
    if (q) note(q, true);
    return n > 0;
  };
  const saveDev = (q, r) => nativeWrite(r.blob, r.name, false, { gallery: true, taken: q.file.lastModified });
  // Lo que ya viene comprimido se saltea sin leerlo
  if (prefs.skipDone !== false) {
    for (const q of queue) {
      if (q.state !== 'wait' || !likelyNoGain(q.file, q.kind, { ...opts, trim: q.trim })) continue;
      q.state = 'kept'; q.outSize = q.file.size; q.result = { kept: true, name: q.file.name, method: t('Ya viene comprimido: se salteó') };
      if (q.file.dev) rememberNoGain(q.file);
    }
  }
  // Primero lo que más espacio libera: si cortás a la mitad, ya recuperaste lo más importante
  const gain = (q) => (q.state === 'wait' ? q.file.size - Math.min(q.file.size, estimateSize(q.file, q.kind, opts)) : -1);
  const gains = new Map(queue.map((q) => [q, gain(q)]));
  queue.sort((a, b) => (a.state === 'wait') === (b.state === 'wait') ? gains.get(b) - gains.get(a) : a.state === 'wait' ? 1 : -1);
  render(root);
  // Las fotos se procesan varias a la vez (usan todos los núcleos); videos y documentos pesados, de a uno
  const cores = navigator.hardwareConcurrency || 4;
  const POOL = cores >= 6 ? 3 : cores >= 4 ? 2 : 1;
  const active = new Set();
  const processOne = async (q, share) => {
    let last = 0;
    const t0 = performance.now();
    try {
      const prog = (p) => {
        q.progress = Math.max(0, Math.min(1, p));
        const now = performance.now();
        if (now - last > 200) { last = now; refreshRow(q); note(q); }
      };
      let r = null;
      if (q.kind === 'video' && prefs.nativeVideo) r = await nativeVideo(q.file, { ...opts, trim: q.trim }, prog);
      if (!r) {
        const file = q.file.dev ? await loadDeviceFile(q.file) : q.file;
        r = await compressFile(file, { ...opts, trim: q.trim }, prog);
      }
      q.result = r;
      q.outSize = r.kept ? q.file.size : r.blob.size;
      q.state = r.kept ? 'kept' : 'ok';
      learnSpeed(q.kind, q.file.size, (performance.now() - t0) / 1000 / share);
      if (q.file.dev) {
        if (r.kept) {
          rememberNoGain(q.file);
        } else if ((await saveDev(q, r)) >= 0 || ((await flush(q)) && (await saveDev(q, r)) >= 0)) { // sin espacio: libera y reintenta
          q.saved = true; saveFails = 0;
          if (!q.file.dev.doc) { toDelete.push(devItem(q.file)); waitingBytes += q.file.size; }
          if (batches && waitingBytes >= BATCH) await flush(q);
        } else {
          q.state = 'err'; q.error = t('No se pudo guardar el archivo');
          if (++saveFails >= 3) { cancel = true; toast(t('No se puede guardar: ¿queda espacio en el teléfono? Se detuvo la compresión')); }
        }
        q.result = { name: r.name, method: r.method, blob: null }; // se libera la memoria
      } else if (!r.kept) {
        recentsAdd({ name: r.name, origName: q.file.name, kind: q.kind, origSize: q.file.size, origDate: q.file.lastModified, size: r.blob.size, method: r.method, blob: r.blob });
      }
    } catch (e) {
      q.state = 'err';
      q.error = (e && e.message) || String(e);
    }
    refreshRow(q);
  };
  for (const q of queue) {
    if (cancel) break;
    if (q.state !== 'wait') continue;
    const light = q.kind === 'image' && !/\.tiff?$/i.test(q.file.name);
    if (light) { while (active.size >= POOL) await Promise.race(active); }
    else await Promise.all(active);
    if (cancel) break;
    n++;
    q.state = 'run'; q.progress = 0; refreshRow(q); note(q, true);
    const job = processOne(q, light ? Math.min(POOL, active.size + 1) : 1);
    active.add(job);
    job.finally(() => active.delete(job));
    if (!light) await job;
  }
  await Promise.all(active);
  try { lock && lock.release(); } catch { /* ignorar */ }
  try { native?.keepAwake(false); } catch { /* ignorar */ }
  running = false;
  render(root);
  const done = queue.filter(isDone);
  const orig = done.reduce((s, q) => s + q.file.size, 0), out = done.reduce((s, q) => s + q.outSize, 0);
  try { native?.workDone?.(`${t('¡Listo!')} ${t('Ahorro total')}: ${fmtSize(orig - out)} (${pct(orig, out)}%)`); } catch { /* ignorar */ }
  if (queue.some((q) => q.state === 'ok')) toast(t('¡Listo!'));
  // Reemplazo: recién ahora, con los comprimidos ya guardados, se borran los originales (Android pide confirmación)
  if (devMode !== 'copy' && (toDelete.length || deleted)) {
    await flush(null);
    render(root);
    toast(deleted ? `${deleted} ${t(devMode === 'trash' ? 'originales enviados a la papelera (30 días). Vaciala para liberar el espacio' : 'originales reemplazados por su versión comprimida')}` : t('Se conservaron los originales; los comprimidos quedaron guardados aparte'));
  }
}
