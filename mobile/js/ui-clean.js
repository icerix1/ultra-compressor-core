// Limpieza del teléfono (app Android): archivos más pesados, duplicados y papelera
import { h, tb, fmtSize, openModal, toast, ask } from './util.js';
import { t } from './i18n.js';
import { scanDevice, loadDeviceFile, mediaRequest, devItem, trashList, trashForget, TRASH_DAYS } from './ui-extra.js';

const fmtDate = (ms) => (ms ? new Date(ms).toLocaleDateString() : '');

/** Lista con casillas. rows: [{label, sub, checked}]. Devuelve {el, picked()}. */
function checkList(rows, onchange) {
  const boxes = rows.map((r) => h('input', { type: 'checkbox', checked: !!r.checked, onchange }));
  const el = h('div', { class: 'filter-folders', style: 'max-height:46vh' }, rows.map((r, i) =>
    r.head ? h('div', { class: 'clean-head' }, r.head)
      : h('label', null, boxes[i], r.img ? h('img', { src: r.img, style: 'width:64px;height:64px;object-fit:cover;border-radius:4px;margin-right:6px;flex:none' }) : null, h('span', null, r.label, r.sub ? h('div', { class: 'muted' }, r.sub) : null))));
  return { el, picked: () => rows.map((r, i) => (!r.head && boxes[i].checked ? r : null)).filter(Boolean), setAll: (on) => { boxes.forEach((b) => { b.checked = on; }); onchange(); } };
}

/** Pregunta cómo sacar los archivos y lo hace. Devuelve cuántos se sacaron. */
async function removeFiles(files) {
  if (!files.length) return 0;
  const size = fmtSize(files.reduce((s, f) => s + f.size, 0));
  const mode = await ask(`${files.length} ${t('archivo(s)')} · ${size}\n${t('A la papelera: se pueden recuperar durante 30 días, pero el espacio se libera recién al vaciarla.')}`,
    [['trash', t('A la papelera')], ['delete', t('Borrar ya')], [null, t('Cancelar')]]);
  if (!mode) return 0;
  const n = await mediaRequest(files.map(devItem), mode);
  toast(n ? `${n} ${t(mode === 'trash' ? 'archivo(s) enviados a la papelera' : 'archivo(s) borrados')}` : t('No se borró nada'));
  return n;
}

// ------------------------------------------------------------ Los más pesados
export async function heaviestDialog(onCompress) {
  toast(t('Buscando archivos…'));
  const { files, denied } = await scanDevice('iva', { all: true });
  if (!files.length) { toast(t(denied ? 'Sin permiso para ver los archivos del teléfono' : 'No se encontraron archivos')); return; }
  let top = [...files].sort((a, b) => b.size - a.size).slice(0, 50);
  const box = h('div');
  const close = openModal(box, { wide: true });
  const draw = () => {
    const summary = h('div', { class: 'center', style: 'margin:6px 0;font-weight:700' });
    const list = checkList(top.map((f) => ({ f, label: `${fmtSize(f.size)} · ${f.name}`, sub: `${f.dev.path || ''} · ${fmtDate(f.lastModified)}` })), () => update());
    const update = () => { const p = list.picked(); summary.textContent = `${p.length} ${t('elegido(s)')} · ${fmtSize(p.reduce((s, r) => s + r.f.size, 0))}`; };
    update();
    box.replaceChildren(
      h('div', { class: 'title' }, t('Los 50 archivos más pesados')),
      list.el, summary,
      h('div', { class: 'row center' },
        tb(t('Comprimir estos'), () => { const p = list.picked().map((r) => r.f); if (p.length) { close(); onCompress(p); } }, { id: 'heavyCompress' }),
        tb(t('Quitar del teléfono'), async () => {
          const p = list.picked().map((r) => r.f);
          if (await removeFiles(p)) { const gone = new Set(p.map((f) => f.dev.key)); top = top.filter((f) => !gone.has(f.dev.key)); draw(); }
        }),
        tb(t('Cerrar'), () => close())));
  };
  draw();
}

// ------------------------------------------------------------ Duplicados
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');

/** Huella del contenido. Hasta 24 MB se lee entero; si es más grande, tres tramos de 4 MB (inicio, medio y final). */
async function signature(f) {
  const PART = 4 * 1024 * 1024;
  const get = async (url) => { const r = await fetch(url); if (!r.ok) throw new Error('read'); return new Uint8Array(await r.arrayBuffer()); };
  let data;
  if (f.size <= 24 * 1024 * 1024) data = await get(f.dev.url);
  else {
    const offs = [0, Math.floor((f.size - PART) / 2), f.size - PART];
    const parts = [];
    for (const o of offs) parts.push(await get(`${f.dev.url}?o=${o}&n=${PART}`));
    data = new Uint8Array(parts.reduce((s, p) => s + p.length, 0));
    let at = 0; for (const p of parts) { data.set(p, at); at += p.length; }
  }
  return hex(await crypto.subtle.digest('SHA-256', data));
}

export async function duplicatesDialog(onclose) {
  toast(t('Buscando archivos…'));
  const { files, denied } = await scanDevice('iva', { all: true });
  if (!files.length) { toast(t(denied ? 'Sin permiso para ver los archivos del teléfono' : 'No se encontraron archivos')); return; }
  // Candidatos: archivos que pesan exactamente lo mismo
  const bySize = new Map();
  for (const f of files) { if (f.size < 20e3) continue; const l = bySize.get(f.size) || []; l.push(f); bySize.set(f.size, l); }
  const cands = [...bySize.values()].filter((l) => l.length > 1).flat();
  const box = h('div');
  let stop = false;
  const close = openModal(box, { wide: true, onclose: () => { stop = true; if (onclose) onclose(); } });
  const status = h('div', { class: 'center', id: 'dupStatus', style: 'margin:14px 0' });
  box.replaceChildren(h('div', { class: 'title' }, t('Buscar duplicados')), status, h('div', { class: 'row center' }, tb(t('Cancelar'), () => close())));
  // Se confirma comparando el contenido
  const bySig = new Map();
  for (let i = 0; i < cands.length && !stop; i++) {
    status.textContent = `${t('Comparando')} ${i + 1}/${cands.length}…`;
    try { const k = `${cands[i].size}|${await signature(cands[i])}`; const l = bySig.get(k) || []; l.push(cands[i]); bySig.set(k, l); } catch { /* no se pudo leer: no se toca */ }
  }
  if (stop) return;
  let groups = [...bySig.values()].filter((l) => l.length > 1)
    .map((l) => l.sort((a, b) => (a.lastModified || 0) - (b.lastModified || 0))) // se conserva el más antiguo
    .sort((a, b) => b[0].size * (b.length - 1) - a[0].size * (a.length - 1));
  const draw = () => {
    if (!groups.length) {
      box.replaceChildren(h('div', { class: 'title' }, t('Buscar duplicados')), h('div', { class: 'center', id: 'dupStatus', style: 'margin:14px 0' }, t('No hay archivos duplicados')),
        h('div', { class: 'row center' }, tb(t('Cerrar'), () => close())));
      return;
    }
    const rows = [];
    for (const g of groups.slice(0, 200)) {
      rows.push({ head: `${g[0].name} · ${fmtSize(g[0].size)} · ${g.length} ${t('iguales')}` });
      g.forEach((f, i) => rows.push({ f, g, checked: i > 0, label: `${f.dev.path || ''}/${f.name}`, sub: `${fmtDate(f.lastModified)}${i === 0 ? ' · ' + t('se conserva') : ''}` }));
    }
    const summary = h('div', { class: 'center', id: 'dupSummary', style: 'margin:6px 0;font-weight:700' });
    // Nunca se quitan todas las copias de un grupo: si están todas marcadas, se salva la primera
    const chosen = () => {
      const p = list.picked(), count = new Map();
      for (const r of p) count.set(r.g, (count.get(r.g) || 0) + 1);
      return p.filter((r) => !(count.get(r.g) === r.g.length && r.f === r.g[0])).map((r) => r.f);
    };
    const list = checkList(rows, () => update());
    const update = () => { const c = chosen(); summary.textContent = `${t('Se quitan')} ${c.length} ${t('copia(s)')} · ${fmtSize(c.reduce((s, f) => s + f.size, 0))}`; };
    update();
    box.replaceChildren(
      h('div', { class: 'title' }, t('Archivos duplicados')),
      h('div', { class: 'muted' }, t('Están marcadas las copias que sobran. De cada grupo siempre queda al menos uno.')),
      list.el, summary,
      h('div', { class: 'row center' },
        tb(t('Quitar las marcadas'), async () => {
          const c = chosen();
          if (await removeFiles(c)) {
            const gone = new Set(c.map((f) => f.dev.key));
            groups = groups.map((g) => g.filter((f) => !gone.has(f.dev.key))).filter((g) => g.length > 1);
            draw();
          }
        }, { id: 'dupRemove' }),
        tb(t('Cerrar'), () => close())));
  };
  draw();
}

// ------------------------------------------------------------ Fotos parecidas (ráfagas, tomas repetidas)
const NEAR_MS = 120e3; // solo se comparan fotos sacadas con menos de 2 minutos de diferencia
/** Huella visual de la foto (64 bits: qué lado de cada par de puntos vecinos es más claro) y una miniatura. */
async function lookOf(f) {
  const file = await loadDeviceFile(f);
  const bmp = await createImageBitmap(file, { resizeWidth: 96, resizeHeight: 96, resizeQuality: 'low' });
  const th = document.createElement('canvas'); th.width = th.height = 96; th.getContext('2d').drawImage(bmp, 0, 0);
  const c = document.createElement('canvas'); c.width = 9; c.height = 8;
  const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(bmp, 0, 0, 9, 8);
  bmp.close?.();
  const d = g.getImageData(0, 0, 9, 8).data, bits = [];
  const lum = (i) => d[i * 4] * 77 + d[i * 4 + 1] * 150 + d[i * 4 + 2] * 29;
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) bits.push(lum(y * 9 + x) > lum(y * 9 + x + 1) ? 1 : 0);
  return { bits, thumb: th.toDataURL('image/jpeg', 0.6) };
}
const differ = (a, b) => { let n = 0; for (let i = 0; i < 64; i++) if (a[i] !== b[i]) n++; return n; };

export async function similarDialog(onclose) {
  toast(t('Buscando archivos…'));
  const { files, denied } = await scanDevice('i', { all: true });
  if (!files.length) { toast(t(denied ? 'Sin permiso para ver los archivos del teléfono' : 'No se encontraron archivos')); return; }
  const sorted = files.filter((f) => f.size > 20e3 && f.lastModified).sort((a, b) => a.lastModified - b.lastModified);
  const near = (i, j) => i >= 0 && j < sorted.length && sorted[j].lastModified - sorted[i].lastModified <= NEAR_MS;
  const cands = sorted.filter((f, i) => near(i - 1, i) || near(i, i + 1));
  const box = h('div');
  let stop = false;
  const close = openModal(box, { wide: true, onclose: () => { stop = true; if (onclose) onclose(); } });
  const status = h('div', { class: 'center', id: 'simStatus', style: 'margin:14px 0' });
  box.replaceChildren(h('div', { class: 'title' }, t('Fotos parecidas')), status, h('div', { class: 'row center' }, tb(t('Cancelar'), () => close())));
  const look = new Map();
  let done = 0;
  const work = async () => {
    for (;;) {
      const f = cands[done++];
      if (!f || stop) return;
      status.textContent = `${t('Comparando')} ${Math.min(done, cands.length)}/${cands.length}…`;
      try { look.set(f, await lookOf(f)); } catch { /* no se pudo abrir: no se toca */ }
    }
  };
  await Promise.all([work(), work(), work()]);
  if (stop) return;
  // Grupos: fotos seguidas en el tiempo que además se ven casi iguales
  let groups = [], cur = [];
  for (const f of cands) {
    const l = look.get(f);
    if (!l) continue;
    const last = cur[cur.length - 1];
    if (last && f.lastModified - last.lastModified <= NEAR_MS && differ(l.bits, look.get(last).bits) <= 9) cur.push(f);
    else { if (cur.length > 1) groups.push(cur); cur = [f]; }
  }
  if (cur.length > 1) groups.push(cur);
  // En cada grupo se propone conservar la que más pesa (suele ser la más nítida)
  groups = groups.map((g) => { const keep = g.reduce((a, b) => (b.size > a.size ? b : a)); return [keep, ...g.filter((f) => f !== keep)]; })
    .sort((a, b) => b.slice(1).reduce((s, f) => s + f.size, 0) - a.slice(1).reduce((s, f) => s + f.size, 0));
  const draw = () => {
    if (!groups.length) {
      box.replaceChildren(h('div', { class: 'title' }, t('Fotos parecidas')), h('div', { class: 'center', id: 'simStatus', style: 'margin:14px 0' }, t('No se encontraron fotos parecidas')),
        h('div', { class: 'row center' }, tb(t('Cerrar'), () => close())));
      return;
    }
    const rows = [];
    for (const g of groups.slice(0, 150)) {
      rows.push({ head: `${fmtDate(g[0].lastModified)} · ${g.length} ${t('parecidas')}` });
      g.forEach((f, i) => rows.push({ f, g, checked: i > 0, img: look.get(f).thumb, label: `${f.name} · ${fmtSize(f.size)}`, sub: i === 0 ? t('se conserva') : '' }));
    }
    const summary = h('div', { class: 'center', id: 'simSummary', style: 'margin:6px 0;font-weight:700' });
    const chosen = () => { // nunca se quitan todas las de un grupo
      const p = list.picked(), count = new Map();
      for (const r of p) count.set(r.g, (count.get(r.g) || 0) + 1);
      return p.filter((r) => !(count.get(r.g) === r.g.length && r.f === r.g[0])).map((r) => r.f);
    };
    const list = checkList(rows, () => update());
    const update = () => { const c = chosen(); summary.textContent = `${t('Se quitan')} ${c.length} ${t('foto(s)')} · ${fmtSize(c.reduce((s, f) => s + f.size, 0))}`; };
    update();
    box.replaceChildren(
      h('div', { class: 'title' }, t('Fotos parecidas')),
      h('div', { class: 'muted' }, t('Mirá cada grupo antes de quitar: están marcadas las que sobrarían. De cada grupo siempre queda al menos una.')),
      list.el, summary,
      h('div', { class: 'row center' },
        tb(t('Quitar las marcadas'), async () => {
          const c = chosen();
          if (await removeFiles(c)) {
            const gone = new Set(c.map((f) => f.dev.key));
            groups = groups.map((g) => g.filter((f) => !gone.has(f.dev.key))).filter((g) => g.length > 1);
            draw();
          }
        }, { id: 'simRemove' }),
        tb(t('Cerrar'), () => close())));
  };
  draw();
}

// ------------------------------------------------------------ Papelera
export function trashDialog(onchange) {
  const box = h('div');
  const close = openModal(box, { wide: true, onclose: onchange });
  const draw = () => {
    const items = trashList();
    if (!items.length) {
      box.replaceChildren(h('div', { class: 'title' }, t('Papelera')), h('div', { class: 'center', style: 'margin:14px 0' }, t('La papelera está vacía')),
        h('div', { class: 'row center' }, tb(t('Cerrar'), () => close())));
      return;
    }
    const left = (x) => Math.max(0, Math.ceil(TRASH_DAYS - (Date.now() - x.at) / 864e5));
    const summary = h('div', { class: 'center', id: 'trashSummary', style: 'margin:6px 0;font-weight:700' });
    const list = checkList(items.map((x) => ({ x, checked: true, label: `${x.name} · ${fmtSize(x.size)}`, sub: `${t('quedan')} ${left(x)} ${t('días')}` })), () => update());
    const update = () => { const p = list.picked(); summary.textContent = `${p.length} ${t('elegido(s)')} · ${fmtSize(p.reduce((s, r) => s + r.x.size, 0))}`; };
    update();
    const run = async (mode) => {
      const p = list.picked().map((r) => r.x);
      if (!p.length) return;
      const n = await mediaRequest(p, mode);
      if (n) toast(`${n} ${t(mode === 'restore' ? 'archivo(s) restaurados' : 'archivo(s) borrados')}`);
      else {
        // Puede que ya no estén (los restauraste o borraste desde la galería): se ofrece sacarlos de esta lista
        const drop = await ask(t('Android no pudo hacerlo. Puede que esos archivos ya no estén en la papelera. ¿Los saco de esta lista?'), [['yes', t('Quitar de la lista')], [null, t('Dejar')]]);
        if (drop) trashForget(p.map((x) => x.key));
      }
      draw();
    };
    box.replaceChildren(
      h('div', { class: 'title' }, t('Papelera')),
      h('div', { class: 'muted' }, t('Originales que la app mandó a la papelera del teléfono. Android los borra solo a los 30 días; hasta entonces siguen ocupando espacio.')),
      list.el, summary,
      h('div', { class: 'row center' },
        tb(t('Restaurar'), () => run('restore'), { id: 'trashRestore' }),
        tb(t('Borrar definitivamente'), () => run('delete'), { id: 'trashDelete' }),
        tb(t('Cerrar'), () => close())));
  };
  draw();
}
