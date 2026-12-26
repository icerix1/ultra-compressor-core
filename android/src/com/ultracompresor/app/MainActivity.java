package com.ultracompresor.app;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.ClipData;
import android.content.ContentUris;
import android.content.ContentValues;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.DocumentsContract;
import android.provider.MediaStore;
import android.provider.OpenableColumns;
import android.util.Base64;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.MimeTypeMap;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Envoltorio Android de Ultra Compresor.
 * La interfaz y los compresores son los de la carpeta mobile/ (se copian a assets/www al compilar)
 * y se muestran en un WebView. Todo se sirve desde el propio APK: no hay tráfico de red.
 */
public class MainActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net";
    private static final String START = "https://" + HOST + "/index.html";
    private static final int REQ_PICK = 1;
    private static final int REQ_DELETE = 2;
    private static final int REQ_PERM = 3;
    private static final int REQ_PERM_SCAN = 4;
    private static final int REQ_NOTIF = 5;
    private static final int REQ_TREE = 6;
    private static final int REQ_DELETE_DEV = 7;
    private static final int REQ_CAMERA = 8;

    private WebView web;
    private ValueCallback<Uri[]> fileCallback;
    private View customView;
    private WebChromeClient.CustomViewCallback customViewCallback;

    // Archivos recibidos por "Compartir": id -> Uri, y los que la página todavía no retiró
    private final Map<Integer, Uri> sharedById = new HashMap<>();
    private final List<Integer> sharedNew = new ArrayList<>();
    private int sharedSeq = 0;

    // Archivos que la página está guardando en Descargas
    private static class Pending { Uri uri; OutputStream out; String mime; }
    private final Map<Integer, Pending> pending = new HashMap<>();
    private int pendingSeq = 0;
    // Archivos ya guardados (para abrirlos en la galería) y originales elegidos (para poder reemplazarlos)
    private final Map<Integer, Pending> saved = new HashMap<>();
    private final Map<String, Uri> originals = new HashMap<>();
    private String replaceJson, replaceMsgs;
    private volatile String lastReplaced = "[]", replacedPending = "[]";

    // "Buscar en el teléfono": archivos encontrados (id -> Uri) y último resultado para la página
    private final Map<Integer, Uri> devById = new HashMap<>();
    private int devSeq = 0;
    private volatile String scanResult = "{}";
    private String scanKinds = "";
    // Fotos sacadas para "Escanear documento": son temporales, se borran al terminar
    private Uri captureUri;
    private final List<Uri> captures = new ArrayList<>();
    // Trabajo en segundo plano
    private boolean working, resumed, askedNotif, serviceStarted;

    /** Deja leer solo los primeros n bytes de un flujo. */
    private static class Slice extends java.io.FilterInputStream {
        private long left;
        Slice(InputStream in, long n) { super(in); left = n; }
        @Override public int read() throws java.io.IOException {
            if (left <= 0) return -1;
            int b = super.read();
            if (b >= 0) left--;
            return b;
        }
        @Override public int read(byte[] b, int off, int len) throws java.io.IOException {
            if (left <= 0) return -1;
            int n = super.read(b, off, (int) Math.min(len, left));
            if (n > 0) left -= n;
            return n;
        }
    }

    /** WebView que sigue trabajando aunque la app no esté a la vista (mientras hay una compresión en curso). */
    private class BgWebView extends WebView {
        BgWebView() { super(MainActivity.this); }
        @Override
        protected void onWindowVisibilityChanged(int visibility) {
            super.onWindowVisibilityChanged(working ? View.VISIBLE : visibility);
        }
    }

    private int replaceViewId;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        takeIntent(getIntent(), false);
        createWebView();
    }

    private void createWebView() {
        web = new BgWebView();
        try { web.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, false); } catch (Exception ignored) { }
        setContentView(web);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSupportZoom(false);
        s.setTextZoom(100);

        web.addJavascriptInterface(new Bridge(), "UltraAndroid");
        web.setWebViewClient(new Client());
        web.setWebChromeClient(new Chrome());
        web.loadUrl(START);
    }


    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        takeIntent(intent, true);
    }

    @Override
    public void onBackPressed() {
        if (customView != null) { hideCustomView(); return; }
        moveTaskToBack(true); // no cerrar: se perdería la cola de compresión
    }

    @Override
    protected void onResume() {
        super.onResume();
        resumed = true;
        fire("ultra-resume");
        try { ((NotificationManager) getSystemService(NOTIFICATION_SERVICE)).cancel(WorkService.ID_DONE); } catch (Exception ignored) { }
    }

    @Override
    protected void onPause() {
        resumed = false;
        super.onPause();
    }

    /** Avisa a la página que pasó algo (ella después pide los datos por el puente). */
    private void fire(final String event) {
        runOnUiThread(new Runnable() {
            @Override public void run() {
                if (web != null) web.evaluateJavascript("window.dispatchEvent(new Event('" + event + "'))", null);
            }
        });
    }

    @Override
    protected void onDestroy() {
        try { stopService(new Intent(this, WorkService.class)); } catch (Exception ignored) { }
        if (web != null) { web.destroy(); web = null; }
        super.onDestroy();
    }

    // ------------------------------------------------------------ "Compartir" entrante
    private void takeIntent(Intent intent, boolean notify) {
        if (intent == null || intent.getAction() == null) return;
        List<Uri> uris = new ArrayList<>();
        if (Intent.ACTION_SEND.equals(intent.getAction())) {
            Uri u = intent.getParcelableExtra(Intent.EXTRA_STREAM);
            if (u != null) uris.add(u);
        } else if (Intent.ACTION_SEND_MULTIPLE.equals(intent.getAction())) {
            ArrayList<Uri> list = intent.getParcelableArrayListExtra(Intent.EXTRA_STREAM);
            if (list != null) uris.addAll(list);
        }
        if (uris.isEmpty()) return;
        synchronized (sharedById) {
            for (Uri u : uris) {
                if (u == null || !"content".equals(u.getScheme())) continue;
                int id = ++sharedSeq;
                sharedById.put(id, u);
                rememberOriginal(u);
                sharedNew.add(id);
            }
        }
        if (notify && web != null) {
            web.evaluateJavascript("window.dispatchEvent(new Event('ultra-shared'))", null);
        }
    }

    private String displayName(Uri uri) {
        try (Cursor c = getContentResolver().query(uri, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) {
            if (c != null && c.moveToFirst()) {
                String n = c.getString(0);
                if (n != null && !n.isEmpty()) return n;
            }
        } catch (Exception ignored) { }
        String last = uri.getLastPathSegment();
        return last != null ? last : "archivo";
    }

    // ------------------------------------------------------------ Galería: abrir lo guardado y reemplazar el original
    private static String key(String name, long size) { return name + "|" + size; }

    // ------------------------------------------------------------ Video con el motor de Android
    private volatile String transStatus = "";
    private volatile boolean transStop;
    private java.io.File transFile() { return new java.io.File(getCacheDir(), "transcode.mp4"); }

    /** Anota nombre y tamaño de un archivo elegido o compartido, para poder ubicar el original después. */
    private void rememberOriginal(Uri uri) {
        if (uri == null) return;
        try (Cursor c = getContentResolver().query(uri, new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE}, null, null, null)) {
            if (c != null && c.moveToFirst() && !c.isNull(0) && !c.isNull(1)) {
                synchronized (originals) { originals.put(key(c.getString(0), c.getLong(1)), uri); }
            }
        } catch (Exception ignored) { }
    }

    private static final Pattern ANY_MEDIA_URI = Pattern.compile("content://media/external[^/]*/(images|video|audio)/media/\\d+");
    private static final Pattern MEDIA_URI = Pattern.compile("content://media/external[^/]*/(images|video)/media/\\d+");

    /** Traduce la dirección con la que llegó el archivo a su entrada en la galería, si se puede saber con certeza. */
    private Uri toMediaUri(Uri u) {
        if (u == null) return null;
        try {
            String str = Uri.decode(u.toString());
            if ("media".equals(u.getAuthority())) {
                return MEDIA_URI.matcher(str).matches() ? u : null; // las del selector de fotos no sirven
            }
            if (DocumentsContract.isDocumentUri(this, u)) {
                Uri m = MediaStore.getMediaUri(this, u);
                if (m != null) return m;
            }
            Matcher inner = MEDIA_URI.matcher(str); // p. ej. Google Fotos lleva la dirección real adentro
            if (inner.find()) return Uri.parse(inner.group());
        } catch (Exception ignored) { }
        return null;
    }

    private String[] mediaPermissions() {
        if (Build.VERSION.SDK_INT >= 33) return new String[]{Manifest.permission.READ_MEDIA_IMAGES, Manifest.permission.READ_MEDIA_VIDEO};
        return new String[]{Manifest.permission.READ_EXTERNAL_STORAGE};
    }

    private boolean hasMediaPermission() {
        for (String p : mediaPermissions()) if (checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED) return false;
        return true;
    }

    /** Busca en la galería una foto o video con ese nombre y tamaño exactos. Solo vale si hay una única coincidencia. */
    private Uri findInGallery(String name, long size) {
        Uri found = null;
        int count = 0;
        Uri[] collections = {MediaStore.Images.Media.EXTERNAL_CONTENT_URI, MediaStore.Video.Media.EXTERNAL_CONTENT_URI};
        for (Uri col : collections) {
            try (Cursor c = getContentResolver().query(col, new String[]{MediaStore.MediaColumns._ID},
                    MediaStore.MediaColumns.DISPLAY_NAME + "=? AND " + MediaStore.MediaColumns.SIZE + "=?",
                    new String[]{name, String.valueOf(size)}, null)) {
                while (c != null && c.moveToNext()) {
                    found = ContentUris.withAppendedId(col, c.getLong(0));
                    count++;
                }
            } catch (Exception ignored) { }
        }
        return count == 1 ? found : null;
    }

    /** Mensajes (ya traducidos por la página): 0 = reemplazado, 1 = se conservó el original, 2 = no se encontró. */
    private void say(int which) {
        try {
            Toast.makeText(this, new JSONArray(replaceMsgs).getString(which), Toast.LENGTH_LONG).show();
        } catch (Exception ignored) { }
    }

    private void viewSaved(int id) {
        Pending p;
        synchronized (pending) { p = saved.get(id); }
        if (p == null) return;
        try {
            Intent i = new Intent(Intent.ACTION_VIEW);
            i.setDataAndType(p.uri, p.mime);
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            startActivity(i);
        } catch (Exception ignored) { }
    }

    /** Pide a Android borrar los originales (Android muestra su propia confirmación) y después abre la galería. */
    private void startReplace(boolean afterPermission) {
        List<Uri> targets = new ArrayList<>();
        JSONArray record = new JSONArray();
        boolean missing = false;
        try {
            JSONArray arr = new JSONArray(replaceJson);
            for (int i = 0; i < arr.length(); i++) {
                JSONObject o = arr.getJSONObject(i);
                String name = o.getString("name");
                long size = o.getLong("size");
                Uri src;
                synchronized (originals) { src = originals.get(key(name, size)); }
                Uri t = toMediaUri(src);
                if (t == null && hasMediaPermission()) t = findInGallery(name, size);
                if (t == null) missing = true;
                else if (!targets.contains(t)) {
                    targets.add(t);
                    JSONObject r = new JSONObject();
                    r.put("key", t.toString()); r.put("name", name); r.put("size", size);
                    record.put(r);
                }
            }
        } catch (Exception e) {
            missing = true;
        }
        if (missing && !afterPermission && !hasMediaPermission()) {
            requestPermissions(mediaPermissions(), REQ_PERM); // sigue en onRequestPermissionsResult
            return;
        }
        if (targets.isEmpty() || Build.VERSION.SDK_INT < 30) {
            say(2);
            viewSaved(replaceViewId);
            return;
        }
        try {
            // A la papelera del teléfono: se puede recuperar durante 30 días
            replacedPending = record.toString();
            PendingIntent pi = MediaStore.createTrashRequest(getContentResolver(), targets, true);
            startIntentSenderForResult(pi.getIntentSender(), REQ_DELETE, null, 0, 0, 0);
        } catch (Exception e) {
            say(2);
            viewSaved(replaceViewId);
        }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_PERM) startReplace(true);
        if (requestCode == REQ_PERM_SCAN) startScan(true);
    }

    private void dropCapture(Uri u) {
        if (u == null) return;
        try { getContentResolver().delete(u, null, null); } catch (Exception ignored) { }
    }

    // ------------------------------------------------------------ Buscar en el teléfono
    private boolean granted(String[] perms) {
        for (String p : perms) if (checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED) return false;
        return true;
    }

    private String[] scanPermissions() {
        if (Build.VERSION.SDK_INT < 33) return new String[]{Manifest.permission.READ_EXTERNAL_STORAGE};
        List<String> l = new ArrayList<>();
        if (scanKinds.contains("i")) l.add(Manifest.permission.READ_MEDIA_IMAGES);
        if (scanKinds.contains("v")) l.add(Manifest.permission.READ_MEDIA_VIDEO);
        if (scanKinds.contains("a")) l.add(Manifest.permission.READ_MEDIA_AUDIO);
        return l.toArray(new String[0]);
    }

    private void startScan(boolean afterPermission) {
        final String[] need = scanPermissions();
        if (!granted(need) && !afterPermission) { requestPermissions(need, REQ_PERM_SCAN); return; }
        final boolean perm = granted(need);
        final String kinds = scanKinds;
        new Thread(new Runnable() {
            @Override public void run() { scanMedia(kinds, perm); }
        }).start();
    }

    private int register(Uri u) {
        synchronized (devById) { devById.put(++devSeq, u); return devSeq; }
    }

    private JSONObject item(Uri u, String name, long size, String type, long dateMs, boolean doc, String path) throws Exception {
        JSONObject o = new JSONObject();
        int n = register(u);
        synchronized (originals) { originals.put(key(name, size), u); }
        o.put("id", n); o.put("key", u.toString()); o.put("name", name); o.put("size", size);
        o.put("type", type == null ? "" : type); o.put("date", dateMs); o.put("url", "/__dev/" + n); o.put("doc", doc);
        o.put("path", path == null ? "" : path);
        return o;
    }

    /** Lista fotos, videos y audio del teléfono (salvo lo que ya guardó esta app). */
    private void scanMedia(String kinds, boolean perm) {
        JSONArray arr = new JSONArray();
        List<Uri> cols = new ArrayList<>();
        if (kinds.contains("i")) cols.add(MediaStore.Images.Media.EXTERNAL_CONTENT_URI);
        if (kinds.contains("v")) cols.add(MediaStore.Video.Media.EXTERNAL_CONTENT_URI);
        if (kinds.contains("a")) cols.add(MediaStore.Audio.Media.EXTERNAL_CONTENT_URI);
        String[] base = {MediaStore.MediaColumns._ID, MediaStore.MediaColumns.DISPLAY_NAME, MediaStore.MediaColumns.SIZE,
                MediaStore.MediaColumns.MIME_TYPE, MediaStore.MediaColumns.DATE_MODIFIED, MediaStore.MediaColumns.RELATIVE_PATH};
        // Duración y medidas sirven para estimar el ahorro; si el teléfono no las da, se sigue sin ellas
        String[] full = {base[0], base[1], base[2], base[3], base[4], base[5],
                MediaStore.MediaColumns.DURATION, MediaStore.MediaColumns.WIDTH, MediaStore.MediaColumns.HEIGHT};
        for (Uri col : cols) {
            if (!scanCollection(col, full, arr)) scanCollection(col, base, arr);
        }
        finishScan(arr, perm);
    }

    private boolean scanCollection(Uri col, String[] proj, JSONArray arr) {
        int before = arr.length();
        try (Cursor c = getContentResolver().query(col, proj, MediaStore.MediaColumns.SIZE + ">0", null, MediaStore.MediaColumns.DATE_MODIFIED + " DESC")) {
            while (c != null && c.moveToNext()) {
                String path = c.getString(5), name = c.getString(1);
                if (name == null || (path != null && path.contains("UltraCompresor"))) continue;
                JSONObject o = item(ContentUris.withAppendedId(col, c.getLong(0)), name, c.getLong(2), c.getString(3), c.getLong(4) * 1000, false, path);
                if (proj.length > 6) {
                    if (!c.isNull(6)) o.put("dur", c.getLong(6));
                    if (!c.isNull(7)) o.put("w", c.getInt(7));
                    if (!c.isNull(8)) o.put("h", c.getInt(8));
                }
                arr.put(o);
            }
            return true;
        } catch (Exception e) {
            return arr.length() > before; // si ya había leído algo, no repetir
        }
    }

    /** Lista todos los archivos de una carpeta elegida por el usuario (y sus subcarpetas). */
    private void scanFolder(Uri tree) {
        JSONArray arr = new JSONArray();
        try { walk(tree, DocumentsContract.getTreeDocumentId(tree), "", arr, 0); } catch (Exception ignored) { }
        finishScan(arr, true);
    }

    private void walk(Uri tree, String docId, String path, JSONArray arr, int depth) {
        if (depth > 8 || arr.length() >= 20000) return;
        String[] proj = {DocumentsContract.Document.COLUMN_DOCUMENT_ID, DocumentsContract.Document.COLUMN_DISPLAY_NAME,
                DocumentsContract.Document.COLUMN_SIZE, DocumentsContract.Document.COLUMN_MIME_TYPE, DocumentsContract.Document.COLUMN_LAST_MODIFIED};
        List<String[]> dirs = new ArrayList<>();
        try (Cursor c = getContentResolver().query(DocumentsContract.buildChildDocumentsUriUsingTree(tree, docId), proj, null, null, null)) {
            while (c != null && c.moveToNext()) {
                String id = c.getString(0), name = c.getString(1), mime = c.getString(3);
                if (id == null || name == null) continue;
                if (DocumentsContract.Document.MIME_TYPE_DIR.equals(mime)) {
                    if (!"UltraCompresor".equals(name)) dirs.add(new String[]{id, path + name + "/"});
                } else if (!c.isNull(2) && c.getLong(2) > 0) {
                    arr.put(item(DocumentsContract.buildDocumentUriUsingTree(tree, id), name, c.getLong(2), mime, c.isNull(4) ? 0 : c.getLong(4), true, path));
                }
            }
        } catch (Exception ignored) { }
        for (String[] d : dirs) walk(tree, d[0], d[1], arr, depth + 1);
    }

    private void finishScan(JSONArray arr, boolean perm) {
        try {
            JSONObject o = new JSONObject();
            o.put("ok", true); o.put("perm", perm); o.put("items", arr);
            scanResult = o.toString();
        } catch (Exception e) {
            scanResult = "{\"ok\":false}";
        }
        fire("ultra-scan");
    }

    // ------------------------------------------------------------ Servir la app desde el APK
    private static String mimeFor(String path) {
        String p = path.toLowerCase();
        if (p.endsWith(".html")) return "text/html";
        if (p.endsWith(".js") || p.endsWith(".mjs")) return "text/javascript";
        if (p.endsWith(".css")) return "text/css";
        if (p.endsWith(".svg")) return "image/svg+xml";
        if (p.endsWith(".png")) return "image/png";
        if (p.endsWith(".json") || p.endsWith(".webmanifest")) return "application/json";
        if (p.endsWith(".wasm")) return "application/wasm";
        return "application/octet-stream";
    }

    private static WebResourceResponse status(int code, String reason) {
        return new WebResourceResponse("text/plain", "utf-8", code, reason, null, new ByteArrayInputStream(new byte[0]));
    }

    private class Client extends WebViewClient {
        @Override
        public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
            Uri url = request.getUrl();
            String scheme = url.getScheme();
            if ("blob".equals(scheme) || "data".equals(scheme) || "about".equals(scheme)) return null;
            if (!HOST.equals(url.getHost())) return status(403, "Blocked"); // nada sale del teléfono
            String path = url.getPath();
            if (path == null || path.equals("/")) path = "/index.html";
            try {
                if (path.startsWith("/__shared/")) {
                    int id = Integer.parseInt(path.substring("/__shared/".length()));
                    Uri src;
                    synchronized (sharedById) { src = sharedById.get(id); }
                    if (src == null) return status(404, "Not Found");
                    InputStream in = getContentResolver().openInputStream(src);
                    return new WebResourceResponse("application/octet-stream", null, in);
                }
                if (path.equals("/__tmp/video")) {
                    java.io.File f = transFile();
                    if (!f.exists()) return status(404, "Not Found");
                    return new WebResourceResponse("video/mp4", null, new java.io.FileInputStream(f));
                }
                if (path.equals("/__orig")) {
                    // Formatos que el motor web no abre (HEIC/HEIF): los decodifica Android y los entrega como JPEG
                    Uri src;
                    synchronized (originals) { src = originals.get(key(url.getQueryParameter("name"), Long.parseLong(url.getQueryParameter("size")))); }
                    if (src == null) return status(404, "Not Found");
                    android.graphics.Bitmap bmp = android.graphics.ImageDecoder.decodeBitmap(
                            android.graphics.ImageDecoder.createSource(getContentResolver(), src),
                            new android.graphics.ImageDecoder.OnHeaderDecodedListener() {
                                @Override public void onHeaderDecoded(android.graphics.ImageDecoder d, android.graphics.ImageDecoder.ImageInfo info, android.graphics.ImageDecoder.Source s2) {
                                    d.setAllocator(android.graphics.ImageDecoder.ALLOCATOR_SOFTWARE);
                                }
                            });
                    java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream();
                    bmp.compress(android.graphics.Bitmap.CompressFormat.JPEG, 96, bos);
                    bmp.recycle();
                    return new WebResourceResponse("image/jpeg", null, new ByteArrayInputStream(bos.toByteArray()));
                }
                if (path.startsWith("/__dev/")) {
                    int id = Integer.parseInt(path.substring("/__dev/".length()));
                    Uri src;
                    synchronized (devById) { src = devById.get(id); }
                    if (src == null) return status(404, "Not Found");
                    InputStream in = getContentResolver().openInputStream(src);
                    String o = url.getQueryParameter("o"), n = url.getQueryParameter("n");
                    if (o != null && n != null) { // solo un tramo del archivo (para comparar duplicados sin leerlo entero)
                        long skip = Long.parseLong(o);
                        while (skip > 0) {
                            long done = in.skip(skip);
                            if (done <= 0) { if (in.read() < 0) break; done = 1; }
                            skip -= done;
                        }
                        in = new Slice(in, Long.parseLong(n));
                    }
                    return new WebResourceResponse("application/octet-stream", null, in);
                }
                if (path.contains("..")) return status(404, "Not Found");
                InputStream in = getAssets().open("www" + path);
                String mime = mimeFor(path);
                String enc = mime.startsWith("text/") || mime.equals("application/json") || mime.equals("image/svg+xml") ? "utf-8" : null;
                return new WebResourceResponse(mime, enc, in);
            } catch (Exception e) {
                return status(404, "Not Found");
            }
        }

        /** Si el motor web se cae (por ejemplo, sin memoria con un archivo enorme), se reinicia la pantalla en vez de cerrar la app. */
        @Override
        public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
            if (view == web) {
                ((ViewGroup) view.getParent()).removeView(view);
                view.destroy();
                synchronized (sharedById) { sharedNew.clear(); }
                createWebView();
                Toast.makeText(MainActivity.this, "Ultra Compresor se reinició (memoria insuficiente)", Toast.LENGTH_LONG).show();
            }
            return true;
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
            return !HOST.equals(request.getUrl().getHost()); // no navegar fuera de la app
        }
    }

    // ------------------------------------------------------------ Selector de archivos y video a pantalla completa
    private class Chrome extends WebChromeClient {
        @Override
        public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
            if (fileCallback != null) fileCallback.onReceiveValue(null);
            fileCallback = callback;
            if (params.isCaptureEnabled()) {
                // <input capture>: abre la cámara del teléfono (la foto queda en una entrada temporal propia)
                try {
                    ContentValues v = new ContentValues();
                    v.put(MediaStore.MediaColumns.DISPLAY_NAME, "escaneo-" + System.currentTimeMillis() + ".jpg");
                    v.put(MediaStore.MediaColumns.MIME_TYPE, "image/jpeg");
                    v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/UltraCompresor/tmp");
                    captureUri = getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
                    Intent cam = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
                    cam.putExtra(MediaStore.EXTRA_OUTPUT, captureUri);
                    cam.setClipData(ClipData.newRawUri("", captureUri));
                    cam.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    startActivityForResult(cam, REQ_CAMERA);
                    return true;
                } catch (Exception e) {
                    dropCapture(captureUri);
                    captureUri = null; // sin cámara disponible: sigue con el selector de archivos
                }
            }
            Intent i = new Intent(Intent.ACTION_GET_CONTENT);
            i.addCategory(Intent.CATEGORY_OPENABLE);
            List<String> types = new ArrayList<>();
            boolean onlyMime = true;
            String[] accept = params.getAcceptTypes();
            if (accept != null) {
                for (String a : accept) {
                    if (a == null) continue;
                    for (String t : a.split(",")) {
                        t = t.trim();
                        if (t.isEmpty()) continue;
                        if (t.contains("/")) types.add(t); else onlyMime = false;
                    }
                }
            }
            if (!onlyMime || types.isEmpty()) {
                i.setType("*/*");
            } else if (types.size() == 1) {
                i.setType(types.get(0));
            } else {
                i.setType("*/*");
                i.putExtra(Intent.EXTRA_MIME_TYPES, types.toArray(new String[0]));
            }
            i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, params.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE);
            try {
                startActivityForResult(Intent.createChooser(i, null), REQ_PICK);
            } catch (Exception e) {
                fileCallback = null;
                callback.onReceiveValue(null);
            }
            return true;
        }

        @Override
        public void onShowCustomView(View view, CustomViewCallback callback) {
            if (customView != null) { callback.onCustomViewHidden(); return; }
            customView = view;
            customViewCallback = callback;
            ((FrameLayout) getWindow().getDecorView()).addView(view, new FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
            view.setBackgroundColor(0xFF000000);
            getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        }

        @Override
        public void onHideCustomView() { hideCustomView(); }
    }

    private void hideCustomView() {
        if (customView == null) return;
        ((FrameLayout) getWindow().getDecorView()).removeView(customView);
        customView = null;
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_VISIBLE);
        if (customViewCallback != null) customViewCallback.onCustomViewHidden();
        customViewCallback = null;
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_DELETE) {
            say(resultCode == RESULT_OK ? 0 : 1);
            if (resultCode == RESULT_OK) { lastReplaced = replacedPending; fire("ultra-replaced"); }
            viewSaved(replaceViewId);
            return;
        }
        if (requestCode == REQ_CAMERA) {
            Uri[] shot = null;
            if (resultCode == RESULT_OK && captureUri != null) { shot = new Uri[]{captureUri}; captures.add(captureUri); }
            else dropCapture(captureUri);
            captureUri = null;
            if (fileCallback != null) { fileCallback.onReceiveValue(shot); fileCallback = null; }
            return;
        }
        if (requestCode == REQ_DELETE_DEV) {
            fire(resultCode == RESULT_OK ? "ultra-deleted-ok" : "ultra-deleted-fail");
            return;
        }
        if (requestCode == REQ_TREE) {
            final Uri tree = resultCode == RESULT_OK && data != null ? data.getData() : null;
            if (tree == null) { scanResult = "{\"ok\":false,\"cancel\":true}"; fire("ultra-scan"); return; }
            new Thread(new Runnable() {
                @Override public void run() { scanFolder(tree); }
            }).start();
            return;
        }
        if (requestCode != REQ_PICK || fileCallback == null) return;
        Uri[] result = null;
        if (resultCode == RESULT_OK && data != null) {
            ClipData clip = data.getClipData();
            if (clip != null && clip.getItemCount() > 0) {
                result = new Uri[clip.getItemCount()];
                for (int i = 0; i < result.length; i++) result[i] = clip.getItemAt(i).getUri();
            } else if (data.getData() != null) {
                result = new Uri[]{data.getData()};
            }
        }
        if (result != null) for (Uri u : result) rememberOriginal(u);
        fileCallback.onReceiveValue(result);
        fileCallback = null;
    }

    // ------------------------------------------------------------ Puente con la página
    /** Métodos que la página llama como window.UltraAndroid.*. Corren fuera del hilo de interfaz. */
    private class Bridge {
        /** Empieza a guardar un archivo en Descargas/UltraCompresor. Devuelve un id, o -1 si falla. */
        @JavascriptInterface
        public int begin(String name, String mime) {
            return create(name, false, 0);
        }

        /**
         * Igual que begin, pero las fotos y videos van a la galería (Pictures o Movies / UltraCompresor).
         * takenMs es la fecha del original, para que quede en el mismo lugar de la galería.
         */
        @JavascriptInterface
        public int beginGallery(String name, double takenMs) {
            int id = create(name, true, (long) takenMs);
            return id >= 0 ? id : create(name, false, 0);
        }

        private int create(String name, boolean gallery, long takenMs) {
            try {
                String clean = (name == null || name.isEmpty() ? "archivo" : name).replaceAll("[\\\\/:*?\"<>|]", "_");
                String ext = clean.contains(".") ? clean.substring(clean.lastIndexOf('.') + 1).toLowerCase() : "";
                String byExt = MimeTypeMap.getSingleton().getMimeTypeFromExtension(ext);
                String type = byExt != null ? byExt : "application/octet-stream";
                Uri collection = MediaStore.Downloads.EXTERNAL_CONTENT_URI;
                String dir = Environment.DIRECTORY_DOWNLOADS;
                boolean media = false;
                if (gallery && type.startsWith("image/")) {
                    collection = MediaStore.Images.Media.EXTERNAL_CONTENT_URI; dir = Environment.DIRECTORY_PICTURES; media = true;
                } else if (gallery && type.startsWith("video/")) {
                    collection = MediaStore.Video.Media.EXTERNAL_CONTENT_URI; dir = Environment.DIRECTORY_MOVIES; media = true;
                } else if (gallery && type.startsWith("audio/")) {
                    collection = MediaStore.Audio.Media.EXTERNAL_CONTENT_URI; dir = Environment.DIRECTORY_MUSIC;
                }
                ContentValues v = new ContentValues();
                v.put(MediaStore.MediaColumns.DISPLAY_NAME, clean);
                v.put(MediaStore.MediaColumns.MIME_TYPE, type);
                v.put(MediaStore.MediaColumns.RELATIVE_PATH, dir + "/UltraCompresor");
                v.put(MediaStore.MediaColumns.IS_PENDING, 1);
                if (media && takenMs > 0) v.put(MediaStore.MediaColumns.DATE_TAKEN, takenMs);
                Pending p = new Pending();
                p.uri = getContentResolver().insert(collection, v);
                if (p.uri == null) return -1;
                p.out = getContentResolver().openOutputStream(p.uri);
                p.mime = type;
                if (p.out == null) { getContentResolver().delete(p.uri, null, null); return -1; }
                synchronized (pending) {
                    int id = ++pendingSeq;
                    pending.put(id, p);
                    return id;
                }
            } catch (Exception e) {
                return -1;
            }
        }

        /** ¿Este Android permite reemplazar el original? (hace falta Android 11 o superior) */
        @JavascriptInterface
        public boolean canReplace() {
            return Build.VERSION.SDK_INT >= 30;
        }

        /** Abre en la galería un archivo ya guardado. */
        @JavascriptInterface
        public void view(final int id) {
            runOnUiThread(new Runnable() {
                @Override public void run() { viewSaved(id); }
            });
        }

        /**
         * Reemplazo: borra los originales (lista JSON [{name,size}]) con confirmación de Android y
         * después abre en la galería el archivo viewId. msgs = JSON con los 3 avisos traducidos.
         */
        @JavascriptInterface
        public void replaceOriginals(final String json, final int viewId, final String msgs) {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    replaceJson = json; replaceViewId = viewId; replaceMsgs = msgs;
                    startReplace(false);
                }
            });
        }

        /** Agrega un bloque (en base64) al archivo en curso. */
        @JavascriptInterface
        public boolean append(int id, String base64) {
            Pending p;
            synchronized (pending) { p = pending.get(id); }
            if (p == null) return false;
            try {
                p.out.write(Base64.decode(base64, Base64.DEFAULT));
                return true;
            } catch (Exception e) {
                abort(id);
                return false;
            }
        }

        /** Cierra el archivo. Si share es true, abre además el menú Compartir. */
        @JavascriptInterface
        public boolean finish(int id, boolean share) {
            Pending p;
            synchronized (pending) { p = pending.remove(id); }
            if (p == null) return false;
            try {
                p.out.flush();
                p.out.close();
                ContentValues v = new ContentValues();
                v.put(MediaStore.MediaColumns.IS_PENDING, 0);
                getContentResolver().update(p.uri, v, null, null);
                synchronized (pending) { saved.put(id, p); }
            } catch (Exception e) {
                try { getContentResolver().delete(p.uri, null, null); } catch (Exception ignored) { }
                return false;
            }
            if (share) {
                final Intent send = new Intent(Intent.ACTION_SEND);
                send.setType(p.mime);
                send.putExtra(Intent.EXTRA_STREAM, p.uri);
                send.setClipData(ClipData.newRawUri("", p.uri));
                send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                runOnUiThread(new Runnable() {
                    @Override public void run() {
                        try { startActivity(Intent.createChooser(send, null)); } catch (Exception ignored) { }
                    }
                });
            }
            return true;
        }

        @JavascriptInterface
        public void abort(int id) {
            Pending p;
            synchronized (pending) { p = pending.remove(id); }
            if (p == null) return;
            try { p.out.close(); } catch (Exception ignored) { }
            try { getContentResolver().delete(p.uri, null, null); } catch (Exception ignored) { }
        }

        /** Archivos recibidos por "Compartir" que la página todavía no cargó: [{name,type,url}] */
        @JavascriptInterface
        public String sharedFiles() {
            JSONArray arr = new JSONArray();
            List<Integer> ids;
            synchronized (sharedById) {
                ids = new ArrayList<>(sharedNew);
                sharedNew.clear();
            }
            for (int id : ids) {
                try {
                    Uri u;
                    synchronized (sharedById) { u = sharedById.get(id); }
                    if (u == null) continue;
                    JSONObject o = new JSONObject();
                    o.put("name", displayName(u));
                    String type = getContentResolver().getType(u);
                    o.put("type", type != null ? type : "");
                    o.put("url", "/__shared/" + id);
                    arr.put(o);
                } catch (Exception ignored) { }
            }
            return arr.toString();
        }

        /** Busca en todo el teléfono. kinds: letras i (fotos), v (videos), a (audio). Avisa con el evento "ultra-scan". */
        @JavascriptInterface
        public void scan(final String kinds) {
            runOnUiThread(new Runnable() {
                @Override public void run() { scanKinds = kinds == null ? "" : kinds; startScan(false); }
            });
        }

        /** Deja elegir una carpeta y lista todo lo que tiene. Avisa con el evento "ultra-scan". */
        @JavascriptInterface
        public void scanFolder() {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    try {
                        startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE), REQ_TREE);
                    } catch (Exception e) {
                        scanResult = "{\"ok\":false}";
                        fire("ultra-scan");
                    }
                }
            });
        }

        @JavascriptInterface
        public String scanResult() {
            String r = scanResult;
            scanResult = "{}";
            return r;
        }

        /**
         * Borra originales encontrados con scan (lista JSON de ids). Android muestra su confirmación.
         * Avisa con "ultra-deleted-ok" o "ultra-deleted-fail".
         */
        @JavascriptInterface
        public void deleteDevice(final String idsJson) {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    try {
                        List<Uri> targets = new ArrayList<>();
                        JSONArray ids = new JSONArray(idsJson);
                        for (int i = 0; i < ids.length(); i++) {
                            Uri u;
                            synchronized (devById) { u = devById.get(ids.getInt(i)); }
                            if (u != null && "media".equals(u.getAuthority())) targets.add(u);
                        }
                        if (targets.isEmpty() || Build.VERSION.SDK_INT < 30) { fire("ultra-deleted-fail"); return; }
                        PendingIntent pi = MediaStore.createDeleteRequest(getContentResolver(), targets);
                        startIntentSenderForResult(pi.getIntentSender(), REQ_DELETE_DEV, null, 0, 0, 0);
                    } catch (Exception e) {
                        fire("ultra-deleted-fail");
                    }
                }
            });
        }

        /** Borra las fotos temporales de "Escanear documento". */
        @JavascriptInterface
        public void dropCaptures() {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    for (Uri u : captures) dropCapture(u);
                    captures.clear();
                }
            });
        }

        /** Originales que el último "Reemplazar" mandó a la papelera: JSON [{key, name, size}]. */
        @JavascriptInterface
        public String lastReplaced() {
            String r = lastReplaced;
            lastReplaced = "[]";
            return r;
        }

        /**
         * Pide a Android (que muestra su confirmación) mandar a la papelera, restaurar o borrar fotos, videos o audio.
         * kind: "trash" | "restore" | "delete"; urisJson: lista de direcciones content://media/... Avisa con
         * "ultra-deleted-ok" o "ultra-deleted-fail".
         */
        @JavascriptInterface
        public void mediaRequest(final String kind, final String urisJson) {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    try {
                        List<Uri> targets = new ArrayList<>();
                        JSONArray arr = new JSONArray(urisJson);
                        for (int i = 0; i < arr.length(); i++) {
                            String u = arr.getString(i);
                            if (ANY_MEDIA_URI.matcher(u).matches()) targets.add(Uri.parse(u));
                        }
                        if (targets.isEmpty() || Build.VERSION.SDK_INT < 30) { fire("ultra-deleted-fail"); return; }
                        PendingIntent pi = "delete".equals(kind)
                                ? MediaStore.createDeleteRequest(getContentResolver(), targets)
                                : MediaStore.createTrashRequest(getContentResolver(), targets, "trash".equals(kind));
                        startIntentSenderForResult(pi.getIntentSender(), REQ_DELETE_DEV, null, 0, 0, 0);
                    } catch (Exception e) {
                        fire("ultra-deleted-fail");
                    }
                }
            });
        }

        /** Empieza a recomprimir un video ya conocido (elegido o encontrado en el teléfono). false = no se puede. */
        @JavascriptInterface
        public boolean transcode(String name, String size, final double factor, final double bpp) {
            final Uri src;
            final long bytes;
            try { bytes = Long.parseLong(size); } catch (Exception e) { return false; }
            synchronized (originals) { src = originals.get(key(name, bytes)); }
            if (src == null || transStatus.startsWith("run:")) return false;
            transStop = false;
            transStatus = "run:0";
            new Thread(new Runnable() {
                @Override public void run() {
                    java.io.File out = transFile();
                    try {
                        out.delete();
                        int[] r = VideoTranscoder.run(MainActivity.this, src, bytes, out, factor, bpp, new VideoTranscoder.Progress() {
                            @Override public void at(double p) { transStatus = "run:" + p; }
                            @Override public boolean stopped() { return transStop; }
                        });
                        transStatus = "ok:" + out.length() + ":" + r[0] + ":" + r[1] + ":" + r[2];
                    } catch (Throwable e) {
                        out.delete();
                        transStatus = "err:" + e.getMessage();
                    }
                }
            }, "transcode").start();
            return true;
        }

        @JavascriptInterface
        public String transcodeStatus() {
            return transStatus;
        }

        @JavascriptInterface
        public void transcodeClear() {
            transStop = true;
            if (!transStatus.startsWith("run:")) { transFile().delete(); transStatus = ""; }
        }

        /** La app puede abrir por su cuenta imágenes que el motor web no (HEIC/HEIF). */
        @JavascriptInterface
        public boolean canDecode() {
            return true;
        }

        @JavascriptInterface
        public boolean isForeground() {
            return resumed;
        }

        /** Compresión en curso: notificación con el avance, y la app sigue trabajando aunque salgas de ella. */
        @JavascriptInterface
        public void work(final String text, final int pct) {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    working = true;
                    try {
                        if (Build.VERSION.SDK_INT >= 33 && !askedNotif && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                            askedNotif = true;
                            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIF);
                        }
                        if (WorkService.running) {
                            ((NotificationManager) getSystemService(NOTIFICATION_SERVICE)).notify(WorkService.ID_PROGRESS, WorkService.progress(MainActivity.this, text, pct));
                        } else {
                            startForegroundService(new Intent(MainActivity.this, WorkService.class).putExtra("text", text).putExtra("pct", pct));
                            serviceStarted = true;
                        }
                    } catch (Exception ignored) { }
                }
            });
        }

        /** Terminó la compresión: se va la notificación de avance; si la app no está a la vista, avisa el resultado. */
        @JavascriptInterface
        public void workDone(final String text) {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    working = false;
                    try {
                        if (serviceStarted) startService(new Intent(MainActivity.this, WorkService.class).putExtra("stop", true));
                    } catch (Exception e) {
                        try { stopService(new Intent(MainActivity.this, WorkService.class)); } catch (Exception ignored) { }
                    }
                    serviceStarted = false;
                    try {
                        if (!resumed && text != null && !text.isEmpty()) {
                            ((NotificationManager) getSystemService(NOTIFICATION_SERVICE)).notify(WorkService.ID_DONE, WorkService.done(MainActivity.this, text));
                        }
                    } catch (Exception ignored) { }
                }
            });
        }

        /** Mantiene la pantalla encendida mientras se comprime. */
        @JavascriptInterface
        public void keepAwake(final boolean on) {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    if (on) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                    else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                }
            });
        }
    }
}
