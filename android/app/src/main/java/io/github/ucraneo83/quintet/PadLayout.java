package io.github.ucraneo83.quintet;

/** Where the buttons on the screen are, for any size of it: the one layout of all the maintainer's games, from the ActRaiser 2 port
 *  (PolyForm Noncommercial 1.0.0; its tools/test_pad_layout.sh checks it on a PC for many screens).
 *
 *  Sideways the buttons lie at both ends, SELECT under L and START under R. Upright (since build 12; before, they were far too large
 *  and lay on top of each other) the picture stands at the top and all buttons below it: the host puts it there
 *  by the same number, TOP (host_main.c, SdlRenderer_BeginDraw).
 *
 *  While the settings menu is open sideways, only the buttons it uses are there, beside the picture: they lay on its text. */
final class PadLayout {
    // The host's order of the buttons.
    static final int B = 1, Y = 2, SELECT = 4, START = 8, UP = 16, DOWN = 32, LEFT = 64, RIGHT = 128,
            A = 256, X = 512, L = 1024, R = 2048, MENU = 4096;
    static final int[] BITS = {B, A, Y, X, L, R, SELECT, START, MENU};
    static final String[] NAMES = {"B", "A", "Y", "X", "L", "R", "SELECT", "START", "MENU"};
    static final float TOP = .05f, SHAPE = .75f;              // upright: black above the picture, its height by its width

    final boolean upright;
    /** The middle and the radius of each button, in the order of BITS, and of the cross; all in dots. */
    final float[] x = new float[BITS.length], y = new float[BITS.length], r = new float[BITS.length];
    final float padX, padY, padR, unit;

    PadLayout(int w, int h) {
        this(w, h, false);
    }

    PadLayout(int w, int h, boolean menu) {
        upright = w < h * 1.15f;
        if (!upright && menu) {
            float u = unit = h, side = Math.max((w - h / SHAPE) / 2f, 0);
            padR = Math.min(.20f * u, Math.max(side * .47f, .13f * u));
            padX = Math.max(side / 2f, padR + .01f * u);
            padY = .62f * u;
            float br = Math.min(.085f * u, Math.max(side * .42f, .07f * u)), bx = Math.max(side / 2f, br + .01f * u);
            put(1, w - bx, .50f * u, br);
            put(0, w - bx, .50f * u + 2.5f * br, br);
            put(8, Math.max(side / 2f, .06f * u), .10f * u, .050f * u);
            return;                                                              // the others: radius 0, not there
        }
        if (!upright) {
            float u = unit = h;
            padX = .27f * u;
            padY = .67f * u;
            padR = .21f * u;
            four(w - .29f * u, .67f * u, .17f * u, .085f * u);
            put(4, .16f * u, .20f * u, .075f * u);
            put(5, w - .16f * u, .20f * u, .075f * u);
            put(6, .16f * u, .36f * u, .055f * u);                            // under L and R, beside the picture: at the bottom
            put(7, w - .16f * u, .36f * u, .055f * u);                        // they lay on it (the user, 2026-12-30)
            put(8, .10f * u, .06f * u, .050f * u);
            return;
        }
        float under = TOP * h + SHAPE * w, room = Math.max(h - under, .2f * h), u = unit = Math.min(w, room / .84f);
        float from = h - room + (room - .84f * u) * .4f;                      // with room to spare, nearer to the thumbs
        padX = Math.max(.26f * w, .22f * u);
        padY = from + .42f * u;
        padR = .20f * u;
        four(w - padX, padY, .125f * u, .078f * u);
        put(4, padX, from + .10f * u, .070f * u);
        put(5, w - padX, from + .10f * u, .070f * u);
        put(8, w / 2f, from + .10f * u, .055f * u);
        put(6, w / 2f - .11f * u, from + .75f * u, .058f * u);
        put(7, w / 2f + .11f * u, from + .75f * u, .058f * u);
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

    /** The buttons under a finger. */
    int at(float px, float py) {
        float dx = px - padX, dy = py - padY, far = (float) Math.hypot(dx, dy);
        int hit = 0;
        for (int i = 0; i < BITS.length; i++)
            if (r[i] > 0 && Math.hypot(px - x[i], py - y[i]) < r[i] * 1.2f) hit |= BITS[i];
        if (hit != 0 || far >= padR * 1.35f || far < padR * .22f) return hit;
        int eighth = (int) Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) & 7;     // 0 = right, then clockwise
        return new int[] {RIGHT, RIGHT | DOWN, DOWN, DOWN | LEFT, LEFT, LEFT | UP, UP, UP | RIGHT}[eighth];
    }
}
