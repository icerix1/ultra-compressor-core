# Ultra Compresor — versión para celular

Versión móvil de *Compresor Ultra-IA*. Esta carpeta es la interfaz y los compresores; se usa de dos formas:

- **App Android (APK)**: ver `../android/`, que la empaqueta como app nativa.
- **App web instalable (PWA)**: funciona en Android y iPhone desde el navegador, se puede "Instalar" en la
  pantalla de inicio y sigue funcionando sin conexión.

**Todo se procesa en el teléfono: ningún archivo se sube a internet.**

## Qué trae (y de dónde viene en la app de escritorio)

| Pantalla | Qué hace | Equivalente de escritorio |
|---|---|---|
| **Comprimir** | Fotos (analiza si es foto o gráfico y prueba JPEG / WebP / WebP sin pérdida / PNG, se queda con el más liviano), video (H.265 o H.264 con el codificador del teléfono), audio (AAC u Opus), PDF (sin pérdida, o "máxima" pasando páginas a imagen), Word/Excel/PowerPoint/EPUB/ZIP (recompresión sin pérdida del contenedor), cualquier otro archivo a ZIP o `.ultra` | `compression_mixin.py`, `compresor_ultra_ia.py`, `video_compressor_*.py`, `rust_ultra_core` |
| **Recientes** | Historial con búsqueda, filtro por tipo y orden; volver a guardar o compartir | Pestaña "Archivos recientes" |
| **Reconvertir** | Extraer `.ultra` y ZIP, pasar video a MP4/MKV sin recomprimir, convertir imágenes | Pestaña "Reconversión" |
| **Reproductor** | Lista de audio y video, velocidad, repetir | `video_player*.py`, reproductor de audio |
| **Lector** | PDF, Word (.docx), texto e imágenes | `doc_reader_mixin.py` |

También: tema claro / oscuro / retro, español / inglés, y la app aparece en el menú **Compartir** de Android
(compartís una foto o un video desde la galería y llega directo a la cola de compresión).

Los `.ultra` que genera el celular (zlib) se abren en la app de escritorio. El celular abre los `.ultra`
de escritorio comprimidos con zlib, gzip o zstd; los que usan LZMA, BZip2 o Brotli solo los abre el escritorio.

### Qué no se pasó (es propio de Windows)

Optimizador de juegos, compactación NTFS/LZX, UPX para ejecutables, herramientas externas (ffmpeg, qpdf,
Ghostscript, mutool), actualizador automático, telemetría y el visor de YouTube. La actualización de la PWA
la hace sola el navegador.

### Límites en el teléfono

- El video y el audio usan los codificadores del propio teléfono (WebCodecs): Chrome en Android 2023+ o
  Safari en iOS 17+. Si el teléfono no tiene H.264, la salida es WebM.
- Cada archivo se procesa en memoria: videos de varios GB pueden no entrar en teléfonos con poca RAM.
- HEIC solo se abre en iPhone/Safari.

## Probarla

```bash
cd mobile
python3 -m http.server 8080      # y abrir http://localhost:8080
```

Para instalarla en un celular hay que publicarla con **HTTPS**. Es una carpeta estática, sin paso de
compilación: se puede publicar tal cual en GitHub Pages, Vercel, Netlify o cualquier hosting, apuntando a `mobile/`.

## Estructura

```
mobile/
  index.html, manifest.webmanifest, sw.js
  css/app.css
  js/app.js            armazón: pestañas, tema, idioma, instalación, archivos compartidos
  js/compress.js       motores de compresión por tipo y formato .ultra
  js/ui-*.js           una pantalla por archivo
  js/store.js          preferencias e historial (IndexedDB)
  js/i18n.js           traducciones
  vendor/              librerías de terceros (ver vendor/README.md)
```
