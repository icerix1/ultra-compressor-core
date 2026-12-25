package com.ultracompresor.app;

import android.Manifest;
import android.app.Activity;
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
    private int replaceViewId;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        takeIntent(getIntent(), false);
        createWebView();
    }

    private void createWebView() {
        web = new WebView(this);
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
    protected void onDestroy() {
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

    /** Anota nombre y tamaño de un archivo elegido o compartido, para poder ubicar el original después. */
    private void rememberOriginal(Uri uri) {
        if (uri == null) return;
        try (Cursor c = getContentResolver().query(uri, new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE}, null, null, null)) {
            if (c != null && c.moveToFirst() && !c.isNull(0) && !c.isNull(1)) {
                synchronized (originals) { originals.put(key(c.getString(0), c.getLong(1)), uri); }
            }
        } catch (Exception ignored) { }
    }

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
                else if (!targets.contains(t)) targets.add(t);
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
            PendingIntent pi = MediaStore.createDeleteRequest(getContentResolver(), targets);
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
            viewSaved(replaceViewId);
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
