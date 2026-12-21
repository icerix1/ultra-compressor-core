// Pestaña "Reproductor audio": playlist a la izquierda y marco de controles, como en la app de escritorio
import { h, tb, lf, kindOf, fmtTime, pickFiles } from './util.js';
import { t } from './i18n.js';

let root = null, list = [], idx = -1, sel = -1, url = null, seeking = false;
const audio = new Audio();
audio.preload = 'metadata';
audio.addEventListener('ended', () => { if (idx < list.length - 1) load(idx + 1, true); else draw(); });
for (const ev of ['play', 'pause', 'loadedmetadata', 'error']) audio.addEventListener(ev, () => draw());
audio.addEventListener('timeupdate', tick);

function tick() {
  if (!root) return;
  const time = root.querySelector('#aTime'), seek = root.querySelector('#aSeek');
  if (time) time.textContent = `${fmtTime(audio.currentTime)} / ${fmtTime(audio.duration)}`;
  if (seek && !seeking) seek.value = audio.duration ? String((audio.currentTime / audio.duration) * 1000) : '0';
}

function load(i, autoplay) {
  if (i < 0 || i >= list.length) return;
  idx = sel = i;
  if (url) URL.revokeObjectURL(url);
  url = URL.createObjectURL(list[i]);
  audio.src = url;
  if (autoplay) audio.play().catch(() => {});
  if ('mediaSession' in navigator) navigator.mediaSession.metadata = new MediaMetadata({ title: list[i].name, artist: 'Ultra Compresor' });
  draw();
}

function stop() { audio.pause(); try { audio.currentTime = 0; } catch { /* sin audio */ } draw(); }
function unload() { audio.pause(); audio.removeAttribute('src'); audio.load(); idx = -1; }

export function render(el) { root = el; draw(); }

function draw() {
  if (!root) return;
  const cur = list[idx];
  const status = audio.error && cur ? t('Este teléfono no puede reproducir este formato') : cur ? cur.name : t('Sin audio cargado');
  const left = h('div', { class: 'left' },
    h('div', null, t('Playlist audio:')),
    h('div', { class: 'listbox' }, list.map((f, i) => h('div', { class: i === sel ? 'sel' : '', onclick: () => load(i, true) }, (i === idx && !audio.paused ? '▶ ' : '') + f.name))),
    h('div', { class: 'row' },
      tb(t('Agregar'), async () => { const f = (await pickFiles({ accept: 'audio/*' })).filter((x) => kindOf(x) === 'audio' || kindOf(x) === 'video'); list.push(...f); if (idx < 0 && f.length) load(list.length - f.length, false); else draw(); }),
      tb(t('Quitar'), () => { if (sel < 0) return; if (sel === idx) unload(); else if (sel < idx) idx--; list.splice(sel, 1); sel = Math.min(sel, list.length - 1); draw(); }, { disabled: sel < 0 }),
      tb(t('Limpiar'), () => { unload(); list = []; sel = -1; draw(); }, { disabled: !list.length })));

  const right = h('div', { class: 'right' },
    lf(t('Reproductor audio'),
      h('div', { class: 'info' }, status),
      h('div', { class: 'row' },
        tb(audio.paused ? '▶ Play' : '⏸ ' + t('Pausa'), () => { if (idx < 0 && list.length) load(Math.max(0, sel), true); else if (audio.paused) audio.play().catch(() => {}); else audio.pause(); }, { disabled: !list.length }),
        tb('■ Stop', stop, { disabled: idx < 0 })),
      h('input', { type: 'range', id: 'aSeek', min: '0', max: '1000', value: '0', 'aria-label': t('Posición'),
        oninput: () => { seeking = true; }, onchange: (e) => { if (audio.duration) audio.currentTime = (Number(e.target.value) / 1000) * audio.duration; seeking = false; } }),
      h('div', { class: 'row' }, h('span', { id: 'aTime' }, '00:00 / 00:00'), h('span', { class: 'grow' }), h('span', null, t('Volumen:')),
        h('input', { type: 'range', min: '0', max: '100', value: String(Math.round(audio.volume * 100)), style: 'width:110px', 'aria-label': t('Volumen:'), oninput: (e) => { audio.volume = Number(e.target.value) / 100; } }))));

  root.replaceChildren(h('div', { class: 'cols' }, left, right));
  tick();
}
