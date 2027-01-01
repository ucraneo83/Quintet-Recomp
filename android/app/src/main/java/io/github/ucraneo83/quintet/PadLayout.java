package io.github.ucraneo83.quintet;

/** Where the buttons on the screen are, for any size of it: the one layout of all the maintainer's games, from the ActRaiser 2 port
 *  (PolyForm Noncommercial 1.0.0; its tools/test_pad_layout.sh checks it on a PC for many screens).
 *
 *  SELECT is to the right of L and START to the left of R, level with them (the user, 2026-12-30: "Start and select shoudlnt be lower than
 *  L and R"). Sideways the buttons lie at both ends: beside the picture where there is room (from about 19:9 on), see-through over its
 *  edges where not. Upright the picture stands at the top and the buttons below it, but MENU: that is at the top left as sideways, in a free
 *  strip above the picture (the user, 2026-12-31). The host leaves the same strip free (menu_button.h, MenuStrip).
 *
 *  While the settings menu is open, only the buttons it uses are there, in the same places (the user, 2026-12-30: "The menu but59n
 *  changes positi9n when you open and close the menu"). */
final class PadLayout {
    // The host's order of the buttons.
    static final int B = 1, Y = 2, SELECT = 4, START = 8, UP = 16, DOWN = 32, LEFT = 64, RIGHT = 128,
            A = 256, X = 512, L = 1024, R = 2048, MENU = 4096, FAST = 8192;
    static final int[] BITS = {B, A, Y, X, L, R, SELECT, START, MENU, FAST};
    static final String[] NAMES = {"B", "A", "Y", "X", "L", "R", "SELECT", "START", "MENU", ">>"};
    static final float TOP = .05f, STRIP = .14f, SHAPE = .75f;          // upright: black above the picture, by the height and for MENU by the width; the picture's height by its width

    /** Upright: where the picture begins. */
    static float strip(int w, int h) { return Math.max(TOP * h, STRIP * w); }

    final boolean upright;
    /** The middle and the radius of each button, in the order of BITS, and of the cross; all in dots. */
    final float[] x = new float[BITS.length], y = new float[BITS.length], r = new float[BITS.length];
    final float padX, padY, padR, unit;
    PadLayout(int w, int h, boolean menu) {
        upright = w < h * 1.15f;
        if (!upright) {
            float u = unit = h, side = Math.max((w - h / SHAPE) / 2f, 0), edge = .01f * u;
            float k = Math.min(Math.max(side, .41f * u) - 2 * edge, .42f * u), c = Math.max(side, k + 2 * edge), in = (c - k) / 2f;   // k: the width they take
            put(8, in + .056f * u, edge + .056f * u, .056f * u);
            padX = c / 2f;
            padY = .67f * u;
            padR = k / 2f;
            four(w - c / 2f, .67f * u, .3f * k, .2f * k);
            float l = in + .075f * u, s = l + .164f * u, row = .211f * u;          // SELECT near L, both towards the edge of the screen
            put(4, l, row, .075f * u);
            put(5, w - l, row, .075f * u);
            put(6, s, row, .058f * u);
            put(7, w - s, row, .058f * u);
            put(9, w - in - .056f * u, edge + .056f * u, .056f * u);           // fast forward: across from MENU, above R
            if (menu) hideOthers();
            return;
        }
        float strip = strip(w, h), under = strip + SHAPE * w, room = Math.max(h - under, .2f * h), u = unit = Math.min(w, room / .84f);
        float from = h - room + (room - .84f * u) * .4f, row = from + .10f * u;     // with room to spare, nearer to the thumbs
        padX = Math.max(.26f * w, .22f * u);
        padY = from + .42f * u;
        padR = .20f * u;
        four(w - padX, padY, .125f * u, .078f * u);
        put(4, .11f * w, row, .070f * u);                                       // L, SELECT, fast forward, START, R
        put(6, .29f * w, row, .058f * u);
        put(9, .50f * w, row, .058f * u);
        put(7, .71f * w, row, .058f * u);
        put(5, .89f * w, row, .070f * u);
        put(8, .075f * w, strip / 2, .058f * w);                                // MENU, above the picture
        if (menu) hideOthers();
    }

    /** A radius of 0: not there. */
    private void hideOthers() {
        for (int i = 0; i < BITS.length; i++) if ((BITS[i] & (A | B | MENU)) == 0) r[i] = 0;
    }

    private void put(int i, float px, float py, float pr) {
        x[i] = px;
        y[i] = py;
        r[i] = pr;
    }

    /** B below, A right, Y left, X above. */
    private void four(float cx, float cy, float away, float size) {
        put(0, cx, cy + away, size);
        put(1, cx + away, cy, size);
        put(2, cx - away, cy, size);
        put(3, cx, cy - away, size);
    }

    /** The button under a finger, or the directions. */
    int at(float px, float py) {
        float dx = px - padX, dy = py - padY, far = (float) Math.hypot(dx, dy);
        int hit = 0;
        double near = 1.2;                                                      // one finger, one button: the nearest
        for (int i = 0; i < BITS.length; i++) {
            double away = r[i] > 0 ? Math.hypot(px - x[i], py - y[i]) / r[i] : 9;
            if (away < near) {
                near = away;
                hit = BITS[i];
            }
        }
        if (hit != 0 || far >= padR * 1.35f || far < padR * .22f) return hit;
        int eighth = (int) Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) & 7;     // 0 = right, then clockwise
        return new int[] {RIGHT, RIGHT | DOWN, DOWN, DOWN | LEFT, LEFT, LEFT | UP, UP, UP | RIGHT}[eighth];
    }
}
