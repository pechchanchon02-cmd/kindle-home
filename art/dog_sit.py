# Pech's schnauzer, sitting, front view. Our own drawing (style reference only).
import json
from PIL import Image
W, H = 22, 34
g = [[' '] * W for _ in range(H)]
def put(x, y, c):
    if 0 <= x < W and 0 <= y < H: g[y][x] = c
def both(x, y, c): put(x, y, c); put(W - 1 - x, y, c)
def fill(test, c):
    for y in range(H):
        for x in range(W):
            if test(x + .5, y + .5): put(x, y, c)
def tri(a, b, c):
    def s(p, q, r): return (p[0]-r[0])*(q[1]-r[1]) - (q[0]-r[0])*(p[1]-r[1])
    return lambda x, y: (lambda d1, d2, d3: not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)))(s((x,y),a,b), s((x,y),b,c), s((x,y),c,a))
mir = lambda pts: [(W - x, y) for x, y in pts]

# body: widens from shoulders to haunches
def body(x, y):
    if y < 14 or y > 32: return False
    t = min(1, (y - 14) / 11)
    half = 5.5 + t * 4.5
    return abs(x - 11) <= half
fill(body, 'x')
# head: rounded box
def head(x, y):
    if not (4 <= x <= 18 and 3 <= y <= 15): return False
    cx = min(max(x, 8), 14); cy = min(y, 7)
    return y >= 7 or (x - cx) ** 2 + (y - cy) ** 2 <= 16
fill(head, 'x')
# folded ears sticking out at the corners
ear = [(0.5, 4.5), (6, 1.5), (6.5, 8)]
fill(tri(*ear), '#'); fill(tri(*mir(ear)), '#')
# chest bib + front legs (light), paws (white)
fill(lambda x, y: ((x - 11) / 3.2) ** 2 + ((y - 19.5) / 3.6) ** 2 <= 1, 'l')
for y in range(21, 31):
    for x in range(7, 10): both(x, y, 'l')
for y in range(22, 31): put(10, y, 'x'); put(11, y, 'x')
for y in range(30, 33):
    for x in range(6, 10): both(x, y, 'o')
both(7, 32, '#')
# haunch lines
for y, x in ((24, 4), (25, 4), (26, 4), (27, 5), (28, 5), (29, 5)): both(x, y, '#')
# beard / muzzle (white), with dark cheeks either side
fill(lambda x, y: ((x - 11) / 4.7) ** 2 + ((y - 13.2) / 4.4) ** 2 <= 1 and y >= 10, 'o')
# bushy brows slanting outwards
for y, a, b in ((5, 7, 9), (6, 5, 9), (7, 5, 7)):
    for x in range(a, b + 1): both(x, y, 'o')
# eyes + shine
for x, y in ((7, 8), (8, 8), (7, 9), (8, 9)): both(x, y, '#')
put(7, 8, 'o'); put(13, 8, 'o')
# nose + shine
for x in range(9, 13): put(x, 10, '#')
for x in range(10, 12): put(x, 11, '#')
put(10, 10, 'o')
# mustache parting
put(9, 13, '#'); put(12, 13, '#')
# outline
solid = [[c != ' ' for c in row] for row in g]
for y in range(H):
    for x in range(W):
        if not solid[y][x] and any(0 <= x+a < W and 0 <= y+b < H and solid[y+b][x+a] for a, b in ((1,0),(-1,0),(0,1),(0,-1))):
            g[y][x] = '#'
rows = [''.join(r).replace(' ', '.') for r in g]
while rows and set(rows[-1]) == {'.'}: rows.pop()
print('\n'.join(rows))
B = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
ink = {'#': 1, 'x': .62, 'l': .18, 'o': 0, '.': 0}
im = Image.new('L', (W, len(rows)), 255)
for y, r in enumerate(rows):
    for x, c in enumerate(r):
        im.putpixel((x, y), round(255 * (1 - ink[c])))
im.resize((W * 8, len(rows) * 8), Image.NEAREST).save(r'C:\Users\USER\Desktop\claude\kindle-home\art\dog-sit-preview.png')
json.dump(rows, open(r'C:\Users\USER\Desktop\claude\kindle-home\art\dog-sit-rows.json', 'w'))
