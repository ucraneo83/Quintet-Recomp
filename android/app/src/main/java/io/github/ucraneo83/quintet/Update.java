package io.github.ucraneo83.quintet;

import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageInstaller;
import android.os.Build;
import android.util.Log;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/** CHECK FOR UPDATE on a phone (shared/update.c does the rest): one download over the system's HTTPS, and handing the new app to the system's installer.
 *  That one asks the player, and refuses an app that is not signed with the same key. Called from the update's own thread. */
final class Update {
    private Update() { }
    static native boolean nativeGot(long bytes);          // true: the player wants to stop

    /** 1: whole, 0: no connection or refused, -1: stopped, -2: cannot be written */
    static int fetch(String url, String to, long max, boolean ask) {
        HttpURLConnection c = null;
        try {
            c = (HttpURLConnection) new URL(url).openConnection();          // goes from https only to https
            c.setConnectTimeout(10000); c.setReadTimeout(15000);
            c.setRequestProperty("User-Agent", "Quintet-Recomp-Updater");
            if (!"https".equals(c.getURL().getProtocol()) || (c.getResponseCode() != 200 && !(ask && c.getResponseCode() == 404))) return 0;          // 404: there is no release yet
            try (InputStream in = c.getResponseCode() == 200 ? c.getInputStream() : c.getErrorStream()) {
                if (in == null) return 0;
                OutputStream out;
                try { out = new FileOutputStream(to); } catch (IOException e) { return -2; }
                try (OutputStream o = out) {
                    byte[] b = new byte[1 << 16];
                    long got = 0;
                    for (int n; (n = in.read(b)) > 0; ) {
                        got += n;
                        if (got > max) return 0;
                        try { o.write(b, 0, n); } catch (IOException e) { return -2; }
                        if (nativeGot(got)) return -1;
                    }
                }
            }
            return 1;
        } catch (IOException | RuntimeException e) { Log.w("quintet", "update: " + e); return 0; }
        finally { if (c != null) c.disconnect(); }
    }

    /** true: the installer has it and asks the player now */
    static boolean install(final Context app, String apk) {
        final File f = new File(apk);
        final String done = app.getPackageName() + ".UPDATE";
        PackageInstaller all = app.getPackageManager().getPackageInstaller();
        int id = -1;
        try {
            PackageInstaller.SessionParams p = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
            p.setAppPackageName(app.getPackageName()); p.setSize(f.length());
            id = all.createSession(p);
            try (PackageInstaller.Session s = all.openSession(id)) {
                try (InputStream in = new FileInputStream(f); OutputStream out = s.openWrite("app", 0, f.length())) {
                    byte[] b = new byte[1 << 16];
                    for (int n; (n = in.read(b)) > 0; ) out.write(b, 0, n);
                    s.fsync(out);
                }
                BroadcastReceiver r = new BroadcastReceiver() {
                    @Override public void onReceive(Context c, Intent i) {
                        int status = i.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE);
                        if (status == PackageInstaller.STATUS_PENDING_USER_ACTION) {
                            Intent ask = i.getParcelableExtra(Intent.EXTRA_INTENT);
                            if (ask != null) try { app.startActivity(ask.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (RuntimeException e) { Log.w("quintet", "update: " + e); }
                            return;
                        }
                        Log.w("quintet", "update: installer says " + status + " " + i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE));
                        f.delete();
                        try { app.unregisterReceiver(this); } catch (RuntimeException e) { Log.w("quintet", e.toString()); }
                    }
                };
                if (Build.VERSION.SDK_INT >= 33) app.registerReceiver(r, new IntentFilter(done), Context.RECEIVER_NOT_EXPORTED); else app.registerReceiver(r, new IntentFilter(done));
                // the installer fills in its answer, so it may be changed; it can only come back to this app
                int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0);
                s.commit(PendingIntent.getBroadcast(app, id, new Intent(done).setPackage(app.getPackageName()), flags).getIntentSender());
            }
            return true;
        } catch (IOException | RuntimeException e) {
            Log.w("quintet", "update: " + e);
            if (id >= 0) try { all.abandonSession(id); } catch (RuntimeException x) { Log.w("quintet", x.toString()); }
            return false;
        }
    }
}
