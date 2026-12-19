// Pestaña "Reproductor": lista de audio y video
import { h, kindOf, fmtSize, pickFiles } from './util.js';
import { t } from './i18n.js';

let root = null, list = [], idx = -1, loop = false, rate = 1, url = null;
const video = h('video', { controls: true, playsInline: true, preload: 'metadata' });
video.addEventListener('ended', () => { if (idx < list.length - 1) play(idx + 1); else if (loop && list.length) play(0); });
video.addEventListener('error', () => { if (idx >= 0 && video.src) { list[idx].bad = true; draw(); } });

function play(i) {
  if (i < 0 || i >= list.length) return;
  idx = i;
  if (url) URL.revokeObjectURL(url);
  url = URL.createObjectURL(list[i].file);
  video.src = url;
  video.playbackRate = rate;
  video.play().catch(() => {});
  if ('mediaSession' in navigator) {
    navigator.mediaSession.metadata = new MediaMetadata({ title: list[i].file.name, artist: 'Ultra Compresor' });
    navigator.mediaSession.setActionHandler('previoustrack', () => play(idx - 1));
    navigator.mediaSession.setActionHandler('nexttrack', () => play(idx + 1));
  }
  draw();
}

function add(files) {
  for (const f of files) {
    const k = kindOf(f);
    if (k === 'audio' || k === 'video') list.push({ file: f, kind: k });
  }
  if (idx < 0 && list.length) play(0); else draw();
}

export function render(el) { root = el; draw(); }

function draw() {
  if (!root) return;
  const cur = list[idx];
  const playerBox = h('div', { class: `player ${cur && cur.kind === 'audio' ? 'audio' : ''}`, hidden: !cur }, video);
  root.replaceChildren(
    playerBox,
    cur && h('div', { class: 'now' }, cur.kind === 'audio' ? '🎵 ' : '🎬 ', cur.file.name),
    cur && h('div', { class: 'row' },
      h('button', { class: 'btn', disabled: idx <= 0, onclick: () => play(idx - 1) }, '⏮'),
      h('button', { class: 'btn', disabled: idx >= list.length - 1, onclick: () => play(idx + 1) }, '⏭'),
      h('button', { class: 'btn', 'aria-pressed': String(loop), onclick: () => { loop = !loop; draw(); } }, loop ? '🔁 ' + t('Repetir: sí') : '🔁 ' + t('Repetir: no')),
      h('select', { class: 'field grow', 'aria-label': t('Velocidad'), onchange: (e) => { rate = Number(e.target.value); video.playbackRate = rate; } },
        [0.5, 0.75, 1, 1.25, 1.5, 2].map((v) => h('option', { value: String(v), selected: v === rate }, `${v}×`)))),
    h('div', { class: 'row' },
      h('button', { class: 'btn primary grow', onclick: async () => add(await pickFiles({ accept: 'audio/*,video/*' })) }, '➕ ', t('Agregar audio o video')),
      list.length ? h('button', { class: 'btn', onclick: () => { video.pause(); video.removeAttribute('src'); video.load(); list = []; idx = -1; draw(); } }, t('Limpiar')) : null),
    list.length
      ? h('div', { class: 'list' }, list.map((it, i) => h('div', { class: `item ${i === idx ? 'playing' : ''}`, onclick: () => play(i) },
        h('div', { class: 'head' }, h('div', { class: 'ico' }, it.kind === 'audio' ? '🎵' : '🎬'),
          h('div', { class: 'grow' }, h('div', { class: 'name' }, it.file.name),
            h('div', { class: 'sub' }, fmtSize(it.file.size), it.bad ? ' · ' + t('Este teléfono no puede reproducir este formato') : ''))))))
      : h('div', { class: 'muted center' }, t('Agregá canciones o videos para reproducirlos acá.')),
  );
}
