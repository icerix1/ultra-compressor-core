// Pestaña "Reproductor Video": pantalla negra y fila de controles, como en la app de escritorio
import { h, tb, fmtTime, pickFiles } from './util.js';
import { t } from './i18n.js';

let root = null, file = null, url = null, seeking = false;
const video = h('video', { playsInline: true, preload: 'metadata' });
video.addEventListener('click', toggle);
for (const ev of ['play', 'pause', 'loadedmetadata', 'error', 'ended']) video.addEventListener(ev, () => draw());
video.addEventListener('timeupdate', tick);
const screen = h('div', { class: 'screen' }, video);

function tick() {
  if (!root) return;
  const time = root.querySelector('#vTime'), seek = root.querySelector('#vSeek');
  if (time) time.textContent = `${fmtTime(video.currentTime)} / ${fmtTime(video.duration)}`;
  if (seek && !seeking) seek.value = video.duration ? String((video.currentTime / video.duration) * 1000) : '0';
}
function toggle() { if (!file) return; if (video.paused) video.play().catch(() => {}); else video.pause(); }
function jump(d) { if (file) video.currentTime = Math.max(0, Math.min(video.duration || 0, video.currentTime + d)); }
function stop() { video.pause(); try { video.currentTime = 0; } catch { /* sin video */ } draw(); }

async function open() {
  const f = (await pickFiles({ accept: 'video/*', multiple: false }))[0];
  if (!f) return;
  file = f;
  if (url) URL.revokeObjectURL(url);
  url = URL.createObjectURL(f);
  video.src = url;
  video.play().catch(() => {});
  draw();
}

export function render(el) { root = el; draw(); }

function draw() {
  if (!root) return;
  const status = !file ? t('Sin video cargado') : video.error ? t('Este teléfono no puede reproducir este formato') : file.name;
  root.replaceChildren(
    screen,
    h('div', { class: 'row', style: 'margin-top:6px' },
      tb(t('Abrir Video'), open),
      tb(video.paused ? '▶ Play' : '⏸ ' + t('Pausa'), toggle, { disabled: !file }),
      tb('◀◀ -5s', () => jump(-5), { disabled: !file }),
      tb('+5s ▶▶', () => jump(5), { disabled: !file }),
      tb('■ Stop', stop, { disabled: !file }),
      tb(t('Pantalla completa'), () => { (video.requestFullscreen || video.webkitEnterFullscreen)?.call(video); }, { disabled: !file })),
    h('div', { class: 'row' },
      h('input', { class: 'grow', type: 'range', id: 'vSeek', min: '0', max: '1000', value: '0', 'aria-label': t('Posición'),
        oninput: () => { seeking = true; }, onchange: (e) => { if (video.duration) video.currentTime = (Number(e.target.value) / 1000) * video.duration; seeking = false; } }),
      h('span', { id: 'vTime' }, '00:00 / 00:00')),
    h('div', { class: 'row' }, h('span', null, t('Volumen:')),
      h('input', { type: 'range', min: '0', max: '100', value: String(Math.round(video.volume * 100)), style: 'width:140px', 'aria-label': t('Volumen:'), oninput: (e) => { video.volume = Number(e.target.value) / 100; } })),
    h('div', { class: 'muted center', style: 'text-align:center;margin-top:4px' }, status),
  );
  tick();
}
