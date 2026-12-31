package io.github.ucraneo83.quintet;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;

import org.libsdl.app.SDLActivity;

/*
 * On-screen SNES pad: cross on the left, A B X Y on the right, L and R in the top corners, below them SELECT and MENU
 * on the left and START on the right. In the game it hands over the pad's bits; the settings menu listens to keys, so
 * there it sends the arrows, Enter (A) and Escape (B), one step for each touch of the cross; a touch beside the buttons
 * goes on to the menu, whose lines can be tapped.
 */
final class TouchPad extends View {
    /* the framework's bit order (snes_overlay_draw.h) */
    private static final int B = 1, Y = 2, SELECT = 4, START = 8, UP = 16, DOWN = 32, LEFT = 64, RIGHT = 128,
                             A = 256, X = 512, L = 1024, R = 2048, MENU = 4096;
    private static final int[][] MENU_KEYS = {
        { UP, KeyEvent.KEYCODE_DPAD_UP }, { DOWN, KeyEvent.KEYCODE_DPAD_DOWN },
        { LEFT, KeyEvent.KEYCODE_DPAD_LEFT }, { RIGHT, KeyEvent.KEYCODE_DPAD_RIGHT },
        { A, KeyEvent.KEYCODE_ENTER }, { START, KeyEvent.KEYCODE_ENTER }, { B, KeyEvent.KEYCODE_ESCAPE },
    };

    private static final class Button {
        final int bit;
        final String label;
        final RectF box = new RectF();
        Button(int bit, String label) { this.bit = bit; this.label = label; }
    }

    private final Button[] buttons = {
        new Button(A, "A"), new Button(B, "B"), new Button(X, "X"), new Button(Y, "Y"),
        new Button(L, "L"), new Button(R, "R"), new Button(SELECT, "SELECT"), new Button(START, "START"),
        new Button(MENU, "MENU"),
    };
    private final Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG), text = new Paint(Paint.ANTI_ALIAS_FLAG);
    private float crossX, crossY, crossR;
    private int held;
    private int stale;          /* held when the menu opened or closed: counts again only after the finger has left it */
    private boolean menu, small, tapping, swapped;
    private int oneWay;         /* in the menu: the direction this touch of the cross stands for */

    TouchPad(Context c) {
        super(c);
        text.setTextAlign(Paint.Align.CENTER);
        text.setColor(0xC0FFFFFF);
    }

    void show(boolean on) {
        int v = on ? VISIBLE : GONE;
        if (v == getVisibility()) return;
        if (!on) release();
        setVisibility(v);
    }

    /* the player wants B to accept in menus, not A */
    void setSwapped(boolean on) { swapped = on; }

    void setMenu(boolean on) {
        if (on == menu) return;
        stale |= held;      /* else a finger resting on MENU would close the menu again */
        release();          /* nothing stays held across the change */
        menu = on;
    }

    /* a controller is connected: only MENU stays */
    void setSmall(boolean on) {
        if (on == small) return;
        release();
        small = on;
        invalidate();
    }

    void release() { set(0); }

    @Override
    protected void onSizeChanged(int w, int h, int ow, int oh) {
        float u = Math.min(w, h) / 10f;
        crossR = 1.9f * u;
        crossX = 2.4f * u;
        crossY = h - 3.0f * u;
        float fx = w - 2.4f * u, fy = h - 3.0f * u, d = 1.25f * u, r = 0.8f * u;
        round(0, fx + d, fy, r);
        round(1, fx, fy + d, r);
        round(2, fx, fy - d, r);
        round(3, fx - d, fy, r);
        buttons[4].box.set(0.4f * u, 0.4f * u, 2.8f * u, 1.5f * u);
        buttons[5].box.set(w - 2.8f * u, 0.4f * u, w - 0.4f * u, 1.5f * u);
        /* these three beside the picture, under L and R: at the bottom they lay on the game's text */
        buttons[6].box.set(0.4f * u, 1.9f * u, 2.4f * u, 2.65f * u);
        buttons[7].box.set(w - 2.4f * u, 1.9f * u, w - 0.4f * u, 2.65f * u);
        buttons[8].box.set(0.4f * u, 3.1f * u, 2.4f * u, 3.85f * u);
        text.setTextSize(0.45f * u);
    }

    private void round(int i, float x, float y, float r) { buttons[i].box.set(x - r, y - r, x + r, y + r); }

    @Override
    protected void onDraw(Canvas c) {
        float t = crossR / 3f;
        if (!small) {
        arm(c, UP, crossX - t, crossY - crossR, crossX + t, crossY - t);
        arm(c, DOWN, crossX - t, crossY + t, crossX + t, crossY + crossR);
        arm(c, LEFT, crossX - crossR, crossY - t, crossX - t, crossY + t);
        arm(c, RIGHT, crossX + t, crossY - t, crossX + crossR, crossY + t);
        }
        for (Button b : buttons) {
            if (small && b.bit != MENU) continue;
            fill.setColor((held & b.bit) != 0 ? 0x90FFFFFF : 0x40FFFFFF);
            float r = Math.min(b.box.width(), b.box.height()) / 2f;
            c.drawRoundRect(b.box, r, r, fill);
            c.drawText(b.label, b.box.centerX(), b.box.centerY() - (text.ascent() + text.descent()) / 2f, text);
        }
    }

    private void arm(Canvas c, int bit, float x0, float y0, float x1, float y1) {
        fill.setColor((held & bit) != 0 ? 0x90FFFFFF : 0x40FFFFFF);
        c.drawRect(x0, y0, x1, y1, fill);
    }

    @Override
    public boolean onTouchEvent(MotionEvent e) {
        int action = e.getActionMasked(), up = -1, now = 0;
        if (action == MotionEvent.ACTION_DOWN) {
            oneWay = 0;
            tapping = menu && at(e.getX(), e.getY()) == 0 && Math.hypot(e.getX() - crossX, e.getY() - crossY) > crossR;
            if (tapping) SDLActivity.onNativeMouse(MotionEvent.BUTTON_PRIMARY, MotionEvent.ACTION_DOWN, e.getX(), e.getY(), false);
        }
        if (action == MotionEvent.ACTION_CANCEL || action == MotionEvent.ACTION_UP) {
            if (tapping) SDLActivity.onNativeMouse(0, MotionEvent.ACTION_UP, e.getX(), e.getY(), false);
            tapping = false;
            oneWay = 0;
            stale = 0;
            release();
            return true;
        }
        if (tapping) return true;
        if (action == MotionEvent.ACTION_POINTER_UP) up = e.getActionIndex();
        for (int i = 0; i < e.getPointerCount(); i++)
            if (i != up) now |= at(e.getX(i), e.getY(i));
        stale &= now;
        set(now & ~stale);
        return true;
    }

    private int at(float x, float y) {
        /* the buttons first: on a nearly square screen SELECT lies at the edge of the cross */
        for (Button b : buttons) {
            if (small && b.bit != MENU) continue;
            float m = 0.15f * b.box.height();
            if (x >= b.box.left - m && x <= b.box.right + m && y >= b.box.top - m && y <= b.box.bottom + m)
                return b.bit;
        }
        float dx = x - crossX, dy = y - crossY, dist = (float) Math.hypot(dx, dy);
        if (menu && !small && dist < 1.15f * crossR) {      /* a finger is never quite still: it must not change lines by itself */
            if (oneWay == 0 && dist > 0.25f * crossR) {
                float ax = Math.abs(dx), ay = Math.abs(dy);
                if (ax > 1.4f * ay) oneWay = dx < 0 ? LEFT : RIGHT;
                else if (ay > 1.4f * ax) oneWay = dy < 0 ? UP : DOWN;
            }
            return oneWay;
        }
        if (!menu && !small && dist < 1.35f * crossR) {
            if (dist < 0.2f * crossR) return 0;
            int bits = 0;       /* eight directions of 45 degrees each */
            if (Math.abs(dx) > 0.383f * dist) bits |= dx < 0 ? LEFT : RIGHT;
            if (Math.abs(dy) > 0.383f * dist) bits |= dy < 0 ? UP : DOWN;
            return bits;
        }
        return 0;
    }

    private void set(int now) {
        int changed = now ^ held;
        if (changed == 0) return;
        held = now;
        if ((changed & MENU) != 0) key(KeyEvent.KEYCODE_INSERT, (now & MENU) != 0);
        if (menu) {
            for (int[] k : MENU_KEYS) {
                int bit = !swapped ? k[0] : k[0] == A ? B : k[0] == B ? A : k[0];
                if ((changed & bit) != 0) key(k[1], (now & bit) != 0);
            }
        } else {
            Game.nativeButtons(now & 0xfff);
        }
        invalidate();
    }

    private static void key(int code, boolean down) {
        if (down) SDLActivity.onNativeKeyDown(code);
        else SDLActivity.onNativeKeyUp(code);
    }
}
