// Armazón de la app: pestañas (como el Notebook de escritorio), idioma, instalación y archivos compartidos
import { $, h, toast, native } from './util.js';
import { prefs, savePrefs } from './store.js';
import { t, setLang } from './i18n.js';
import * as compress from './ui-compress.js';
import * as recents from './ui-recents.js';
import * as audio from './ui-audio.js';
import * as video from './ui-video.js';
import * as docs from './ui-docs.js';
import * as reconv from './ui-reconv.js';

const TABS = [
  { id: 'compress', label: 'Comprimir Experimental', mod: compress },
  { id: 'recents', label: 'Archivos recientes', mod: recents },
  { id: 'audio', label: 'Reproductor audio', mod: audio },
  { id: 'video', label: 'Reproductor Video', mod: video },
  { id: 'docs', label: 'Lector documentos', mod: docs },
  { id: 'reconv', label: 'Reconversión', mod: reconv },
];
let current = 'compress';
const built = new Set();

function renderShell() {
  document.documentElement.lang = prefs.lang;
  document.title = t('Compresor Ultra-IA Experimental');
  $('#btnLang').textContent = prefs.lang === 'es' ? 'EN' : 'ES'; // muestra el idioma al que cambia, como en la PC
  $('#btnInstall').textContent = t('Instalar');
  const nav = $('#tabs');
  const left = nav.scrollLeft;
  nav.replaceChildren(...TABS.map((tab) => h('button', {
    role: 'tab', 'aria-selected': String(tab.id === current), onclick: () => show(tab.id),
  }, t(tab.label))));
  nav.scrollLeft = left;
  nav.querySelector('[aria-selected="true"]')?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
}

export function show(id) {
  current = id;
  for (const tab of TABS) {
    const el = $('#tab-' + tab.id);
    el.hidden = tab.id !== id;
    if (tab.id === id) {
      if (!built.has(id)) { built.add(id); tab.mod.render(el); }
      tab.mod.onShow && tab.mod.onShow();
    }
  }
  renderShell();
}

$('#btnLang').addEventListener('click', () => {
  prefs.lang = prefs.lang === 'es' ? 'en' : 'es';
  savePrefs(); setLang(prefs.lang);
  for (const tab of TABS) if (built.has(tab.id)) tab.mod.render($('#tab-' + tab.id));
  renderShell();
});

// Instalación como app
let installEvt = null;
window.addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); installEvt = e; $('#btnInstall').hidden = false; });
$('#btnInstall').addEventListener('click', async () => {
  if (!installEvt) return;
  installEvt.prompt();
  await installEvt.userChoice.catch(() => {});
  installEvt = null; $('#btnInstall').hidden = true;
});
window.addEventListener('appinstalled', () => { $('#btnInstall').hidden = true; });

// Archivos que llegan desde "Compartir" de otra app (ver sw.js)
async function takeSharedFiles() {
  if (!new URLSearchParams(location.search).has('shared')) return;
  history.replaceState(null, '', location.pathname);
  try {
    const cache = await caches.open('ultra-shared');
    const keys = await cache.keys();
    const files = [];
    for (const req of keys) {
      const res = await cache.match(req);
      if (!res) continue;
      const name = decodeURIComponent(res.headers.get('x-file-name') || 'archivo');
      files.push(new File([await res.blob()], name, { type: res.headers.get('content-type') || '' }));
      await cache.delete(req);
    }
    if (files.length) { show('compress'); compress.addFiles(files); }
  } catch { /* ignorar */ }
}

// Dentro de la app Android: archivos recibidos por "Compartir" (los entrega el puente nativo)
async function takeNativeShared() {
  let list = [];
  try { list = JSON.parse(native.sharedFiles() || '[]'); } catch { list = []; }
  const files = [];
  for (const it of list) {
    try {
      const blob = await (await fetch(it.url)).blob();
      files.push(new File([blob], it.name || 'archivo', { type: it.type || '' }));
    } catch { toast(t('No se pudo abrir el archivo compartido')); }
  }
  if (files.length) { show('compress'); compress.addFiles(files); }
}

setLang(prefs.lang);
show('compress');

if (native) {
  takeNativeShared();
  window.addEventListener('ultra-shared', takeNativeShared);
} else {
  takeSharedFiles();
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    navigator.serviceWorker.register('sw.js').catch(() => {});
  }
}
