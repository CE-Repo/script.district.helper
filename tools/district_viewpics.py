"""Draws the small pictures of the views in the view picker (Custom_1161_ViewPicker.xml): media/district/views/<view>_<layer>.png.

Each layer is white and gets its colour in the skin (Pick_Layers), so the pictures follow the colours of the skin.
The measures below are those of the pages, in skin pixels (1920 x 1080). Run it after a view has changed (outside Kodi):
  python3 tools/district_viewpics.py ../skin.district/media/district/views
"""
import math
import os
import struct
import sys
import zlib

W, H = 480, 270     # px of a picture
Q = 4               # skin pixels per px
LAYERS = ('ground', 'surface', 'raised', 'ink', 'ink2', 'accent', 'onaccent')


class Picture:
    def __init__(self):
        self.layers = {name: [0.0] * (W * H) for name in LAYERS}
        self.box('ground', 0, 0, 1920, 1080, 96)
        self.page = self.layers['ground'][:]

    def _paint(self, layer, x0, y0, x1, y1, cover):
        px = self.layers[layer]
        page = getattr(self, 'page', None)
        for y in range(max(0, math.floor(y0)), min(H, math.ceil(y1))):
            for x in range(max(0, math.floor(x0)), min(W, math.ceil(x1))):
                a = cover(x + 0.5, y + 0.5)
                if a > 0:
                    i = y * W + x
                    if page:
                        a *= page[i]
                    px[i] += a * (1 - px[i])

    def box(self, layer, x, y, w, h, r=0, a=1.0, ring=0):
        """A rounded box; ring: only its edge, that thick."""
        x, y, w, h, r, ring = (v / Q for v in (x, y, w, h, r, ring))
        r = min(r, w / 2, h / 2)
        cx, cy = x + w / 2, y + h / 2

        def cover(px, py):
            dx, dy = abs(px - cx) - w / 2 + r, abs(py - cy) - h / 2 + r
            d = math.hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - r
            c = min(1, max(0, 0.5 - d))
            if ring:
                c -= min(1, max(0, 0.5 - d - ring))
            return a * c
        self._paint(layer, x - 1, y - 1, x + w + 1, y + h + 1, cover)

    def line(self, layer, x, cy, w, h=14, a=1.0, align='left'):
        """A line of text, cy: its middle."""
        x -= {'left': 0, 'center': w / 2, 'right': w}[align]
        self.box(layer, x, cy - h / 2, w, h, h / 2, a)

    def art(self, x, y, w, h, n=0, focused=False, zoom=1.06):
        """A poster or picture; n makes neighbours differ a little."""
        if focused:
            x, y, w, h = x - w * (zoom - 1) / 2, y - h * (zoom - 1) / 2, w * zoom, h * zoom
            self.box('accent', x - 9, y - 9, w + 18, h + 18, 24, 0.9, 7)
        self.box('raised', x, y, w, h, 16, 1.0 if focused else (0.95, 0.72, 0.85, 0.65, 0.9)[n % 5])
        self.box('ink', x, y, w, h, 16, 0.07)

    def save(self, folder, name):
        for layer, px in self.layers.items():
            rows = b''.join(b'\0' + b''.join(b'\xff\xff\xff' + bytes((round(a * 255),)) for a in px[y * W:(y + 1) * W])
                            for y in range(H))
            with open(os.path.join(folder, '%s_%s.png' % (name, layer)), 'wb') as out:
                out.write(b'\x89PNG\r\n\x1a\n')
                for kind, data in ((b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 6, 0, 0, 0)),
                                   (b'IDAT', zlib.compress(rows, 9)), (b'IEND', b'')):
                    out.write(struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data)))


def bar(p):
    """The menu bar and the clock."""
    for n, (x, w) in enumerate(((80, 144), (269, 93), (406, 107), (556, 111), (711, 126))):
        p.line('ink' if n == 2 else 'ink2', x, 90, w, 18, 1 if n == 2 else 0.8)
    p.line('accent', 406, 114, 107, 6)
    p.line('ink2', 1694, 76, 124, 13, 0.8, 'right')
    p.line('ink2', 1694, 104, 216, 13, 0.8, 'right')
    p.box('ink2', 1705, 66, 4, 48, 0, 0.8)
    p.line('ink', 1840, 90, 110, 34, 0.85, 'right')


def badges(p, x, cy, widths, h=30, center=True):
    if center:
        x -= (sum(widths) + 10 * (len(widths) - 1)) / 2
    for w in widths:
        p.box('raised', x, cy - h / 2, w, h, 8)
        p.line('ink', x + 14, cy, w - 28, 10, 0.75)
        x += w + 10


def ratings(p, x, cy, count, step, size=26):
    for n in range(count):
        p.box('ink', x + n * step, cy - size / 2, size, size, 7, 0.85)
        p.line('ink2', x + n * step + size + 9, cy, step - size - 32, 14)


def details(p):
    """The three cards on the left."""
    p.box('surface', 80, 168, 606, 484, 20)
    p.line('ink', 383, 246, 430, 58, 0.95, 'center')
    badges(p, 383, 345, (103, 104, 104))
    badges(p, 383, 387, (106, 155))
    p.line('ink', 383, 435, 362, 17, 0.9, 'center')
    for n, w in enumerate((480, 520, 508, 420)):
        p.line('ink2', 383, 471 + 33 * n, w, 13, 0.75, 'center')
    ratings(p, 126, 617, 5, 108)
    p.box('surface', 80, 692, 606, 100, 20)
    for cy, w1, w2 in ((726, 138, 122), (760, 138, 162)):
        for x, w in ((106, w1), (394, w2)):
            p.box('ink2', x, cy - 9, 18, 18, 5, 0.8)
            p.line('ink', x + 31, cy, w, 14, 0.85)
    p.box('ink2', 376, 714, 3, 57, 0, 0.35)
    p.box('surface', 80, 832, 606, 183, 20)
    p.line('ink', 104, 880, 144, 14, 0.85)
    p.line('ink', 104, 932, 150, 42, 0.95)
    p.line('raised', 104, 977, 258, 9)
    p.line('accent', 104, 977, 110, 9)
    p.box('ink2', 376, 867, 3, 114, 0, 0.35)
    for cy, w in ((880, 90), (924, 56), (968, 126)):
        p.box('ink2', 394, cy - 9, 18, 18, 5, 0.8)
        p.line('ink', 425, cy, w, 14, 0.85)


def narrow(p):
    bar(p)
    details(p)
    p.box('surface', 725.7, 168, 1114.3, 848, 20)
    p.line('ink', 1840, 1044, 300, 17, 0.9, 'right')


def wide(p):
    bar(p)
    p.box('surface', 80, 168, 1760, 848, 20)
    p.line('ink', 960, 1047, 270, 17, 1, 'center')
    p.line('ink', 1840, 1047, 300, 17, 0.9, 'right')


def grid(p):
    narrow(p)
    for n in range(18):
        p.art(750.9 + 181.5 * (n % 6), 193.2 + 274.2 * (n // 6), 157, 249.6, n, n == 1)


def wall(p):
    wide(p)
    for n in range(27):
        p.art(104.9 + 192.8 * (n % 9), 193.2 + 274.3 * (n // 9), 168, 249.5, n, n == 1)


def land(p):
    wide(p)
    for n in range(20):
        p.art(104.9 + 347 * (n % 5), 193.2 + 205.7 * (n // 5), 322.3, 181, n + n // 5, n == 1, 1.04)


def spotlight(p):
    def fanart(x, y):
        x, y = x * Q, y * Q
        side = min(1, max(0, (x - 760) / 620))
        low = min(1, max(0, (800 - y) / 420))
        return 0.95 * side * side * (3 - 2 * side) * low * low * (3 - 2 * low)
    p._paint('raised', 190, 0, W, 200, fanart)
    bar(p)
    p.line('ink', 80, 201, 300, 76, 0.95)
    badges(p, 80, 294, (116, 100, 206), 36, False)
    badges(p, 80, 341, (196, 102, 158, 120), 36, False)
    p.line('ink', 80, 400, 640, 20, 0.95)
    for n, w in enumerate((606, 636, 620, 480)):
        p.line('ink2', 80, 446 + 40 * n, w, 15, 0.8)
    ratings(p, 80, 624, 5, 126, 32)
    p.line('ink', 80, 727, 150, 20, 0.95)
    p.line('ink2', 250, 727, 210, 15, 0.8)
    for n in range(5):
        x = 80 + 426 * n
        p.art(x, 754, 400, 225, n, n == 0, 1.03)
        p.line('ink', x, 1010, (128, 312, 152, 148, 200)[n], 16, 0.8)
        p.line('ink2', x, 1038, (182, 224, 222, 178, 200)[n], 12, 0.65)


def rows(p):
    narrow(p)
    for n, (title, sub) in enumerate(((158, 386), (290, 422), (236, 410), (236, 414), (208, 434), (260, 400))):
        y = 193.2 + 137.65 * n
        p.art(751.5, y, 190.6, 110, n, n == 0, 1.03)
        p.line('accent' if n == 0 else 'ink', 970, y + 13, title, 19)
        p.line('ink2', 970, y + 44, sub, 12, 0.7)
        p.line('ink2', 970, y + 70, (735, 780, 782, 714, 795, 760)[n], 13, 0.9)
        p.line('ink2', 970, y + 98, (703, 737, 753, 798, 750, 690)[n], 13, 0.9)


def episodes(p):
    narrow(p)
    for n in range(5):
        x = 766 + 208.4 * n
        p.box('raised', x, 191.5, 200.8, 44.4, 12)
        if n == 0:
            p.box('ink', x, 191.5, 200.8, 44.4, 12, 0.18)
        p.line('ink', x + 100.4, 213.7, 84, 14, 0.9, 'center')
        y = 264 + 148.3 * n
        p.art(766, y, 191, 110, n, n == 0, 1.03)
        p.line('accent' if n == 0 else 'ink', 985, y + 13, (605, 626, 382, 298, 494)[n], 19)
        p.line('ink2', 985, y + 44, 62, 12, 0.7)
        p.line('ink2', 985, y + 70, (745, 776, 792, 767, 796)[n], 13, 0.9)
        p.line('ink2', 985, y + 98, (764, 684, 704, 640, 784)[n], 13, 0.9)


def titles(p):
    narrow(p)
    for n in range(11):
        y = 189.2 + 73.37 * n
        on = n == 1
        if on:
            p.box('accent', 750.8, y + 3.8, 1064, 65.8, 18, 0.32)
        p.box('raised', 768, y + 14, 45, 45, 10, 1 if on else 0.9)
        p.line('accent' if on else 'ink', 832, y + 36.7, (330, 262, 196, 420, 150, 296, 372, 236, 180, 344, 268)[n], 18, 0.95)
        p.line('accent' if on else 'ink2', 1792, y + 36.7, 128, 13, 0.8, 'right')


VIEWS = {'grid': grid, 'wall': wall, 'spotlight': spotlight, 'rows': rows, 'episodes': episodes, 'wide': land, 'list': titles}

if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for view, draw in VIEWS.items():
        picture = Picture()
        draw(picture)
        picture.save(sys.argv[1], view)
