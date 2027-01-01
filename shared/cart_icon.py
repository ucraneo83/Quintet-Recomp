"""The cartridge of the start screen (start_screen.c, Cartridge) as an icon, in a game's own two colours: python3 cart_icon.py OUT.png RRGGBB RRGGBB
Our own drawing, no maker's name or logo. Made while packing; only zlib is needed."""
import struct, sys, zlib
def icon(label, stripe, size=256):
    n = 96; px = [[(0, 0, 0, 0)] * n for _ in range(n)]
    def fill(x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w): px[j + 15][i + 6] = (c >> 16 & 255, c >> 8 & 255, c & 255, 255)
    line, wing, body, light = 0x56565E, 0x94949C, 0xADADB4, 0xCFCFD6
    top = sum(((label >> s & 255) * 3 + 255) // 4 << s for s in (0, 8, 16))
    for s in (0, 1):
        x = 68 * s
        fill(x, 4, 16, 61, line); fill(x + 1, 3, 14, 63, line); fill(x + 1, 4, 14, 61, wing)
        for i in range(5): fill(x + (3 if s else 2), 11 + i * 9, 11, 1, line); fill(x + (3 if s else 2), 12 + i * 9, 11, 1, light)
        fill(x + 7, 58, 3, 3, line)
    for a in ((14, 0, 56, 66, line), (15, 1, 54, 64, body), (16, 1, 52, 1, light), (15, 2, 1, 62, light), (18, 5, 48, 32, line), (19, 6, 46, 30, label), (19, 6, 46, 2, top),
              (21, 27, 42, 5, stripe), (25, 43, 34, 18, line), (26, 46, 32, 15, wing), (26, 59, 32, 2, light)): fill(*a)
    k = size // n; m = (size - n * k) // 2
    rows = [b''.join(bytes(px[(y - m) // k][(x - m) // k]) if m <= x < m + n * k and m <= y < m + n * k else bytes(4) for x in range(size)) for y in range(size)]
    part = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    return b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)) + part(b'IDAT', zlib.compress(b''.join(b'\0' + r for r in rows), 9)) + part(b'IEND', b'')
if __name__ == '__main__': open(sys.argv[1], 'wb').write(icon(int(sys.argv[2], 16), int(sys.argv[3], 16), 288))
