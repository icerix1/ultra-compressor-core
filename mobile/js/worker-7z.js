// 7-Zip (WebAssembly) en un hilo aparte, para no trabar la pantalla.
// Mensaje: {id, op: 'pack' | 'extract', files: [{name, data: Uint8Array}]}  ->  {id, ok, files | error}
import SevenZip from '../vendor/7zz.es6.js';

function walk(FS, dir, base, out) {
  for (const name of FS.readdir(dir)) {
    if (name === '.' || name === '..') continue;
    const full = `${dir}/${name}`, st = FS.stat(full);
    if (FS.isDir(st.mode)) walk(FS, full, `${base}${name}/`, out);
    else out.push({ name: base + name, data: FS.readFile(full) });
  }
}

self.onmessage = async (e) => {
  const { id, op, files } = e.data;
  try {
    // Una instancia nueva por trabajo: 7-Zip termina el programa al acabar
    const sz = await SevenZip({ locateFile: (f) => new URL(`../vendor/${f}`, import.meta.url).href, print() {}, printErr() {} });
    const FS = sz.FS;
    let out = [];
    if (op === 'pack') {
      FS.mkdir('/in'); FS.chdir('/in');
      for (const f of files) {
        const parts = f.name.split('/'); let dir = '/in';
        for (const p of parts.slice(0, -1)) { dir += '/' + p; try { FS.mkdir(dir); } catch { /* ya existe */ } }
        FS.writeFile(`/in/${f.name}`, f.data);
      }
      const total = files.reduce((s, f) => s + f.data.length, 0);
      const dict = total > 48e6 ? '32m' : '16m'; // diccionario: más grande comprime más, pero usa más memoria
      sz.callMain(['a', '-t7z', '-mx=9', '-m0=lzma2', `-md=${dict}`, '-mmt=1', '/out.7z', '.']);
      out = [{ name: 'out.7z', data: FS.readFile('/out.7z') }];
    } else {
      // Con su nombre real: en .gz / .xz / .bz2 el nombre de adentro sale del nombre del archivo
      const arc = '/arc/' + (files[0].name.split('/').pop().replace(/[^\w.\- ()]/g, '_') || 'archivo');
      FS.mkdir('/arc'); FS.writeFile(arc, files[0].data);
      FS.mkdir('/out');
      sz.callMain(['x', arc, '-o/out', '-y']);
      walk(FS, '/out', '', out);
      if (!out.length) throw new Error('empty');
    }
    self.postMessage({ id, ok: true, files: out }, out.map((f) => f.data.buffer));
  } catch (err) {
    self.postMessage({ id, ok: false, error: String((err && err.message) || err) });
  }
};
