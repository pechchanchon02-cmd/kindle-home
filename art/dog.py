# Design the schnauzer face as a pixel grid, preview it, and print JS sprite rows.
from PIL import Image
W, H = 28, 28
g = [[' '] * W for _ in range(H)]
def put(x, y, c):
    if 0 <= x < W and 0 <= y < H: g[y][x] = c
def fill(test, c):
    for y in range(H):
        for x in range(W):
            if test(x + .5, y + .5): put(x, y, c)
def tri(a, b, c):
    def s(p, q, r): return (p[0]-r[0])*(q[1]-r[1]) - (q[0]-r[0])*(p[1]-r[1])
    return lambda x, y: (lambda d1, d2, d3: not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)))(s((x,y),a,b), s((x,y),b,c), s((x,y),c,a))
mir = lambda pts: [(28 - x, y) for x, y in pts]
def both(x, y, c): put(x, y, c); put(27 - x, y, c)
# head: dark salt-and-pepper box
def head(x, y):
    if not (4 <= x <= 24 and 6 <= y <= 22): return False
    cx = min(max(x, 9), 19); cy = min(y, 10)
    return y >= 10 or (x - cx) ** 2 + (y - cy) ** 2 <= 20
fill(head, 'x')
# small folded ears (black)
earL = [(2, 2.5), (9.5, 5.5), (4.5, 11.5)]
fill(tri(*earL), '#'); fill(tri(*mir(earL)), '#')
# white beard / mustache
fill(lambda x, y: ((x - 14) / 9.4) ** 2 + ((y - 20) / 6.2) ** 2 <= 1 and y >= 15, 'o')
# bushy white brows
for y, a, b in [(8, 8, 11), (9, 6, 12), (10, 5, 11)]:
    for x in range(a, b + 1): both(x, y, 'o')
# eyes: white rim, black pupil, shine
for x in range(7, 11):
    for y in (11, 12, 13): both(x, y, 'o')
for x, y in ((8, 11), (9, 11), (8, 12), (9, 12)): put(x, y, '#'); put(x + 10, y, '#')
put(8, 11, 'o'); put(18, 11, 'o')
# nose with shine
for x in range(11, 17): put(x, 15, '#')
for x in range(12, 16): put(x, 16, '#')
put(12, 15, 'o')
# mustache parting
put(13, 17, '#'); put(14, 17, '#'); put(12, 18, '#'); put(15, 18, '#')
# happy mouth + little tongue
for x in range(12, 16): put(x, 21, '#')
for x, y in ((13, 22), (14, 22), (13, 23), (14, 23)): put(x, y, '+')
put(12, 22, '#'); put(15, 22, '#'); put(12, 23, '#'); put(15, 23, '#'); put(13, 24, '#'); put(14, 24, '#')
# outline around everything
solid = [[c != ' ' for c in row] for row in g]
for y in range(H):
    for x in range(W):
        if not solid[y][x] and any(0 <= x+a < W and 0 <= y+b < H and solid[y+b][x+a] for a, b in ((1,0),(-1,0),(0,1),(0,-1))):
            g[y][x] = '#'
rows = [''.join(r).replace(' ', '.') for r in g]
print('\n'.join(rows))
# preview with the same Bayer dither, 8x
B = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
ink = {'#': 1, 'x': .6, '+': .45, 'o': 0, '.': 0}
im = Image.new('L', (W, H), 255)
for y, r in enumerate(rows):
    for x, c in enumerate(r):
        im.putpixel((x, y), 0 if ink[c] > (B[y & 3][x & 3] + .5) / 16 else 255)
im.resize((W * 8, H * 8), Image.NEAREST).save(r'C:\Users\USER\Desktop\claude\kindle-home\art\dog-preview.png')
open(r'C:\Users\USER\Desktop\claude\kindle-home\art\dog-rows.json', 'w').write(__import__('json').dumps(rows))
