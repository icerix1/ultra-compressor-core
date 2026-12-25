package com.ultracompresor.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;

/**
 * Servicio en primer plano: mientras se comprime muestra una notificación con el avance y evita
 * que Android duerma o cierre la app al salir de ella o apagar la pantalla.
 */
public class WorkService extends Service {
    static final String CHANNEL = "trabajo";
    static final int ID_PROGRESS = 1;
    static final int ID_DONE = 2;
    static volatile boolean running;

    private PowerManager.WakeLock lock;

    @Override
    public IBinder onBind(Intent intent) { return null; }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        String text = intent != null ? intent.getStringExtra("text") : null;
        int pct = intent != null ? intent.getIntExtra("pct", 0) : 0;
        Notification n = progress(this, text == null ? "" : text, pct);
        try {
            if (Build.VERSION.SDK_INT >= 34) startForeground(ID_PROGRESS, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC);
            else startForeground(ID_PROGRESS, n);
        } catch (Exception e) {
            stopSelf();
            return START_NOT_STICKY;
        }
        if (intent != null && intent.getBooleanExtra("stop", false)) {
            running = false;
            stopForeground(true);
            stopSelf();
            return START_NOT_STICKY;
        }
        running = true;
        try {
            if (lock == null) {
                lock = ((PowerManager) getSystemService(POWER_SERVICE)).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "ultracompresor:trabajo");
                lock.acquire(6 * 60 * 60 * 1000L);
            }
        } catch (Exception ignored) { }
        return START_NOT_STICKY;
    }

    @Override
    public void onDestroy() {
        running = false;
        try { if (lock != null && lock.isHeld()) lock.release(); } catch (Exception ignored) { }
        lock = null;
        super.onDestroy();
    }

    private static Notification.Builder base(Context c, String text) {
        NotificationManager nm = (NotificationManager) c.getSystemService(NOTIFICATION_SERVICE);
        if (nm.getNotificationChannel(CHANNEL) == null) {
            NotificationChannel ch = new NotificationChannel(CHANNEL, c.getString(R.string.app_name), NotificationManager.IMPORTANCE_LOW);
            nm.createNotificationChannel(ch);
        }
        Intent open = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent pi = PendingIntent.getActivity(c, 0, open, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        return new Notification.Builder(c, CHANNEL)
                .setContentTitle(c.getString(R.string.app_name))
                .setContentText(text)
                .setContentIntent(pi)
                .setOnlyAlertOnce(true);
    }

    static Notification progress(Context c, String text, int pct) {
        return base(c, text).setSmallIcon(android.R.drawable.stat_sys_download).setOngoing(true)
                .setProgress(100, Math.max(0, Math.min(100, pct)), false).build();
    }

    static Notification done(Context c, String text) {
        return base(c, text).setSmallIcon(android.R.drawable.stat_sys_download_done).setAutoCancel(true).build();
    }
}
