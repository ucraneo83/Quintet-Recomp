package io.github.ucraneo83.quintet;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.zip.CRC32;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/** The first start: the player chooses their own ROM with Android's file chooser (plain, with a copier header, or in a zip).
 *  It is checked and copied into the app's own folder; after that this screen is passed over. No game is in the app. */
public class PickRom extends Activity {
    private static final int PICK = 1, MAX = 16 * 1024 * 1024;
    private TextView text;

    static File rom(Activity a) { return new File(a.getExternalFilesDir(null), a.getString(R.string.rom_file)); }

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (getExternalFilesDir(null) != null && rom(this).length() > 0) { play(); return; }
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL); l.setGravity(Gravity.CENTER); l.setPadding(48, 48, 48, 48);
        text = new TextView(this); text.setTextSize(18); text.setGravity(Gravity.CENTER); text.setPadding(0, 0, 0, 40);
        text.setText(getString(R.string.app_name) + "\n\nThis app contains no game. Choose your own ROM:\n" + getString(R.string.rom_name) + "\n(also inside a zip file)");
        Button c = new Button(this); c.setText("Choose ROM"); c.setOnClickListener(v -> pick());
        l.addView(text); l.addView(c); setContentView(l); c.requestFocus();
    }
    private void pick() {
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
        try { startActivityForResult(i, PICK); } catch (RuntimeException e) { text.setText("This device has no file chooser."); }
    }
    @Override protected void onActivityResult(int request, int result, Intent data) {
        if (request != PICK || result != RESULT_OK || data == null || data.getData() == null) return;
        final Uri u = data.getData();
        text.setText("Checking...");
        new Thread(() -> { final String wrong = take(u); runOnUiThread(() -> { if (wrong == null) play(); else text.setText(wrong); }); }).start();
    }
    /** null: taken; otherwise what is wrong with the file */
    private String take(Uri u) {
        try {
            byte[] d;
            try (InputStream in = getContentResolver().openInputStream(u)) { d = all(in); }
            if (d == null) return "This file is too large for the game's ROM.";
            byte[] r = fits(d);
            if (r == null && d.length > 4 && d[0] == 'P' && d[1] == 'K')
                try (ZipInputStream z = new ZipInputStream(new java.io.ByteArrayInputStream(d))) {
                    for (ZipEntry e; r == null && (e = z.getNextEntry()) != null; ) { byte[] x = e.isDirectory() ? null : all(z); if (x != null) r = fits(x); }
                }
            if (r == null) return "This is not the right ROM.\nNeeded: " + getString(R.string.rom_name) + "\nCRC32 " + getString(R.string.rom_crc);
            File f = rom(this), t = new File(f.getPath() + ".new");
            try (FileOutputStream o = new FileOutputStream(t)) { o.write(r); o.getFD().sync(); }
            return t.renameTo(f) ? null : "The ROM could not be stored.";
        } catch (IOException | RuntimeException e) { return "The file could not be read."; }
    }
    private byte[] fits(byte[] d) {          // with or without the 512 bytes of a copier in front
        for (int skip : new int[]{0, 512}) {
            if (d.length <= skip) continue;
            CRC32 c = new CRC32(); c.update(d, skip, d.length - skip);
            if (String.format("%08X", c.getValue()).equals(getString(R.string.rom_crc))) return java.util.Arrays.copyOfRange(d, skip, d.length);
        }
        return null;
    }
    private static byte[] all(InputStream in) throws IOException {
        if (in == null) throw new IOException();
        ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[65536];
        for (int n; (n = in.read(b)) > 0; ) { o.write(b, 0, n); if (o.size() > MAX) return null; }
        return o.toByteArray();
    }
    private void play() { startActivity(new Intent(this, Game.class)); finish(); }
}
