package io.github.ucraneo83.quintet;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.ActivityInfo;
import android.content.res.AssetManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.system.ErrnoException;
import android.system.Os;
import android.util.Log;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

import org.libsdl.app.SDLActivity;
import org.libsdl.app.SDLControllerManager;

/** The game itself. It reads its files "beside the program": here that is the app's own folder, into which the files that
 *  come with the app are copied once for every version. What the player has there (saves, settings, ROM) is not touched. */
public class Game extends SDLActivity {
    @Override protected String[] getLibraries() { return new String[]{"main"}; }          // SDL is linked into it
    @Override protected String[] getArguments() { return new String[0]; }          // the start screen (shared/start_screen.c) comes first

    @Override protected void onCreate(Bundle b) {
        File root = folder();
        if (root != null) {
            unpack(root);
            env("SNESRECOMP_DATA_DIR", root.getPath());
        }
        env("SDL_ACCELEROMETER_AS_JOYSTICK", "0");   // the motion sensor would be the first controller and take player 1
        env("START_ROM", new File(root == null ? getFilesDir() : root, "rom.sfc").getPath());
        env("SDL_JOYSTICK_HIDAPI", "0");              // Android's own controller support, without asking for USB rights
        super.onCreate(b);
        if (mBrokenLibraries || mLayout == null) return;
        pad = new TouchPad(this);
        pad.setVisibility(View.GONE);
        mLayout.addView(pad, new ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
    }
    private static void env(String name, String value) { try { Os.setenv(name, value, true); } catch (ErrnoException e) { Log.w("quintet", e.toString()); } }
    /** SDL 2 registers its receivers without saying whether other apps may call them, which newer Androids refuse. They may not. */
    @Override public Intent registerReceiver(BroadcastReceiver r, IntentFilter f) {
        return Build.VERSION.SDK_INT >= 33 ? registerReceiver(r, f, Context.RECEIVER_NOT_EXPORTED) : super.registerReceiver(r, f);
    }
    @Override public void setOrientationBis(int w, int h, boolean resizable, String hint) { setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_FULL_USER); }          // upright the picture is at the top, the buttons below

    /* The on-screen pad shows while the game runs; with a controller connected only its MENU button stays, for controllers without L3 (after the Cybernator port of the same maintainer). */
    static native int nativeState(boolean controller);          // 0 not running yet, 1 game, 2 settings menu, 3 the same and B accepts
    static native void nativeButtons(int pad);
    static native void nativeFast(boolean down);
    static native boolean nativeMenuShown();
    static native void nativeMenuPeek();
    private final Handler handler = new Handler(Looper.getMainLooper());
    private TouchPad pad;
    private final Runnable watch = new Runnable() {
        @Override public void run() {
            int now = nativeState(pad != null && pad.isSmall());
            pad.setMenu(now >= 2);
            pad.setSwapped(now == 3);
            pad.setSmall(controller());
            if (now != 0) pad.setHidden(!nativeMenuShown());
            pad.show(now != 0);
            handler.postDelayed(this, 200);
        }
    };
    @Override protected void onResume() { super.onResume(); if (pad != null) handler.post(watch); }
    @Override protected void onPause() { handler.removeCallbacks(watch); if (pad != null) pad.release(); super.onPause(); }
    /** The phone's Back works like Esc: it opens the settings menu and goes one step back in it. SDL would swallow it. A controller's own back button stays with SDL. */
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        if (e.getKeyCode() != KeyEvent.KEYCODE_BACK || pad == null || nativeState(pad.isSmall()) == 0 || SDLControllerManager.isDeviceSDLJoystick(e.getDeviceId())) return super.dispatchKeyEvent(e);
        if (e.getAction() == KeyEvent.ACTION_DOWN && e.getRepeatCount() == 0) onNativeKeyDown(KeyEvent.KEYCODE_ESCAPE);
        else if (e.getAction() == KeyEvent.ACTION_UP) onNativeKeyUp(KeyEvent.KEYCODE_ESCAPE);
        return true;
    }
    private static boolean controller() {
        for (int id : InputDevice.getDeviceIds()) {
            InputDevice d = InputDevice.getDevice(id);
            if (d != null && !d.isVirtual() && (d.getSources() & InputDevice.SOURCE_GAMEPAD) == InputDevice.SOURCE_GAMEPAD && d.hasKeys(KeyEvent.KEYCODE_BUTTON_A)[0]) return true;
        }
        return false;
    }

    /** CHOOSE ROM and IMPORT of the start screen (called from the game's thread): the phone's own file chooser. What is chosen is copied
     *  into the app's folder; the start screen looks at it there and says whether it is the right one. */
    static final int FILE = 83;
    public void pick() {
        runOnUiThread(() -> {
            try { startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), FILE); }
            catch (RuntimeException e) { nativePicked("", "NO FILE CHOOSER ON THIS DEVICE"); }
        });
    }
    /** EXPORT of the start screen: the phone asks where the zip goes (a folder, a cloud drive), then it is copied there. */
    static final int GIVE = 84;
    private File given;
    public void give(String file, String name) {
        runOnUiThread(() -> {
            given = new File(getExternalFilesDir(null), file);
            try { startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/zip").putExtra(Intent.EXTRA_TITLE, name), GIVE); }
            catch (RuntimeException e) { nativePicked("", "NO FILE CHOOSER ON THIS DEVICE"); }
        });
    }
    private void stored(int result, Intent data) {
        if (result != RESULT_OK || data == null || data.getData() == null || given == null) { nativePicked("", "-"); return; }
        final android.net.Uri u = data.getData(); final File from = given;
        new Thread(() -> {
            try (InputStream in = new FileInputStream(from); OutputStream o = getContentResolver().openOutputStream(u, "wt")) {
                if (o == null) throw new IOException();
                byte[] b = new byte[65536]; for (int n; (n = in.read(b)) > 0; ) o.write(b, 0, n);
                o.flush();
            } catch (IOException | RuntimeException e) {
                try { android.provider.DocumentsContract.deleteDocument(getContentResolver(), u); } catch (Exception x) { /* half a file may be left there */ }
                nativePicked("", "THE FILE COULD NOT BE WRITTEN"); return;
            }
            String n = nameOf(u);
            nativePicked("", "+" + (n == null ? "" : n));
        }).start();
    }
    /** The name the phone shows for a file, or null. */
    private String nameOf(android.net.Uri u) {
        try (android.database.Cursor c = getContentResolver().query(u, new String[]{android.provider.OpenableColumns.DISPLAY_NAME}, null, null, null)) { return c != null && c.moveToFirst() ? c.getString(0) : null; }
        catch (RuntimeException e) { return null; }
    }
    static native void nativePicked(String path, String name);          // "" as path: nothing was chosen
    @Override protected void onActivityResult(int request, int result, Intent data) {
        if (request == GIVE) { stored(result, data); return; }
        if (request != FILE) { super.onActivityResult(request, result, data); return; }
        if (result != RESULT_OK || data == null || data.getData() == null) { nativePicked("", ""); return; }
        final android.net.Uri u = data.getData();
        new Thread(() -> {
            File to = new File(getExternalFilesDir(null), "picked.tmp"); String name = nameOf(u);
            if (name == null) name = u.getLastPathSegment();          // the last part of its address then
            try (InputStream in = getContentResolver().openInputStream(u); OutputStream o = new FileOutputStream(to)) {
                byte[] b = new byte[65536]; long all = 0;
                for (int n; (n = in.read(b)) > 0; ) { o.write(b, 0, n); if ((all += n) > (256L << 20)) throw new IOException(); }
                nativePicked(to.getPath(), name == null ? "?" : name);
            } catch (IOException | RuntimeException e) { nativePicked("", "THE FILE COULD NOT BE READ"); }
        }).start();
    }

    /** A game that is over must not leave its memory behind for the next start: Android keeps the process, and with it all variables.
     *  What was going on has been stored when the app went to the background (quintet_menu.c). */
    @Override protected void onDestroy() { super.onDestroy(); android.os.Process.killProcess(android.os.Process.myPid()); }
    /** The app's folder. Just after the phone has started its storage may not be there yet, and the app would end at once: wait for it, three seconds at most. */
    private File folder() {
        for (int i = 0; ; i++) {
            File root = getExternalFilesDir(null);
            if (root != null && Environment.MEDIA_MOUNTED.equals(Environment.getExternalStorageState(root)) && (root.isDirectory() || root.mkdirs()) && root.canWrite()) return root;
            if (i == 30) return root;
            try { Thread.sleep(100); } catch (InterruptedException e) { return root; }
        }
    }
    private void unpack(File root) {
        String now;
        try { now = Long.toString(getPackageManager().getPackageInfo(getPackageName(), 0).lastUpdateTime); } catch (Exception e) { now = "?"; }
        File mark = new File(root, ".unpacked");
        try (InputStream in = new FileInputStream(mark)) { byte[] x = new byte[64]; int n = in.read(x); if (n > 0 && now.equals(new String(x, 0, n))) return; } catch (IOException e) { /* first start */ }
        for (String d : new String[]{"assets", "i18n", "mods", "licenses"}) copy(getAssets(), d, new File(root, d));
        try (OutputStream o = new FileOutputStream(mark)) { o.write(now.getBytes()); } catch (IOException e) { Log.w("quintet", e.toString()); }
    }
    private static void copy(AssetManager am, String path, File to) {
        try {
            String[] c = am.list(path);
            if (c != null && c.length > 0) { to.mkdirs(); for (String x : c) copy(am, path + "/" + x, new File(to, x)); return; }
            if (to.getName().equals("state.toml") && to.exists()) return;          // the player's choice of mods
            try (InputStream in = am.open(path); OutputStream o = new FileOutputStream(to)) { byte[] b = new byte[65536]; for (int n; (n = in.read(b)) > 0; ) o.write(b, 0, n); }
        } catch (IOException e) { /* this game has no such folder */ }
    }
}
