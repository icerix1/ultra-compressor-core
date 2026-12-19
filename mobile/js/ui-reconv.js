// Pestaña "Reconvertir": extraer .ultra / ZIP, cambiar contenedor de video, convertir imágenes
import { h, fmtSize, kindOf, KIND_ICON, saveBlob, shareBlob, canShareFiles, pickFiles, toast } from './util.js';
import { t } from './i18n.js';
import { unpackUltra, unzipAll, compressVideo, convertImage, zipMany } from './compress.js';

let root = null, file = null, busy = false, outputs = [], logLines = [];

const log = (m) => { logLines.push(m); draw(); };

async function run(label, fn) {
  if (busy) return;
  busy = true; log(`▶ ${label}…`);
  try {
    const res = await fn();
    const list = Array.isArray(res) ? res : [res];
    outputs = list;
    log(`✔ ${list.length === 1 ? `${list[0].name} (${fmtSize(list[0].blob.size)})` : `${list.length} ${t('archivo(s)')}`}`);
  } catch (e) {
    log(`✖ ${(e && e.message) || e}`);
  }
  busy = false; draw();
}

function actions() {
  if (!file) return [];
  const kind = kindOf(file);
  const btn = (label, fn) => h('button', { class: 'btn', disabled: busy, onclick: () => run(t(label), fn) }, t(label));
  if (kind === 'ultra') return [btn('Extraer .ultra', () => unpackUltra(file))];
  if (kind === 'zip' || kind === 'office') return [btn('Extraer contenido', () => unzipAll(file))];
  if (kind === 'video') return [
    btn('Pasar a MP4 (sin recomprimir)', () => compressVideo(file, { videoAction: 'mp4_solo' })),
    btn('Pasar a MKV (sin recomprimir)', () => compressVideo(file, { videoAction: 'mkv_solo' })),
  ];
  if (kind === 'image') return [
    btn('Convertir a JPEG', () => convertImage(file, 'jpeg')),
    btn('Convertir a PNG', () => convertImage(file, 'png')),
    btn('Convertir a WebP', () => convertImage(file, 'webp')),
  ];
  return [h('div', { class: 'muted' }, t('No hay conversiones disponibles para este tipo de archivo.'))];
}

export function render(el) { root = el; draw(); }

function draw() {
  if (!root) return;
  root.replaceChildren(
    h('div', { class: 'card' },
      h('h2', null, t('Reconversión')),
      h('div', { class: 'muted' }, t('Recuperá el archivo original de un .ultra o un ZIP, cambiá el formato de un video o convertí una imagen.')),
      h('div', { style: 'height:10px' }),
      h('button', { class: 'btn primary big', disabled: busy, onclick: async () => { const f = await pickFiles({ multiple: false }); if (f[0]) { file = f[0]; outputs = []; logLines = []; draw(); } } }, '📂 ', t('Elegir archivo'))),
    file && h('div', { class: 'item' },
      h('div', { class: 'head' }, h('div', { class: 'ico' }, KIND_ICON[kindOf(file)]),
        h('div', { class: 'grow' }, h('div', { class: 'name' }, file.name), h('div', { class: 'sub' }, fmtSize(file.size)))),
      h('div', { class: 'row' }, actions()),
      busy && h('div', { class: 'bar pulse' }, h('i'))),
    outputs.length ? h('div', { class: 'list' },
      outputs.length > 1 && h('button', { class: 'btn', onclick: async () => saveBlob(await zipMany(outputs), 'extraido.zip') }, '⬇ ', t('Guardar todo')),
      outputs.slice(0, 200).map((o) => h('div', { class: 'item' },
        h('div', { class: 'head' }, h('div', { class: 'grow' }, h('div', { class: 'name' }, o.name), h('div', { class: 'sub' }, fmtSize(o.blob.size))),
          h('button', { class: 'btn small primary', onclick: () => saveBlob(o.blob, o.name.split('/').pop()) }, '⬇'),
          canShareFiles() && h('button', { class: 'btn small', onclick: async () => { if (!(await shareBlob(o.blob, o.name.split('/').pop()))) toast(t('No se pudo compartir')); } }, '↗'))))) : null,
    logLines.length ? h('div', { class: 'card' }, h('pre', { class: 'log' }, logLines.join('\n'))) : null,
  );
}
