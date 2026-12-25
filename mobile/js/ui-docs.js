// Pestaña "Lector": PDF, Word (.docx), texto e imágenes
import { h, tb, extOf, kindOf, pickFiles, loadScript } from './util.js';
import { t } from './i18n.js';
import { lib } from './compress.js';
import { scanDocument } from './ui-scan.js';

let root = null, file = null, fontSize = 15, token = 0, pdfDoc = null;
const view = h('div', { class: 'viewer' });

export function render(el) { root = el; draw(); }

function draw() {
  if (!root) return;
  const isText = file && view.querySelector('pre');
  root.replaceChildren(
    h('div', { class: 'title' }, t('Lector de documentos')),
    h('div', { class: 'row' },
      h('span', { class: 'grow' }),
      isText && tb('A−', () => zoom(-1), { 'aria-label': t('Letra más chica') }),
      isText && tb('A+', () => zoom(1), { 'aria-label': t('Letra más grande') }),
      tb(t('Escanear documento'), () => scanDocument((f) => open(f))),
      tb(t('Abrir documento'), async () => { const f = await pickFiles({ multiple: false, accept: '.pdf,.docx,.txt,.md,.csv,.json,.xml,.log,.html,.srt,image/*,text/*' }); if (f[0]) open(f[0]); })),
    h('div', { class: 'muted', style: 'margin:4px 0 8px;min-height:18px' }, file ? file.name : ''),
    view,
  );
}

function zoom(d) {
  fontSize = Math.max(11, Math.min(28, fontSize + d * 2));
  const pre = view.querySelector('pre');
  if (pre) pre.style.fontSize = fontSize + 'px';
}

export async function open(f) {
  file = f;
  const my = ++token;
  if (pdfDoc) { try { pdfDoc.destroy(); } catch { /* ignorar */ } pdfDoc = null; }
  view.replaceChildren(h('div', { class: 'muted' }, t('Abriendo…')));
  draw();
  try {
    const ext = extOf(f.name), kind = kindOf(f);
    if (ext === 'pdf') await showPdf(f, my);
    else if (ext === 'docx') await showDocx(f, my);
    else if (kind === 'image') view.replaceChildren(h('img', { src: URL.createObjectURL(f), alt: f.name }));
    else await showText(f, my);
  } catch (e) {
    if (my === token) view.replaceChildren(h('div', null, `${t('No se pudo abrir el documento')}: ${(e && e.message) || e}`));
  }
  if (my === token) draw();
}

async function showText(f, my) {
  const MAX = 2 * 1024 * 1024;
  const buf = await f.slice(0, MAX).arrayBuffer();
  let text;
  try { text = new TextDecoder('utf-8', { fatal: true }).decode(buf); }
  catch { text = new TextDecoder('windows-1252').decode(buf); }
  if (my !== token) return;
  const pre = h('pre', { style: `font-size:${fontSize}px` }, text);
  view.replaceChildren(pre, f.size > MAX ? h('div', { class: 'muted' }, t('Se muestran los primeros 2 MB.')) : null);
}

async function showDocx(f, my) {
  await loadScript('vendor/mammoth.browser.min.js');
  const res = await window.mammoth.convertToHtml({ arrayBuffer: await f.arrayBuffer() });
  if (my !== token) return;
  // El contenido se muestra aislado (sandbox): no puede ejecutar código ni salir a internet
  const css = 'body{font:16px/1.55 system-ui,sans-serif;margin:14px;color:#111;overflow-wrap:anywhere}img{max-width:100%;height:auto}table{border-collapse:collapse;max-width:100%}td,th{border:1px solid #bbb;padding:4px 6px}a{color:#0b61b8}';
  const html = `<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'"><style>${css}</style>${res.value || `<p>${t('Documento vacío')}</p>`}`;
  view.replaceChildren(h('iframe', { sandbox: '', srcdoc: html, title: f.name }));
}

async function showPdf(f, my) {
  const pdfjs = await lib.pdfjs();
  let doc;
  try {
    doc = await pdfjs.getDocument({ data: new Uint8Array(await f.arrayBuffer()) }).promise;
  } catch (e) {
    if (e && e.name === 'PasswordException') throw new Error(t('El PDF está protegido con contraseña'));
    throw e;
  }
  if (my !== token) { doc.destroy(); return; }
  pdfDoc = doc;
  const width = Math.max(200, (view.clientWidth || 340) - 18);
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const holders = [];
  // Las páginas se dibujan recién cuando entran en pantalla (ahorra memoria en el teléfono)
  const io = new IntersectionObserver((entries) => {
    for (const en of entries) {
      if (!en.isIntersecting) continue;
      io.unobserve(en.target);
      renderPage(Number(en.target.dataset.page), en.target);
    }
  }, { root: document.querySelector('main'), rootMargin: '600px 0px' });
  const renderPage = async (n, canvas) => {
    try {
      const page = await doc.getPage(n);
      const vp1 = page.getViewport({ scale: 1 });
      const vp = page.getViewport({ scale: (width / vp1.width) * dpr });
      canvas.width = Math.ceil(vp.width); canvas.height = Math.ceil(vp.height);
      await page.render({ canvasContext: canvas.getContext('2d'), canvas, viewport: vp }).promise;
    } catch { /* página ilegible */ }
  };
  const first = await doc.getPage(1);
  const v = first.getViewport({ scale: 1 });
  for (let n = 1; n <= doc.numPages; n++) {
    const c = h('canvas', { dataset: { page: n }, width: 10, height: 10, style: `aspect-ratio:${v.width}/${v.height}` });
    holders.push(c); io.observe(c);
  }
  view.replaceChildren(h('div', { class: 'muted' }, `${doc.numPages} ${t('página(s)')}`), ...holders);
}
