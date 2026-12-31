package io.github.ucraneo83.quintet;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.view.View;

/** A Super Nintendo cartridge as in the launchers of the other packages (shared/snes_cartridge_imgui.h, same measures); no picture file. */
class CartView extends View {
    private static final float ASPECT = 1.55f;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final int label, stripe, wide;
    private Canvas c; private float W, H, x0, y0, line;

    CartView(Context k, int label, int stripe, int wide) { super(k); this.label = label; this.stripe = stripe; this.wide = wide; setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO); }
    @Override protected void onMeasure(int w, int h) {
        int x = resolveSize(wide, w); setMeasuredDimension(x, resolveSize(Math.round(x / ASPECT), h));
    }
    private static int grey(float v) { int g = Math.round(v * 255), b = Math.min(255, Math.round(v * 1.03f * 255)); return 0xff000000 | g << 16 | g << 8 | b; }
    private float x(float f) { return x0 + W * f; }
    private float y(float f) { return y0 + H * f; }
    private void px(float l, float t, float r, float b, int col, float round) { p.setColor(col); c.drawRoundRect(l, t, r, b, round, round, p); }
    private void box(float l, float t, float r, float b, int col, float round) { px(x(l), y(t), x(r), y(b), col, W * round); }

    @Override protected void onDraw(Canvas k) {
        c = k; W = Math.min(getWidth(), getHeight() * ASPECT); H = W / ASPECT; x0 = (getWidth() - W) / 2; y0 = (getHeight() - H) / 2; line = Math.max(1, H * .012f);
        for (int side = 0; side < 2; side++) {          // the wings, each with grooves and a screw
            float l = side == 1 ? .80f : 0, r = side == 1 ? 1 : .20f, a = side == 1 ? .835f : .008f, b = side == 1 ? .992f : .165f;
            box(l, .045f, r, 1, grey(.36f), .018f); px(x(l) + line, y(.045f) + line, x(r) - line, y(1) - line, grey(.58f), W * .015f);
            for (int i = 0; i < 5; i++) {
                float t = y(.185f + i * .135f);
                px(x(a), t, x(b), t + line * 1.5f, grey(.36f), 0); px(x(a), t + line * 1.5f, x(b), t + line * 2.5f, grey(.70f), 0);
            }
            float s = x(side == 1 ? .915f : .085f), t = y(.90f);
            p.setColor(grey(.36f)); c.drawCircle(s, t, W * .017f, p); p.setColor(grey(.20f)); c.drawCircle(s, t, W * .009f, p);
        }
        box(.165f, 0, .835f, 1, grey(.36f), .018f); px(x(.165f) + line, y0 + line, x(.835f) - line, y0 + H - line, grey(.68f), W * .015f);          // the middle
        px(x(.185f), y0 + line, x(.815f), y0 + line * 2, grey(.80f), 0);
        box(.215f, .075f, .785f, .555f, grey(.40f), .014f); px(x(.215f) + line, y(.075f) + line, x(.785f) - line, y(.555f) - line, label, W * .012f); box(.245f, .425f, .755f, .505f, stripe, .006f);          // label
        box(.295f, .655f, .705f, .93f, grey(.40f), .008f); box(.305f, .700f, .695f, .93f, grey(.60f), .004f); box(.305f, .905f, .695f, .93f, grey(.76f), .004f);          // recess
    }
}
