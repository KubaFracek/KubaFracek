"""Pixel-art avatar: Waggle's bee in a Santa hat on a winter night sky (48x48 cells -> 480 px)."""
import math, random, sys
import numpy as np
from PIL import Image

N, SC = 48, 10
hexrgb = lambda c: np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], np.uint8)
img = np.zeros((N, N, 3), np.uint8)
def px(x, y, c):
    if 0 <= x < N and 0 <= y < N: img[y, x] = hexrgb(c)

# sky bands
bands = [(0, "#0c1932"), (14, "#0f2040"), (24, "#12274a"), (32, "#183857"), (38, "#1f4a6e")]
for i, (y0, c) in enumerate(bands):
    y1 = bands[i + 1][0] if i + 1 < len(bands) else N
    img[y0:y1] = hexrgb(c)
    if i + 1 < len(bands):
        for x in range(0, N, 2): px(x + (x // 2) % 2, y1 - 1, bands[i + 1][1])
# aurora ribbon
for x in range(N):
    c = 11 + math.sin(x / 7 + .6) * 4 + math.sin(x / 3.1) * 1.2
    for y in range(int(c) - 4, int(c) + 2):
        d = y - c
        col = "#2f8f86" if d < -2.5 else "#4fd1b0" if d < 0 else "#2a7f9a"
        if d > -2.5 or (x + 2 * y) % 4 == 0: px(x, y, col)
# stars
random.seed(3)
for _ in range(26):
    x, y = random.randrange(N), random.randrange(0, 30)
    px(x, y, random.choice(["#a9d9ff", "#f7fdff", "#5690ad"]))
for x, y in [(6, 5), (40, 7), (43, 22)]:
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): px(x + dx, y + dy, "#f7fdff")
# snowy ground with a small hill
for x in range(N):
    top = round(41 - 2.2 * math.sin((x + 6) / 9))
    for y in range(top, N): px(x, y, "#f3fbff" if y > top else "#ffffff")
    if x % 5 == 0: px(x, top + 2, "#d5eaf7")
# two tiny pines
def pine(x, g, h):
    for i in range(h):
        w = 1 + (i * 2) // 3
        for k in range(-(w // 2), w // 2 + 1): px(x + k, g - h + i, "#245e7c" if i % 3 else "#d5eaf7")
    px(x, g, "#305b69")
pine(5, 40, 8); pine(41, 41, 7)

# ---- the bee: shapes rasterized on the pixel grid (no antialiasing)
K = "#1e1130"
cx, cy = 23, 27          # body centre
def inside_ell(x, y, ex, ey, rx, ry): return ((x + .5 - ex) / rx) ** 2 + ((y + .5 - ey) / ry) ** 2 <= 1
layer = {}
# wings (behind body), icy
for y in range(N):
    for x in range(N):
        for (ex, ey, rx, ry) in ((19, 16.5, 5.5, 6.5), (27.5, 16, 5, 6)):
            if inside_ell(x, y, ex, ey, rx, ry):
                edge = not inside_ell(x, y, ex, ey, rx - 1.1, ry - 1.1)
                layer[(x, y)] = "#8bd1ef" if edge else ("#f7fdff" if (x + y) % 3 else "#d7f6ff")
# body
for y in range(N):
    for x in range(N):
        if inside_ell(x, y, cx, cy, 12.5, 9):
            edge = not inside_ell(x, y, cx, cy, 11.4, 7.9)
            if edge: layer[(x, y)] = K; continue
            band = (x - (cx - 12)) // 4
            c = "#ffc81e"
            if x < cx + 4 and band in (1, 3): c = K
            if y > cy + 4 and c != K: c = "#d98a00"
            if y < cy - 5 and c != K: c = "#ffe27a"
            layer[(x, y)] = c
# stinger
for i, x in enumerate(range(cx - 15, cx - 12)):
    layer[(x, cy)] = K
layer[(cx - 15, cy)] = K
# eye, cheek, smile on the right (head side)
ex, ey = cx + 6, cy - 2
for dx in range(-1, 2):
    for dy in range(-2, 2):
        layer[(ex + dx, ey + dy)] = "#ffffff"
for dx, dy in ((0, -1), (0, 0), (1, -1), (1, 0)): layer[(ex + dx, ey + dy)] = K
layer[(ex + 1, ey - 2)] = "#ffffff"
for dx in range(3): layer[(ex + 1 + dx, ey + 3)] = "#ff8fb1"
layer[(ex - 1, ey + 4)] = K; layer[(ex, ey + 5)] = K; layer[(ex + 1, ey + 5)] = K; layer[(ex + 2, ey + 4)] = K
# little legs
for lx in (cx - 5, cx, cx + 5):
    layer[(lx, cy + 9)] = K; layer[(lx + 1, cy + 10)] = K
# antennae
for i in range(4):
    layer[(cx + 5 + i, cy - 9 - i)] = K
layer[(cx + 9, cy - 13)] = "#ffc81e"; layer[(cx + 10, cy - 13)] = "#ffc81e"; layer[(cx + 9, cy - 14)] = "#ffc81e"
# santa hat over the head (tilted), with pompom
hat = [
    "........WW",
    ".......WWW",
    "......RRK.",
    ".....RRRK.",
    "....RRrRK.",
    "...RRRrrRK",
    "..RRRRrrRK",
    ".RRRRRrrrK",
    "wwwwwwwwww",
    "wWWWWWWWWw",
]
hm = {"R": "#c22c4c", "r": "#fa5870", "K": K, "w": "#fff8ed", "W": "#e8f6fb"}
hx, hy = cx + 1, cy - 17
for r, row in enumerate(hat):
    for c, ch in enumerate(row):
        if ch in hm: layer[(hx + c, hy + r)] = hm[ch]
for (x, y), c in layer.items(): px(x, y, c)
# falling snow over everything
for _ in range(14):
    x, y = random.randrange(N), random.randrange(0, 38)
    if (x, y) not in layer: px(x, y, "#f7fdff")

im = Image.fromarray(img).resize((N * SC, N * SC), Image.NEAREST)
im.save(sys.argv[1])
print("ok", im.size)
