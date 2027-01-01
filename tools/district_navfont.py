"""Builds fonts/DistrictNav-Medium.ttf of the skin: DistrictCaps Medium (also the clock) with the icons of the menu bar and of the buttons as
characters from U+E001 on. As characters they stand on the line of the text, take its colour and widen the button.

The shapes are drawn on a grid of 24 x 24 as those of Lucide (ISC License, https://lucide.dev), which many of them follow.
Each is then brought to the same height, with the same stroke.

Run it after every change here (outside Kodi):
  python3 tools/district_navfont.py ../skin.district/fonts/DistrictCaps-Medium.ttf ../skin.district/fonts/DistrictNav-Medium.ttf
"""
import math
import re
import struct
import sys

SIZE = 26           # font size in the menu bar (nav_26)
HEIGHT = 20         # px of every icon, with its stroke
STROKE = 2.25       # px, a little thinner than the stems of the letters
WIDEST = 24.5       # px: a wider one is made smaller (the gamepad)
GAP = 8             # px from the icon to the name
CAPS = 0.727        # height of the capitals, in em: the icons are centred on it
FILLED = {'play': (18, 2.5)}  # px: height and radius of the corners of the icons that are filled
FIRST = 0xE001
STEP = 12           # degrees per point of a curve


def circle(x, y, r):
    return 'M%s %sa%s %s 0 1 0 %s 0a%s %s 0 1 0 %s 0Z' % (x - r, y, r, r, 2 * r, r, r, -2 * r)


def rect(x, y, w, h, r):
    return ('M%s %sh%sa%s %s 0 0 1 %s %sv%sa%s %s 0 0 1 %s %sh%sa%s %s 0 0 1 %s %sv%sa%s %s 0 0 1 %s %sZ' % (
        x + r, y, w - 2 * r, r, r, r, r, h - 2 * r, r, r, -r, r, 2 * r - w, r, r, -r, -r, 2 * r - h, r, r, r, -r))


def star(x, y, r, inner):
    points = [(r if n % 2 == 0 else r * inner, math.pi * n / 5) for n in range(10)]
    return 'M' + 'L'.join('%.3f %.3f' % (x + far * math.sin(w), y - far * math.cos(w)) for far, w in points) + 'Z'


# the order is that of their characters (DS_NavIcon in Includes_Common.xml, ICONS in district_nav.py)
SHAPES = (
    ('search', circle(11, 11, 8) + 'M21 21L16.7 16.7'),
    ('home', 'M3 10.5L12 3L21 10.5V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2ZM9 21V14h6v7'),
    ('films', rect(3, 10.5, 18, 10.5, 2) + 'M3 10.5L2.4 7.2L19.6 3L20.4 6.2L3 10.5M7.3 6L10.3 8.7M12.8 4.7L15.8 7.4'),
    ('shows', rect(2, 7, 20, 14, 2) + 'M17 2l-5 5-5-5M10 11l5 3-5 3Z'),
    ('livetv', circle(12, 9, 1.5) + 'M8.1 12.9a5.5 5.5 0 0 1 0-7.8M15.9 5.1a5.5 5.5 0 0 1 0 7.8'
               'M4.9 16.1a10 10 0 0 1 0-14.2M19.1 1.9a10 10 0 0 1 0 14.2M12 11L8 21M12 11L16 21M9.4 17.5h5.2'),
    ('weather', 'M12 2v2M4.93 4.93l1.41 1.41M20 12h2M19.07 4.93l-1.41 1.41M15.947 12.65a4 4 0 0 0-5.925-4.128'
                'M13 22H7a5 5 0 1 1 4.9-6H13a3 3 0 0 1 0 6Z'),
    ('radio', rect(2, 8, 20, 13, 2) + circle(8, 14.5, 2.5) + 'M15 13h3M15 16.5h3M6 8L17 3'),
    ('music', 'M9 18V5l12-2v13' + circle(6, 18, 3) + circle(18, 16, 3)),
    ('musicvideos', rect(2, 3, 20, 18, 2) + 'M11.5 15.5V7.5l4.5 1.5' + circle(9.75, 15.5, 1.75)),
    ('pictures', rect(3, 3, 18, 18, 2) + circle(9, 9, 2) + 'M21 15l-3.086-3.086a2 2 0 0 0-2.828 0L6 21'),
    ('games', 'M6 11h4M8 9v4M15 12h.01M18 10h.01M17.32 5H6.68a4 4 0 0 0-3.978 3.59C2.604 9.416 2 14.456 2 16'
              'a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.414-1.414A2 2 0 0 1 9.828 16h4.344a2 2 0 0 1 1.414.586L17 18'
              'c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.545-.604-6.584-.702-7.41A4 4 0 0 0 17.32 5Z'),
    ('programs', 'M12 2L22 7L12 12L2 7ZM2 12l10 5 10-5M2 17l10 5 10-5'),
    ('videoaddons', rect(3, 3, 18, 18, 2) + 'M10 8l6 4-6 4Z'),
    ('musicaddons', 'M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1'
                    'a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3'),
    ('pictureaddons', 'M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3Z'
                      + circle(12, 13, 3)),
    ('gameaddons', rect(3, 15, 18, 6, 2) + 'M12 15V9M6.5 15v-2' + circle(12, 6, 3)),
    ('favourites', 'M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26Z'),
    ('files', 'M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13'
              'a2 2 0 0 0 2 2Z'),
    ('own', star(14.5, 9.5, 7.5, .45) + 'M2 22L7 17M2 15.5l3-3M8.5 22l3-3'),
)

# the buttons of the spotlight and the info pages: first an empty character as wide as GAP, then icons that end with their
# stroke, as they also stand alone (TitleBtn_C_... in Includes_TitleButtons.xml)
SAME = dict(SHAPES)
BUTTONS = (
    ('play', 'M5.5 3L20 12L5.5 21Z'),
    ('folder', SAME['files']),
    ('again', 'M3 12a9 9 0 1 0 9-9a9.75 9.75 0 0 0-6.74 2.74L3 8M3 3v5h5'),
    ('clapper', SAME['films']),
    ('info', rect(2, 3.5, 20, 17, 2.5) + 'M6.5 8.5v7M11 9h6.5M11 15h4.5'),
    ('more', 'M4 4l8 8-8 8M12 4l8 8-8 8'),
    ('stack', SAME['programs']),
    ('playlist', 'M3 5h17M3 11.5h10M3 18h7M15 12.5L21.5 16.5L15 20.5Z'),
    ('tv', SAME['shows']),
    ('camera', rect(2, 5, 14, 14, 2) + 'M16 11L22 7V17L16 13'),
    ('star', SAME['favourites']),
    ('similar', rect(8, 8, 14, 14, 2) + 'M4 16a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2'),
    ('film', rect(3, 3, 18, 18, 2) + 'M8 3v18M16 3v18M3 9h5M3 15h5M16 9h5M16 15h5'),
    ('picture', SAME['pictures']),
    ('landscape', rect(2, 5, 20, 14, 2)),
    ('refresh', 'M21 12a9 9 0 1 1-9-9a9.75 9.75 0 0 1 6.74 2.74L21 8M21 3v5h-5'),
    ('tag', 'M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0'
            'l6.58-6.58a2.426 2.426 0 0 0 0-3.42ZM7.5 7.5h.01'),
    ('edit', 'M4 20L5 15.5L16.5 4a2.1 2.1 0 0 1 3.5 3.5L8.5 19ZM14 6.5L17.5 10'),
    ('sparkle', 'M10 3L12 9L18 11L12 13L10 19L8 13L2 11L8 9ZM19 16.5v5M16.5 19h5'),
    ('caption', 'M3 5h18M3 12h12M3 19h15'),
    ('system', 'M3 7h8M19 7h2M3 17h2M13 17h8' + circle(15, 7, 3.5) + circle(9, 17, 3.5)),
)


def arc(p, r, large, sweep, q):
    """Points of an SVG arc (a circle's) after p up to q."""
    dx, dy = (q[0] - p[0]) / 2, (q[1] - p[1]) / 2
    half = math.hypot(dx, dy)
    r = max(r, half)
    away = math.sqrt(max(0, r * r - half * half)) / half * (1 if large != sweep else -1)
    cx, cy = p[0] + dx - away * dy, p[1] + dy + away * dx
    start, end = math.atan2(p[1] - cy, p[0] - cx), math.atan2(q[1] - cy, q[0] - cx)
    turn = (end - start) % (2 * math.pi) if sweep else -((start - end) % (2 * math.pi))
    steps = max(2, math.ceil(abs(math.degrees(turn)) / STEP))
    return [(cx + r * math.cos(start + turn * n / steps), cy + r * math.sin(start + turn * n / steps))
            for n in range(1, steps)] + [q]


def lines(path):
    """The lines of an SVG path as (points, closed)."""
    found, points = [], []
    at = (0, 0)
    for letter, rest in re.findall(r'([a-zA-Z])([^a-zA-Z]*)', path):
        kind = letter.upper()
        if kind == 'Z':
            found.append((points, True))
            at, points = points[0], []
            continue
        flags = r'[-+]?(?:\d+\.?\d*|\.\d+)'
        numbers = [float(n) for n in re.findall(flags, rest)]
        size = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'A': 7, 'C': 6}[kind]
        assert numbers and len(numbers) % size == 0, (letter, rest)
        for i in range(0, len(numbers), size):
            v = numbers[i:i + size]
            ox, oy = at if letter.islower() else (0, 0)
            if kind == 'M' and not i:
                if points:
                    found.append((points, False))
                at = (ox + v[0], oy + v[1])
                points = [at]
                continue
            if not points:
                points = [at]
            if kind == 'H':
                new = [(ox + v[0], at[1])]
            elif kind == 'V':
                new = [(at[0], oy + v[0])]
            elif kind == 'A':
                new = arc(at, v[0], int(v[3]), int(v[4]), (ox + v[5], oy + v[6]))
            elif kind == 'C':
                a, b, c = [(ox + v[n], oy + v[n + 1]) for n in (0, 2, 4)]
                new = [tuple((1 - t) ** 3 * at[k] + 3 * (1 - t) ** 2 * t * a[k] + 3 * (1 - t) * t * t * b[k] + t ** 3 * c[k]
                             for k in (0, 1)) for t in [n / 6 for n in range(1, 7)]]
            else:
                new = [(ox + v[0], oy + v[1])]
            points += new
            at = new[-1]
    if points:
        found.append((points, False))
    return found


def side(points, closed):
    """The line one unit beside the points, round at the outer corners; an open one goes there and back."""
    clean = [p for n, p in enumerate(points) if not n or math.dist(p, points[n - 1]) > 1e-6]
    if closed and math.dist(clean[0], clean[-1]) < 1e-6:
        clean.pop()
    if not closed:
        clean += clean[-2:0:-1]
    out = []
    count = len(clean)
    for n, p in enumerate(clean):
        a, b = clean[n - 1], clean[(n + 1) % count]
        one, two = math.atan2(p[1] - a[1], p[0] - a[0]), math.atan2(b[1] - p[1], b[0] - p[0])
        turn = (two - one + math.pi) % (2 * math.pi) - math.pi
        if abs(abs(turn) - math.pi) < 1e-6:
            turn = math.pi   # the end of an open line
        if turn > 1e-6:      # an outer corner
            steps = max(1, math.ceil(math.degrees(turn) / (STEP * 1.5)))
            angles = [one + turn * k / steps for k in range(steps + 1)]
            out += [(p[0] + math.sin(w), p[1] - math.cos(w)) for w in angles]
        else:                # an inner one: where the two sides meet
            reach = 1 / math.cos(turn / 2)
            if reach < 3 and min(math.dist(a, p), math.dist(p, b)) > abs(math.tan(turn / 2)):
                w = one + turn / 2
                out.append((p[0] + reach * math.sin(w), p[1] - reach * math.cos(w)))
            else:
                out += [(p[0] + math.sin(one), p[1] - math.cos(one)), p, (p[0] + math.sin(two), p[1] - math.cos(two))]
    return out


def area(points):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1])) / 2


def outlines(path, height=HEIGHT, stroke=STROKE, filled=False):
    """The contours of the strokes, in halves of a stroke: filled ones turn one way, holes the other (none in a filled icon)."""
    found = []
    drawn = lines(path)
    every = [p for points, _closed in drawn for p in points]
    wide, high = [max(p[k] for p in every) - min(p[k] for p in every) for k in (0, 1)]
    scale = min((height - stroke) / max(high, 1), (WIDEST - stroke) / wide) / (stroke / 2)
    for points, closed in drawn:
        points = [(x * scale, y * scale) for x, y in points]
        if closed:
            if area(points) < 0:
                points = points[::-1]
            found.append(side(points, True))
            if not filled:
                found.append(side(points[::-1], True))
        else:
            found.append(side(points, False))
    return found


def glyph(path, upm, gap=GAP, fill=None):
    """(data, advance width, left side bearing, points, contours) of an icon."""
    height, stroke = (fill[0], 2 * fill[1]) if fill else (HEIGHT, STROKE)
    scale = upm / SIZE * stroke / 2
    shapes = outlines(path, height, stroke, bool(fill))
    left = min(x for shape in shapes for x, _y in shape)
    middle = (min(y for shape in shapes for _x, y in shape) + max(y for shape in shapes for _x, y in shape)) / 2
    shapes = [[(round((x - left) * scale), round(CAPS / 2 * upm + (middle - y) * scale)) for x, y in shape] for shape in shapes]
    shapes = [[p for n, p in enumerate(shape) if p != shape[n - 1]] for shape in shapes]
    every = [p for shape in shapes for p in shape]
    xs, ys = [p[0] for p in every], [p[1] for p in every]
    data = struct.pack('>5h', len(shapes), min(xs), min(ys), max(xs), max(ys))
    end = -1
    for shape in shapes:
        end += len(shape)
        data += struct.pack('>H', end)
    data += struct.pack('>H', 0)
    data += bytes([0x41] + [0x01] * (len(every) - 1))  # on the curve; the first: contours may overlap
    for values in (xs, ys):
        data += struct.pack('>%dh' % len(values), *[v - (values[n - 1] if n else 0) for n, v in enumerate(values)])
    data += b'\0' * (-len(data) % 4)
    return data, max(xs) + round(gap / SIZE * upm), 0, len(every), len(shapes)


def characters(table):
    """{character: glyph} of a cmap (its format 4)."""
    found = {}
    for n in range(struct.unpack('>H', table[2:4])[0]):
        platform, _encoding, at = struct.unpack('>HHI', table[4 + 8 * n:12 + 8 * n])
        if platform != 3 or struct.unpack('>H', table[at:at + 2])[0] != 4:
            continue

        def word(p):
            return struct.unpack('>H', table[p:p + 2])[0]
        double = word(at + 6)
        for k in range(0, double, 2):
            last, first = word(at + 14 + k), word(at + 16 + double + k)
            delta, place = word(at + 16 + 2 * double + k), at + 16 + 3 * double + k
            for char in range(first, min(last, 0xFFFE) + 1):
                num = char if not word(place) else word(place + word(place) + 2 * (char - first))
                if num and (num + delta) & 0xFFFF:
                    found[char] = (num + delta) & 0xFFFF
    return found


def charmap(chars):
    """A cmap with format 4 (one segment for each run) and format 12."""
    runs = []
    for char in sorted(chars):
        if runs and char == runs[-1][1] + 1 and chars[char] == runs[-1][2] + char - runs[-1][0]:
            runs[-1][1] = char
        else:
            runs.append([char, char, chars[char]])
    long = b''.join(struct.pack('>III', *run) for run in runs)
    long = struct.pack('>HHIII', 12, 0, 16 + len(long), 0, len(runs)) + long
    small = runs + [[0xFFFF, 0xFFFF, 0]]
    count = len(small)
    power = int(math.log2(count))
    body = struct.pack('>%dH' % count, *[r[1] for r in small]) + b'\0\0' + struct.pack('>%dH' % count, *[r[0] for r in small])
    body += struct.pack('>%dH' % count, *[(r[2] - r[0]) & 0xFFFF for r in small]) + b'\0\0' * count
    short = struct.pack('>7H', 4, 14 + len(body), 0, 2 * count, 2 << power, power, 2 * count - (2 << power)) + body
    short += b'\0' * (-len(short) % 4)
    head = struct.pack('>HHHHIHHIHHI', 0, 3, 0, 3, 28, 3, 1, 28, 3, 10, 28 + len(short))
    return head + short + long


def names(table):
    """The name table with a name of its own, the copyright and the license as they were."""
    count, start = struct.unpack('>HH', table[2:6])
    kept = {}
    for n in range(count):
        platform, encoding, lang, num, size, at = struct.unpack('>6H', table[6 + 12 * n:18 + 12 * n])
        if (platform, encoding, lang) == (3, 1, 0x409) and num in (0, 5, 13, 14):
            kept[num] = table[start + at:start + at + size]
    for num, text in ((1, 'District Nav Medium'), (2, 'Regular'), (3, 'DistrictNav-Medium'), (4, 'District Nav Medium'),
                      (6, 'DistrictNav-Medium')):
        kept[num] = text.encode('utf-16-be')
    records, texts = b'', b''
    for num in sorted(kept):
        records += struct.pack('>6H', 3, 1, 0x409, num, len(kept[num]), len(texts))
        texts += kept[num]
    return struct.pack('>HHH', 0, len(kept), 6 + len(records)) + records + texts


def checksum(data):
    data += b'\0' * (-len(data) % 4)
    return sum(struct.unpack('>%dI' % (len(data) // 4), data)) & 0xFFFFFFFF


EVERY = [shape + (GAP,) for shape in SHAPES] + [('gap', '', GAP)] + [shape + (0,) for shape in BUTTONS]


def build(font):
    tables = {}
    for n in range(struct.unpack('>H', font[4:6])[0]):
        tag, _sum, at, size = struct.unpack('>4sIII', font[12 + 16 * n:28 + 16 * n])
        tables[tag] = bytearray(font[at:at + size])
    head, maxp, hhea = tables[b'head'], tables[b'maxp'], tables[b'hhea']
    upm = struct.unpack('>H', head[18:20])[0]
    count = struct.unpack('>H', maxp[4:6])[0]
    assert struct.unpack('>H', hhea[34:36])[0] == count and struct.unpack('>h', head[50:52])[0] == 0
    places = [2 * p for p in struct.unpack('>%dH' % (count + 1), tables[b'loca'])]
    glyf = tables[b'glyf'][:places[-1]]
    glyf += b'\0' * (-len(glyf) % 4)
    places[-1] = len(glyf)
    chars = characters(bytes(tables[b'cmap']))
    most_points, most_contours = struct.unpack('>HH', maxp[6:10])
    for n, (name, path, gap) in enumerate(EVERY):
        data, width, bearing, points, contours = (glyph(path, upm, gap, FILLED.get(name)) if path
                                                  else (b'', round(GAP / SIZE * upm), 0, 0, 0))
        glyf += data
        places.append(len(glyf))
        tables[b'hmtx'] += struct.pack('>Hh', width, bearing)
        chars[FIRST + n] = count + n
        most_points, most_contours = max(most_points, points), max(most_contours, contours)
    total = count + len(EVERY)
    maxp[4:10] = struct.pack('>HHH', total, most_points, most_contours)
    hhea[34:36] = struct.pack('>H', total)
    head[50:52] = struct.pack('>h', 1)
    head[8:12] = bytes(4)
    tables[b'glyf'], tables[b'loca'] = glyf, struct.pack('>%dI' % len(places), *places)
    tables[b'cmap'], tables[b'name'] = charmap(chars), names(bytes(tables[b'name']))
    tables[b'post'] = struct.pack('>I', 0x30000) + bytes(tables[b'post'][4:32])  # without glyph names
    power = int(math.log2(len(tables)))
    out = font[:4] + struct.pack('>4H', len(tables), 16 << power, power, 16 * (len(tables) - (1 << power)))
    at = 12 + 16 * len(tables)
    body = b''
    for tag in sorted(tables):
        data = bytes(tables[tag])
        out += struct.pack('>4sIII', tag, checksum(data), at + len(body), len(data))
        if tag == b'head':
            fix = at + len(body) + 8
        body += data + b'\0' * (-len(data) % 4)
    out = bytearray(out + body)
    out[fix:fix + 4] = struct.pack('>I', (0xB1B0AFBA - checksum(bytes(out))) & 0xFFFFFFFF)
    return bytes(out)


if __name__ == '__main__':
    with open(sys.argv[1], 'rb') as source:
        made = build(source.read())
    with open(sys.argv[2], 'wb') as target:
        target.write(made)
    print(', '.join('%X %s' % (FIRST + n, name) for n, (name, _path, _gap) in enumerate(EVERY)))
