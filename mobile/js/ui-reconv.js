// Pestaña "Reconvertir": extraer .ultra / ZIP, cambiar contenedor de video, convertir imágenes
import { h, tb, lf, fmtSize, kindOf, saveBlob, shareBlob, canShareFiles, pickFiles, toast } from './util.js';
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
  const btn = (label, fn) => tb(t(label), () => run(t(label), fn), { disabled: busy });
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
  const one = outputs.length === 1 ? outputs[0] : null;
  const left = h('div', { class: 'left' },
    h('div', null, t('Recuperá el archivo original de un .ultra o un ZIP, cambiá el formato de un video o convertí una imagen.')),
    h('div', { class: 'row' }, tb(t('Elegir archivo'), async () => { const f = await pickFiles({ multiple: false }); if (f[0]) { file = f[0]; outputs = []; logLines = []; draw(); } }, { disabled: busy })),
    h('pre', { class: 'log' }, logLines.join('\n')));
  const right = h('div', { class: 'right' },
    lf(t('Acciones'),
      h('div', { class: 'info' }, `${t('Archivo:')} ${file ? `${file.name} (${fmtSize(file.size)})` : '-'}`),
      h('div', { class: 'row' }, actions()),
      outputs.length ? h('div', { class: 'row center' },
        tb(t(one ? 'Guardar' : 'Guardar todo'), async () => (one ? saveBlob(one.blob, one.name.split('/').pop()) : saveBlob(await zipMany(outputs), 'extraido.zip'))),
        one && canShareFiles() && tb(t('Compartir'), async () => { if (!(await shareBlob(one.blob, one.name.split('/').pop()))) toast(t('No se pudo compartir')); })) : null));
  root.replaceChildren(h('div', { class: 'cols' }, left, right));
}
