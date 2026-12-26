// Codificador AVIF (WebAssembly) en un hilo aparte: es lento y trabaría la pantalla.
// Mensaje: {id, data: Uint8Array RGBA, width, height, quality}  ->  {id, ok, data | error}
import factory from '../vendor/avif_enc.js';

let mod = null;
self.onmessage = async (e) => {
  const { id, data, width, height, quality, speed } = e.data;
  try {
    if (!mod) mod = factory({ noInitialRun: true, locateFile: (f) => new URL(`../vendor/${f}`, import.meta.url).href });
    const m = await mod;
    const out = m.encode(data, width, height, {
      quality, qualityAlpha: -1, denoiseLevel: 0, tileColsLog2: 1, tileRowsLog2: 1, speed: speed || 6, subsample: 1,
      chromaDeltaQ: false, sharpness: 0, tune: 0, enableSharpYUV: false, bitDepth: 8, lossless: false,
    });
    if (!out) throw new Error('avif');
    const copy = new Uint8Array(out); // sale de la memoria del módulo
    self.postMessage({ id, ok: true, data: copy }, [copy.buffer]);
  } catch (err) {
    self.postMessage({ id, ok: false, error: String((err && err.message) || err) });
  }
};
