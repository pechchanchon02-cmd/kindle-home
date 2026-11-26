# Pech's schnauzer in several poses (our own drawings), solid greys for the Kindle.
# Palette: # black outline/features, d dark coat, x coat, l light fur, o white.
import json
from PIL import Image, ImageDraw

INK = {'#': 1, 'd': .82, 'x': .62, 'l': .2, 'o': 0, '.': 0}


class Grid:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [[' '] * w for _ in range(h)]

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = c

    def both(self, x, y, c):  # mirrored left/right
        self.put(x, y, c); self.put(self.w - 1 - x, y, c)

    def fill(self, test, c):
        for y in range(self.h):
            for x in range(self.w):
                if test(x + .5, y + .5):
                    self.put(x, y, c)

    def ell(self, cx, cy, rx, ry, c, cond=lambda x, y: True):
        self.fill(lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and cond(x, y), c)

    def box(self, x0, y0, x1, y1, c, r=0):
        def t(x, y):
            if not (x0 <= x <= x1 and y0 <= y <= y1): return False
            if r == 0: return True
            cx = min(max(x, x0 + r), x1 - r); cy = min(max(y, y0 + r), y1 - r)
            return (x - cx) ** 2 + (y - cy) ** 2 <= r * r
        self.fill(t, c)

    def tri(self, a, b, c, col):
        def s(p, q, r): return (p[0]-r[0])*(q[1]-r[1]) - (q[0]-r[0])*(p[1]-r[1])
        def t(x, y):
            d1, d2, d3 = s((x, y), a, b), s((x, y), b, c), s((x, y), c, a)
            return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))
        self.fill(t, col)

    def outline(self):
        solid = [[c != ' ' for c in row] for row in self.g]
        for y in range(self.h):
            for x in range(self.w):
                if not solid[y][x] and any(0 <= x+a < self.w and 0 <= y+b < self.h and solid[y+b][x+a]
                                           for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    self.g[y][x] = '#'

    def rows(self):
        r = [''.join(row).replace(' ', '.') for row in self.g]
        while r and set(r[0]) == {'.'}: r.pop(0)
        while r and set(r[-1]) == {'.'}: r.pop()
        return r


def face(G, cx, top, s=1.0, closed=False):
    """Schnauzer face features centred on cx; head box drawn by caller."""
    # brows
    for dy, a, b in ((0, 2, 4), (1, 1, 4), (2, 1, 2)):
        for d in range(a, b + 1):
            G.put(cx - d - 1, top + dy, 'o'); G.put(cx + d, top + dy, 'o')
    # eyes
    if closed:
        for d in (2, 3): G.put(cx - d - 1, top + 4, '#'); G.put(cx + d, top + 4, '#')
    else:
        for d in (2, 3):
            for dy in (3, 4): G.put(cx - d - 1, top + dy, '#'); G.put(cx + d, top + dy, '#')
        G.put(cx - 4, top + 3, 'o'); G.put(cx + 2, top + 3, 'o')


# ---------------- A: sitting, front view (current) ----------------
def sitting():
    G = Grid(22, 34)
    G.fill(lambda x, y: 14 <= y <= 32 and abs(x - 11) <= 5.5 + min(1, (y - 14) / 11) * 4.5, 'x')
    G.box(4, 3, 18, 15, 'x', r=4)
    G.tri((0.5, 4.5), (6, 1.5), (6.5, 8), '#'); G.tri((21.5, 4.5), (16, 1.5), (15.5, 8), '#')
    G.ell(11, 19.5, 3.2, 3.6, 'l')
    for y in range(21, 31):
        for x in range(7, 10): G.both(x, y, 'l')
    for y in range(22, 31): G.put(10, y, 'x'); G.put(11, y, 'x')
    for y in range(30, 33):
        for x in range(6, 10): G.both(x, y, 'o')
    G.both(7, 32, '#')
    for y, x in ((24, 4), (25, 4), (26, 4), (27, 5), (28, 5), (29, 5)): G.both(x, y, '#')
    G.ell(11, 13.2, 4.7, 4.4, 'o', lambda x, y: y >= 10)
    for y, a, b in ((5, 7, 9), (6, 5, 9), (7, 5, 7)):
        for x in range(a, b + 1): G.both(x, y, 'o')
    for x, y in ((7, 8), (8, 8), (7, 9), (8, 9)): G.both(x, y, '#')
    G.put(7, 8, 'o'); G.put(13, 8, 'o')
    for x in range(9, 13): G.put(x, 10, '#')
    for x in range(10, 12): G.put(x, 11, '#')
    G.put(10, 10, 'o'); G.put(9, 13, '#'); G.put(12, 13, '#')
    G.outline(); return G.rows()


# ---------------- B: big happy face ----------------
def portrait():
    G = Grid(30, 30)
    G.box(4, 6, 25, 23, 'x', r=5)
    G.tri((1, 4), (9.5, 4), (4.5, 13), 'd'); G.tri((29, 4), (20.5, 4), (25.5, 13), 'd')
    G.ell(15, 21, 8.8, 7, 'o', lambda x, y: y >= 15)               # beard
    for y, a, b in ((9, 8, 12), (10, 6, 13), (11, 6, 9)):            # brows
        for x in range(a, b + 1): G.both(x, y, 'o')
    for x, y in ((9, 12), (10, 12), (11, 12), (9, 13), (10, 13), (11, 13)): G.both(x, y, '#')
    G.put(9, 12, 'o'); G.put(18, 12, 'o')
    for x in range(12, 18): G.put(x, 16, '#')                         # nose
    for x in range(13, 17): G.put(x, 17, '#')
    G.put(13, 16, 'o')
    for x, y in ((14, 18), (15, 18), (13, 19), (16, 19)): G.put(x, y, '#')
    for x in range(12, 18): G.put(x, 22, '#')                         # smile
    for x, y in ((14, 23), (15, 23), (14, 24), (15, 24)): G.put(x, y, 'l')  # tongue
    for x, y in ((13, 23), (16, 23), (13, 24), (16, 24), (14, 25), (15, 25)): G.put(x, y, '#')
    G.outline(); return G.rows()


# ---------------- C: lying down, side view, looking at you ----------------
def lying():
    G = Grid(40, 22)
    G.box(8, 9, 30, 19, 'x', r=4)                                     # body
    G.box(3, 12, 10, 16, 'd', r=2)                                    # tail end / rump
    G.tri((6, 12), (3, 6), (7, 11), 'd')                              # docked tail up
    G.box(26, 16, 38, 19, 'l', r=1)                                   # front paws stretched
    G.box(10, 16, 17, 19, 'l', r=1)                                   # back paw
    G.box(23, 1, 36, 13, 'x', r=3)                                    # head, facing viewer
    G.tri((21, 3), (26, 0), (27, 6), 'd'); G.tri((38, 3), (33, 0), (32, 6), 'd')
    G.ell(29.5, 12, 5.5, 4.5, 'o', lambda x, y: y >= 8)               # beard
    for y, a, b in ((4, 25, 28), (5, 24, 28)): [G.put(x, y, 'o') for x in range(a, b + 1)]
    for y, a, b in ((4, 31, 34), (5, 31, 35)): [G.put(x, y, 'o') for x in range(a, b + 1)]
    for x, y in ((26, 6), (27, 6), (26, 7), (27, 7), (32, 6), (33, 6), (32, 7), (33, 7)): G.put(x, y, '#')
    G.put(26, 6, 'o'); G.put(32, 6, 'o')
    for x in range(28, 32): G.put(x, 9, '#')
    for x in range(29, 31): G.put(x, 10, '#')
    G.put(28, 9, 'o')
    for x in (30, 34): G.put(x, 19, '#')                              # toe lines
    G.outline(); return G.rows()


# ---------------- D: trotting, side view, tail up ----------------
def trotting():
    G = Grid(34, 26)
    G.box(4, 10, 21, 17, 'x', r=3)                                    # body
    G.tri((5, 11), (3, 2), (6.5, 3), 'x')                             # docked tail up
    for x0, lean in ((5, -1), (8, 1), (16, -1), (19, 1)):             # four legs, mid-trot
        G.fill(lambda x, y, x0=x0, lean=lean: 16 <= y <= 24 and x0 + lean * (y - 16) * .25 <= x <= x0 + 2.2 + lean * (y - 16) * .25, 'x')
    G.fill(lambda x, y: 20 <= y <= 24 and (G.g[int(y)][int(x)] == 'x'), 'l')  # light leg furnishings
    G.fill(lambda x, y: 4 <= y <= 13 and 17 <= x <= 23 and x - 17 >= (13 - y) * .35, 'x')  # neck
    G.box(19, 2, 28, 10, 'x', r=2)                                    # head
    G.box(25, 5, 33, 9, 'x', r=1)                                     # long muzzle
    G.tri((20, 3), (22, 0), (24, 6), 'd')                             # folded ear
    G.fill(lambda x, y: 24 <= x <= 33 and 9 <= y <= 14 and x - 24 >= (y - 9) * 1.1, 'o')  # beard
    for x in range(23, 28): G.put(x, 4, 'o')                          # brow
    G.put(25, 5, '#'); G.put(26, 5, '#')                              # eye
    G.put(33, 5, '#'); G.put(33, 6, '#'); G.put(32, 5, '#')           # nose
    G.fill(lambda x, y: 17 <= x <= 21 and 11 <= y <= 16, 'l')         # chest
    G.outline(); return G.rows()


# ---------------- E: sleeping, curled up ----------------
def sleeping():
    G = Grid(34, 24)
    G.ell(17, 16, 15, 7.5, 'x')                                       # curled body
    G.ell(10, 17, 6, 4.5, 'd')                                        # haunch
    G.box(19, 8, 31, 19, 'x', r=3)                                    # head resting
    G.tri((19, 10), (22, 6), (24, 12), 'd')                           # ear
    G.ell(27, 18, 5.5, 3.6, 'o', lambda x, y: y >= 14.5)              # beard on paws
    for x in range(22, 28): G.put(x, 12, 'o')                         # brow
    for x in (23, 24, 25): G.put(x, 14, '#')                          # closed eye
    G.put(31, 14, '#'); G.put(31, 15, '#'); G.put(30, 14, '#')        # nose
    G.box(12, 19, 22, 22, 'l', r=1)                                   # paws
    G.outline()
    for zx, zy, s in ((24, 2, 3), (29, 0, 2)):                        # little "z z" above the head
        for i in range(s): G.put(zx + i, zy, '#'); G.put(zx + i, zy + s - 1, '#')
        for i in range(1, s - 1): G.put(zx + s - 1 - i, zy + i, '#')
    return G.rows()


DOGS = {'A  Sitting': sitting(), 'B  Happy face': portrait(), 'C  Lying down': lying(),
        'D  Trotting': trotting(), 'E  Sleeping': sleeping()}

if __name__ == '__main__':
    S = 8
    sheet = Image.new('L', (5 * 44 * S // 1 // 1 // 1 if False else 1800, 420), 255)
    d = ImageDraw.Draw(sheet)
    x0 = 20
    for name, rows in DOGS.items():
        h, w = len(rows), max(len(r) for r in rows)
        im = Image.new('L', (w, h), 255)
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                im.putpixel((x, y), round(255 * (1 - INK[c])))
        im = im.resize((w * S, h * S), Image.NEAREST)
        sheet.paste(im, (x0, 330 - h * S))
        d.text((x0, 360), name, fill=0)
        x0 += w * S + 50
    sheet.save(r'C:\Users\USER\Desktop\claude\kindle-home\art\dog-options.png')
    json.dump(DOGS, open(r'C:\Users\USER\Desktop\claude\kindle-home\art\dogs.json', 'w'))
    print('ok', {k: (len(v[0]), len(v)) for k, v in DOGS.items()})
