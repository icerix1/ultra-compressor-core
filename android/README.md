# Ultra Compresor — app Android

App nativa para Android 10 o superior. Por dentro muestra la interfaz de `../mobile/` en un WebView,
servida desde el propio APK, y agrega lo que una página no puede hacer:

- Al tocar **Guardar**, las fotos y videos van a la **galería** (Pictures o Movies / UltraCompresor) y se abre la galería en el archivo guardado. Antes pregunta si querés **reemplazar el original**: si aceptás, Android pide su propia confirmación y borra el original (queda solo el comprimido). Si no se puede ubicar el original con certeza, no se borra nada y el comprimido queda como copia.
- **Buscar en el teléfono**: agrega de una vez todas las fotos, videos y audio del teléfono (o todo lo de una carpeta, con documentos) y los comprime con las opciones elegidas. Cada comprimido se guarda solo al terminar; si elegís *Reemplazar*, al final Android pide una confirmación y borra los originales que se pudieron achicar. Los archivos de una carpeta nunca se borran.
- Antes de agregar lo encontrado se puede **filtrar** por tamaño mínimo, antigüedad y carpetas, y la app muestra el **ahorro y el tiempo estimados** (aproximados; el tiempo se ajusta con lo que tarda tu teléfono). El reemplazo se puede hacer **por tandas de 1 GB** para ir liberando espacio.
- **Escanear documento** (pestaña Lector): foto con la cámara, recorte y enderezado de la hoja, blanco y negro, y PDF liviano de varias páginas.
- **Papelera**: al reemplazar, los originales van a la papelera del teléfono (Android los guarda 30 días) y desde la app se pueden restaurar o borrar del todo. También se puede elegir borrarlos directamente.
- **Los más pesados** y **Buscar duplicados** (compara el contenido, no solo el nombre), con opción de comprimirlos o quitarlos.
- Video: **extraer solo el audio** y **convertir a GIF** (hasta 12 s). Fotos: **borrar datos ocultos** (ubicación GPS, cámara) sin recomprimir.
- **Más tipos de archivo**, apuntando a un 90 % de ahorro: Word/Excel/PowerPoint/ODF/EPUB/CBZ (recomprime las fotos de adentro), PDF (recomprime las imágenes y deja el texto intacto), GIF animado (a MP4), fotos con movimiento (quita el video), TIFF (a PDF), SVG, modo voz para audio, HEIC, y 7z (LZMA2) para planos DXF/DWG, CSV y texto. En Reconversión: extraer 7z, RAR, TAR, GZ y pasar una carpeta a ZIP.
- **Más rápido y más liviano sin bajar la calidad**: saltea lo que ya viene comprimido (WhatsApp), empieza por lo que más libera, recomprime en paralelo las imágenes de los documentos, quita miniaturas de Office, PDF escaneado a blanco y negro, AVIF opcional, búsqueda de fotos parecidas y, como opción experimental, video con el codificador de Android (`VideoTranscoder.java`).
- **Segundo plano**: mientras comprime muestra una notificación con el avance y sigue trabajando aunque salgas de la app o apagues la pantalla.
- **Comparar** original y comprimido antes de guardar, y **Recortar video** (inicio y fin) antes de comprimir.
- El resto de los archivos se guarda en **Descargas/UltraCompresor**. También abre el menú **Compartir** nativo.
- Aparece en el menú **Compartir** de la galería, WhatsApp, Archivos, etc. para recibir archivos.
- Mantiene la pantalla encendida mientras comprime.
- **No se conecta a ningún servidor**: toda la interfaz sale del propio APK y el código bloquea cualquier
  pedido externo. No pide permiso de almacenamiento: solo ve los archivos que elegís o le compartís.
- Si el motor web se queda sin memoria (un archivo enorme), la pantalla se reinicia en vez de cerrarse la app.

## Instalar el APK

1. Pasar `UltraCompresor.apk` al teléfono y abrirlo.
2. Android avisa que es una app de origen desconocido: permitir la instalación para esa vez.

## Compilar

No usa Gradle. Hace falta JDK 11+ y, del SDK de Android, `build-tools` (36 o superior; el `d8` de la 34
falla con JDK 21) y la plataforma `android-34`:

```bash
ANDROID_BUILD_TOOLS=/ruta/sdk/build-tools/36.0.0 \
ANDROID_JAR=/ruta/sdk/platforms/android-34/android.jar \
./build.sh            # deja build/UltraCompresor.apk
```

La primera vez crea una clave de firma en `build/ultra-release.jks` (no se sube al repositorio). Para
instalar una versión nueva encima de la anterior hay que firmar con **la misma clave** (`KEYSTORE=...`);
con otra clave, Android pide desinstalar primero.

## Cómo está hecho

- `src/.../MainActivity.java`: WebView + selector de archivos + puente `window.UltraAndroid`
  (`begin/append/finish` para guardar, `sharedFiles` para lo recibido, `keepAwake`).
- `../mobile/js/util.js` detecta el puente (`native`) y lo usa en lugar de la descarga del navegador.

## Estado de las pruebas

- La interfaz y los compresores están probados en Chromium emulando un teléfono, incluido el puente
  nativo simulado (guardar, compartir, recibir archivos).
- El APK se instala bien en un emulador de Android 14, pero **no se pudo ejecutar ahí**: sin aceleración de
  hardware el WebView del emulador se cae incluso con la app de prueba de Google. Falta probarlo en un
  teléfono real.
