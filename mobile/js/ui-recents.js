// Pestaña "Recientes": historial de archivos comprimidos, guardado en el teléfono
import { h, fmtSize, KIND_ICON, saveBlob, shareBlob, canShareFiles, toast } from './util.js';
import { recentsAll, recentsDelete, recentsClear } from './store.js';
import { t } from './i18n.js';

let root = null, all = [], query = '', type = 'all', sort = 'date';

export async function onShow() { all = await recentsAll(); draw(); }
export function render(el) { root = el; draw(); }

function draw() {
  if (!root) return;
  const q = query.trim().toLowerCase();
  let list = all.filter((e) => (type === 'all' || e.kind === type) && (!q || e.name.toLowerCase().includes(q)));
  const saved = (e) => (e.origSize || 0) - (e.size || 0);
  if (sort === 'size') list.sort((a, b) => b.size - a.size);
  else if (sort === 'saving') list.sort((a, b) => saved(b) - saved(a));
  else if (sort === 'name') list.sort((a, b) => a.name.localeCompare(b.name));
  const total = all.reduce((s, e) => s + Math.max(0, saved(e)), 0);
  const fmtDate = (d) => new Date(d).toLocaleString(undefined, { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
  const sel = (value, set, options) => h('select', { class: 'field grow', onchange: (e) => { set(e.target.value); draw(); } },
    options.map(([v, l]) => h('option', { value: v, selected: v === value }, t(l))));

  const search = h('input', { class: 'field', type: 'search', placeholder: t('Buscar…'), value: query, oninput: (e) => { query = e.target.value; drawList(); } });
  const listEl = h('div', { class: 'list' });
  const drawList = () => { const s = root.querySelector('input[type=search]'); draw(); const n = root.querySelector('input[type=search]'); if (s && n) { n.focus(); n.setSelectionRange(n.value.length, n.value.length); } };

  listEl.append(...list.map((e) => h('div', { class: 'item' },
    h('div', { class: 'head' },
      h('div', { class: 'ico' }, KIND_ICON[e.kind] || '📁'),
      h('div', { class: 'grow' },
        h('div', { class: 'name' }, e.name),
        h('div', { class: 'sub' }, `${fmtSize(e.origSize)} → ${fmtSize(e.size)} `, e.origSize > 0 && h('span', { class: 'badge' }, `−${Math.min(99, Math.max(0, Math.round((1 - e.size / e.origSize) * 100)))}%`)),
        h('div', { class: 'sub' }, `${fmtDate(e.date)} · ${e.method || ''}`)),
      h('button', { class: 'x', 'aria-label': t('Eliminar'), onclick: async () => { await recentsDelete(e.id); onShow(); } }, '✕')),
    e.blob
      ? h('div', { class: 'row' },
        h('button', { class: 'btn small primary', onclick: () => saveBlob(e.blob, e.name) }, '⬇ ', t('Guardar')),
        canShareFiles() && h('button', { class: 'btn small', onclick: async () => { if (!(await shareBlob(e.blob, e.name))) toast(t('No se pudo compartir')); } }, '↗ ', t('Compartir')))
      : h('div', { class: 'sub' }, t('El archivo ya no está guardado (solo queda el registro).')))));

  root.replaceChildren(
    h('div', { class: 'summary' }, t('Espacio ahorrado en total'), ': ', h('b', null, fmtSize(total)), h('div', { class: 'muted' }, `${all.length} ${t('archivo(s)')}`)),
    search,
    h('div', { class: 'row' },
      sel(type, (v) => { type = v; }, [['all', 'Todos los tipos'], ['image', 'Imágenes'], ['video', 'Video'], ['audio', 'Audio'], ['pdf', 'PDF'], ['office', 'Documentos'], ['zip', 'ZIP'], ['other', 'Otros']]),
      sel(sort, (v) => { sort = v; }, [['date', 'Más recientes'], ['saving', 'Mayor ahorro'], ['size', 'Más pesados'], ['name', 'Nombre']])),
    list.length ? listEl : h('div', { class: 'muted center' }, t('No hay archivos recientes.')),
    all.length ? h('button', { class: 'btn danger', onclick: async () => { if (confirm(t('¿Borrar todo el historial?'))) { await recentsClear(); onShow(); } } }, t('Borrar historial')) : null,
  );
}
