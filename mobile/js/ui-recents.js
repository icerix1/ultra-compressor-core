// Pestaña "Archivos recientes": tabla Nombre / Tamaño / Modificado con Buscar, Ordenar y Filtrar, y marco "Acciones"
import { h, tb, lf, menu, fmtSize, kindGroup, saveResults, shareBlob, canShareFiles, toast, native } from './util.js';
import { recentsAll, recentsDelete, recentsClear } from './store.js';
import { t } from './i18n.js';

let root = null, all = [], query = '', type = 'all', sortKey = 'modified', sortDir = 'desc', selId = null;

export async function onShow() { all = await recentsAll(); draw(); }
export function render(el) { root = el; draw(); }

const fmtDate = (d) => new Date(d).toLocaleString(undefined, { day: '2-digit', month: '2-digit', year: '2-digit', hour: '2-digit', minute: '2-digit' });

function visible() {
  const q = query.trim().toLowerCase();
  const list = all.filter((e) => {
    const g = kindGroup(e.kind);
    const okType = type === 'all' || (type === 'other' ? e.kind === 'other' : type === 'doc' ? g === 'doc' && e.kind !== 'other' : g === type);
    return okType && (!q || e.name.toLowerCase().includes(q));
  });
  const key = { name: (e) => e.name.toLowerCase(), size: (e) => e.size, modified: (e) => e.date }[sortKey];
  list.sort((a, b) => (key(a) < key(b) ? -1 : key(a) > key(b) ? 1 : 0) * (sortDir === 'asc' ? 1 : -1));
  return list;
}

function tbody() {
  return h('tbody', null, visible().map((e) => h('tr', { class: e.id === selId ? 'sel' : '', onclick: () => { selId = e.id; draw(); } },
    h('td', { title: e.name }, e.name), h('td', { class: 'num' }, fmtSize(e.size)), h('td', { class: 'num' }, fmtDate(e.date)))));
}

function draw() {
  if (!root) return;
  const sel = all.find((e) => e.id === selId) || null;
  const setSort = (k, d) => { if (k) sortKey = k; if (d) sortDir = d; draw(); };
  const setType = (v) => { type = v; draw(); };
  const search = h('input', { class: 'entry grow', type: 'search', value: query, 'aria-label': t('Buscar:'),
    oninput: (e) => { query = e.target.value; root.querySelector('tbody').replaceWith(tbody()); } });

  const left = h('div', { class: 'left' },
    h('div', null, t('Archivos comprimidos recientemente:')),
    h('div', { class: 'row' }, h('span', null, t('Buscar:')), search,
      menu(t('Ordenar ▾'), [[t('Nombre'), () => setSort('name')], [t('Tamaño'), () => setSort('size')], [t('Modificado'), () => setSort('modified')], null,
        [t('Ascendente'), () => setSort(null, 'asc')], [t('Descendente'), () => setSort(null, 'desc')]]),
      menu(t('Filtrar ▾'), [[t('Todos'), () => setType('all')], [t('Videos'), () => setType('video')], [t('Imágenes'), () => setType('image')],
        [t('Documentos'), () => setType('doc')], [t('Audio'), () => setType('audio')], [t('Otros'), () => setType('other')]])),
    h('div', { class: 'tablebox' },
      h('table', { class: 'grid' },
        h('colgroup', null, h('col', { style: 'width:46%' }), h('col', { style: 'width:22%' }), h('col', { style: 'width:32%' })),
        h('thead', null, h('tr', null, h('th', null, t('Nombre')), h('th', null, t('Tamaño')), h('th', null, t('Modificado')))),
        tbody())));

  const where = sel ? (sel.blob ? t('Guardado en la app') : t('El archivo ya no está guardado (solo queda el registro).')) : '-';
  const right = h('div', { class: 'right' },
    lf(t('Acciones'),
      h('div', { class: 'info' }, `${t('Archivo:')} ${sel ? sel.name : '-'}`),
      h('div', { class: 'info' }, `${t('Ubicación:')} ${where}`),
      sel && sel.origSize > 0 && h('div', { class: 'info' }, `${fmtSize(sel.origSize)} → ${fmtSize(sel.size)} (−${Math.min(99, Math.max(0, Math.round((1 - sel.size / sel.origSize) * 100)))}%) · ${sel.method || ''}`),
      h('div', { class: 'row center' },
        tb(t('Guardar'), () => saveResults([{ blob: sel.blob, name: sel.name, orig: { name: sel.origName, size: sel.origSize, lastModified: sel.origDate } }]), { disabled: !(sel && sel.blob) }),
        canShareFiles() && tb(t('Compartir'), async () => { if (!(await shareBlob(sel.blob, sel.name))) toast(t('No se pudo compartir')); }, { disabled: !(sel && sel.blob) }),
        tb(t('Quitar'), async () => { await recentsDelete(sel.id); selId = null; onShow(); }, { disabled: !sel })),
      h('div', { class: 'row center' },
        tb(t('Limpiar'), async () => { if (confirm(t('¿Borrar todo el historial?'))) { await recentsClear(); selId = null; onShow(); } }, { disabled: !all.length }))));

  root.replaceChildren(h('div', { class: 'cols' }, left, right));
}
