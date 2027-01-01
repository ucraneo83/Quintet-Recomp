package io.github.ucraneo83.quintet;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;

import org.libsdl.app.SDLActivity;

/*
 * The buttons on the screen, placed by PadLayout. In the game it hands over the pad's bits; the settings menu listens to
 * keys, so there it sends the arrows, Enter (A) and Escape (B), one step for each touch of the cross; a touch beside the
 * buttons goes on to the menu, whose lines can be tapped.
 */
final class TouchPad extends View {
    private static final int B = PadLayout.B, START = PadLayout.START, UP = PadLayout.UP, DOWN = PadLayout.DOWN, LEFT = PadLayout.LEFT,
            RIGHT = PadLayout.RIGHT, A = PadLayout.A, MENU = PadLayout.MENU, FAST = PadLayout.FAST;
    private static final int[][] MENU_KEYS = {
        { UP, KeyEvent.KEYCODE_DPAD_UP }, { DOWN, KeyEvent.KEYCODE_DPAD_DOWN },
        { LEFT, KeyEvent.KEYCODE_DPAD_LEFT }, { RIGHT, KeyEvent.KEYCODE_DPAD_RIGHT },
        { A, KeyEvent.KEYCODE_ENTER }, { START, KeyEvent.KEYCODE_ENTER }, { B, KeyEvent.KEYCODE_ESCAPE },
    };

    private final Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG), line = new Paint(Paint.ANTI_ALIAS_FLAG), text = new Paint(Paint.ANTI_ALIAS_FLAG);
    private PadLayout place = new PadLayout(1, 1, false);
    private int held;
    private int stale;          /* held when the menu opened or closed: counts again only after the finger has left it */
    private boolean menu, small, tapping, swapped, hidden;
    private int oneWay;         /* in the menu: the direction this touch of the cross stands for */

    TouchPad(Context c) {
        super(c);
        text.setTextAlign(Paint.Align.CENTER);
        text.setColor(0xC0FFFFFF);
        line.setStyle(Paint.Style.STROKE);
        line.setColor(0x90FFFFFF);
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
        lay();
    }

    /** Only MENU is there: a controller is used. */
    boolean isSmall() {
        return small;
    }

    /* a controller is connected: only MENU stays */
    void setSmall(boolean on) {
        if (on == small) return;
        release();
        small = on;
        invalidate();
    }

    /* the player has hidden MENU (settings menu, CONTROLS): a tap on its place, or in the top left corner, shows it for a few seconds */
    void setHidden(boolean on) {
        if (on == hidden) return;
        stale |= held & MENU;
        hidden = on;
        invalidate();
    }

    void release() { set(0); }

    private void lay() {
        place = new PadLayout(Math.max(getWidth(), 1), Math.max(getHeight(), 1), menu);
        invalidate();
    }

    @Override
    protected void onSizeChanged(int w, int h, int ow, int oh) {
        super.onSizeChanged(w, h, ow, oh);
        release();          /* turned while a button was held */
        lay();
    }

    @Override
    protected void onDraw(Canvas c) {
        PadLayout p = place;
        line.setStrokeWidth(p.unit * .004f);
        if (!small) {
            disc(c, p.padX, p.padY, p.padR, false);
            int[] way = {RIGHT, DOWN, LEFT, UP};
            for (int i = 0; i < 4; i++)
                disc(c, p.padX + p.padR * .62f * (float) Math.cos(i * Math.PI / 2), p.padY + p.padR * .62f * (float) Math.sin(i * Math.PI / 2),
                        p.padR * .30f, (held & way[i]) != 0);
        }
        for (int i = 0; i < PadLayout.BITS.length; i++) {
            if (p.r[i] == 0 || small && PadLayout.BITS[i] != MENU || hidden && PadLayout.BITS[i] == MENU) continue;
            String name = PadLayout.NAMES[i];
            disc(c, p.x[i], p.y[i], p.r[i], (held & PadLayout.BITS[i]) != 0);
            text.setTextSize(p.r[i] * (name.length() > 1 ? .46f : .75f));
            c.drawText(name, p.x[i], p.y[i] - (text.ascent() + text.descent()) / 2, text);
        }
    }

    private void disc(Canvas c, float x, float y, float r, boolean on) {
        fill.setColor(on ? 0x70FFFFFF : 0x28FFFFFF);
        c.drawCircle(x, y, r, fill);
        c.drawCircle(x, y, r, line);
    }

    @Override
    public boolean onTouchEvent(MotionEvent e) {
        int action = e.getActionMasked(), up = -1, now = 0;
        if (action == MotionEvent.ACTION_DOWN) {
            oneWay = 0;
            if (hidden && (place.at(e.getX(), e.getY()) == MENU || Math.max(e.getX(), e.getY()) < .13f * Math.min(getWidth(), getHeight()))) {
                Game.nativeMenuPeek();
                setHidden(false);
                stale |= MENU;          /* this touch only shows it */
                return true;
            }
            tapping = menu && at(e.getX(), e.getY()) == 0 && Math.hypot(e.getX() - place.padX, e.getY() - place.padY) > place.padR;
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
        if (hidden) now &= ~MENU;
        stale &= now;
        set(now & ~stale);
        return true;
    }

    private int at(float x, float y) {
        int hit = place.at(x, y), cross = UP | DOWN | LEFT | RIGHT;
        if (small) return hit & MENU;
        if (!menu || (hit & ~cross) != 0) return hit;
        /* In the menu a touch of the cross is one direction for as long as it lasts: a finger is never quite still, and it must
         * not change lines by itself. */
        float dx = x - place.padX, dy = y - place.padY, far = (float) Math.hypot(dx, dy), ax = Math.abs(dx), ay = Math.abs(dy);
        if (far > 1.15f * place.padR) return 0;
        if (oneWay == 0 && far > .25f * place.padR) {
            if (ax > 1.4f * ay) oneWay = dx < 0 ? LEFT : RIGHT;
            else if (ay > 1.4f * ax) oneWay = dy < 0 ? UP : DOWN;
        }
        return oneWay;
    }

    private void set(int now) {
        int changed = now ^ held;
        if (changed == 0) return;
        held = now;
        if ((changed & FAST) != 0) Game.nativeFast((now & FAST) != 0);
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
