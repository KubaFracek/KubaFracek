"""Pixel-art avatar v2: Waggle's bee in a Santa hat, winter night with aurora (64x64 cells -> 512 px).
Shapes are rasterized on the pixel grid with banded shading and a 2x2 ordered dither between bands."""
import math, random, sys
import numpy as np
from PIL import Image

N, SC = 64, 8
H = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
img = np.zeros((N, N, 3), np.uint8)
BAYER = [[0, 2], [3, 1]]
def put(x, y, c):
    if 0 <= x < N and 0 <= y < N: img[y, x] = H(c)
def ramp(x, y, t, cols):
    """t in [0,1] -> one of cols, dithered between neighbours."""
    t = min(max(t, 0), .9999) * (len(cols) - 1)
    i = int(t); f = t - i
    if i + 1 < len(cols) and f > (BAYER[y % 2][x % 2] + .5) / 4: i += 1
    return cols[i]

# ---------------- sky: vertical gradient, dithered
SKY = ["#0a1430", "#0c1932", "#0f2040", "#12274a", "#163152", "#1b3d60"]
for y in range(N):
    for x in range(N):
        put(x, y, ramp(x, y, y / 52, SKY))
# aurora curtains with rays
for x in range(N):
    base = 17 + math.sin(x / 9 + .4) * 5 + math.sin(x / 3.7) * 1.5
    ray = .55 + .45 * (math.sin(x * .9) * .5 + .5) ** 2
    for y in range(0, int(base) + 2):
        d = base - y                      # distance above the bright lower edge
        if d < 0: continue
        a = ray * math.exp(-d / 6.5)
        if a < .12: continue
        cols = ["#1d4d6a", "#237a7d", "#2fb29a", "#5fe6c2"]
        c = cols[min(3, int(a * 4))]
        put(x, y, c)
    # a second, bluer ribbon higher up
    b2 = 8 + math.sin(x / 7 + 2) * 3
    for y in range(int(b2) - 3, int(b2) + 1):
        if 0 <= y and (x + y) % 2 == 0 and math.sin(x * .6) > -.3: put(x, y, "#3f74b8")
# stars and a moon
random.seed(5)
for _ in range(40):
    x, y = random.randrange(N), random.randrange(0, 40)
    put(x, y, random.choice(["#5690ad", "#a9d9ff", "#f7fdff", "#739eb6"]))
for (x, y) in [(26, 5), (55, 14), (58, 31), (5, 30)]:
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): put(x + dx, y + dy, "#f7fdff")
for y in range(5, 15):
    for x in range(9, 19):
        d1 = (x + .5 - 14) ** 2 + (y + .5 - 10) ** 2
        d2 = (x + .5 - 16.5) ** 2 + (y + .5 - 8.5) ** 2
        if d1 <= 16 and d2 > 13: put(x, y, "#fff1c9" if d1 < 9 else "#f3d98e")

# ---------------- snowy hills, pines
def pine(cx, g, h, dark="#1f4f6e", light="#2c6285"):
    for i in range(h):
        w = 1 + (i * 2) // 3 + (1 if i % 3 == 2 else 0)
        y = g - h + i
        for k in range(-(w // 2), w // 2 + 1):
            put(cx + k, y, "#d5eaf7" if i % 3 == 0 and k < w // 2 else (light if k < 0 else dark))
    put(cx, g, "#30505f"); put(cx, g + 1, "#30505f")
for x in range(N):
    top = round(50 - 3 * math.sin((x + 10) / 10))
    for y in range(top, N): put(x, y, ramp(x, y, (y - top) / 12, ["#7fb0cf", "#5d8fb3"]))
pine(4, 50, 11); pine(11, 49, 8); pine(57, 48, 12); pine(62, 50, 8)
for x in range(N):
    top = round(55 - 2.5 * math.sin((x + 3) / 8))
    for y in range(top, N): put(x, y, ramp(x, y, (y - top) / 9, ["#ffffff", "#eef7fd", "#d5eaf7"]))
    if x % 6 == 2: put(x, top + 3, "#c3dcec")

# ---------------- the bee
OUT = "#140b22"
cx, cy, rx, ry = 31.0, 36.0, 16.5, 12.5
def body(x, y): return ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2
YEL = ["#fff3b0", "#ffe066", "#ffc81e", "#f0a818", "#c97a0c", "#8a4a10"]
STR = ["#4a3a6a", "#33264f", "#251838", "#1a0f2a"]
layer = {}

# soft shadow on the snow
for y in range(52, 58):
    for x in range(14, 50):
        if ((x + .5 - 32) / 15) ** 2 + ((y + .5 - 55) / 2.2) ** 2 <= 1 and (x + y) % 2 == 0:
            layer[(x, y)] = "#b6d3e6"
# wings (behind the body)
def wing(ex, ey, rx_, ry_, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    for y in range(N):
        for x in range(N):
            dx, dy = x + .5 - ex, y + .5 - ey
            u, v = dx * ca + dy * sa, -dx * sa + dy * ca
            q = (u / rx_) ** 2 + (v / ry_) ** 2
            if q <= 1:
                if q > .72: c = "#5f9fc8"
                elif (u + v) % 5 < 1 and q > .2: c = "#b9e3f5"
                else: c = ramp(x, y, (v / ry_ + 1) / 2, ["#ffffff", "#eaf8ff", "#d2effc"])
                layer[(x, y)] = c
wing(22, 21, 6.5, 9, -.45)
wing(31, 20, 6, 8.5, .25)
# body
for y in range(N):
    for x in range(N):
        q = body(x, y)
        if q > 1: continue
        if q > .86: layer[(x, y)] = OUT; continue
        # light from the upper left (aurora), snow bounce from below
        nx, ny = (x + .5 - cx) / rx, (y + .5 - cy) / ry
        light = .5 + .55 * ny + .25 * nx - .15 * (1 - q)
        u = x - (cx - rx)
        stripe = 7 <= u < 11 or 15 <= u < 19
        c = ramp(x, y, light, STR if stripe else YEL)
        if ny > .55 and q > .6 and (x + y) % 2 == 0 and not stripe: c = "#bfe6f7"   # icy rim from the snow
        layer[(x, y)] = c
# specular highlight
for (x, y) in [(22, 27), (23, 27), (24, 27), (22, 28), (21, 28)]: layer[(x, y)] = "#ffffff"
# stinger
for i, x in enumerate(range(int(cx - rx) - 3, int(cx - rx) + 1)):
    layer[(x, int(cy) + (1 if i < 2 else 0))] = OUT
layer[(int(cx - rx) - 2, int(cy))] = "#3a2a58"
# face on the right side
ex, ey = 40, 33
for dx in range(-2, 3):
    for dy in range(-3, 3):
        if abs(dx) == 2 and dy in (-3, 2): continue
        layer[(ex + dx, ey + dy)] = OUT if abs(dx) == 2 or dy in (-3, 2) else "#ffffff"
for dx in range(-1, 2):
    for dy in range(-1, 2):
        layer[(ex + dx, ey + dy)] = OUT
layer[(ex - 1, ey - 2)] = "#ffffff"; layer[(ex, ey - 2)] = "#ffffff"
layer[(ex - 1, ey - 1)] = "#ffffff"; layer[(ex + 1, ey + 1)] = "#3a2a58"
for dx in range(4): layer[(ex + 1 + dx, ey + 4)] = "#ff8fb1"
for dx in range(3): layer[(ex + 2 + dx, ey + 5)] = "#ff6f9a"
for (dx, dy) in ((-2, 5), (-1, 6), (0, 6), (1, 5)): layer[(ex + dx, ey + dy)] = OUT
# legs
for lx in (24, 30, 36):
    layer[(lx, 48)] = OUT; layer[(lx + 1, 49)] = OUT; layer[(lx + 2, 49)] = OUT
# antennae
for i in range(5):
    layer[(43 + i, 24 - i)] = OUT
for (x, y) in [(48, 18), (49, 18), (48, 19), (49, 19), (47, 18)]: layer[(x, y)] = "#ffc81e"
layer[(48, 18)] = "#fff3b0"
# santa hat, tilted over the head, fur trim and a fluffy pompom
hat_tip = (49, 13)
base_l, base_r = (31, 26), (47, 24)
def in_tri(p, a, b, c):
    def s(p1, p2, p3): return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
    d1, d2, d3 = s(p, a, b), s(p, b, c), s(p, c, a)
    return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))
RED = ["#ff8a9c", "#fa5870", "#e23d5c", "#c22c4c", "#8e1d3a"]
for y in range(6, 30):
    for x in range(26, 56):
        p = (x + .5, y + .5)
        if in_tri(p, hat_tip, base_l, base_r):
            # shading across the cone: lit on the left
            t = (x - 32) / 18 + (y - 12) / 40
            layer[(x, y)] = ramp(x, y, t, RED)
# outline the cone
cone = {k for k, v in layer.items() if v in RED}
for (x, y) in list(cone):
    for dx, dy in ((1, 0), (-1, 0), (0, -1)):
        if (x + dx, y + dy) not in cone and (x + dx, y + dy) not in layer or (x + dx, y + dy) in layer and layer[(x + dx, y + dy)] not in RED and dy == -1:
            if (x + dx, y + dy) not in cone: layer[(x + dx, y + dy)] = "#5a1028" if layer.get((x + dx, y + dy)) not in ("#ffffff",) else layer[(x + dx, y + dy)]
# fur trim (a thick tilted band)
for i in range(-1, 19):
    bx = 30 + i; by = 26 - round(i * 2 / 17)
    for k in range(4):
        c = "#ffffff" if k < 2 else "#dbeef7"
        if (i + k) % 5 == 0: c = "#c8e2f0"
        layer[(bx, by + k - 1)] = c
    layer[(bx, by + 3)] = "#9cc7de" if i % 2 else "#dbeef7"
# pompom
for y in range(6, 17):
    for x in range(47, 59):
        d = math.hypot(x + .5 - 51, y + .5 - 12)
        if d <= 4.3 + (.6 if (x * 7 + y * 3) % 4 == 0 else 0):
            layer[(x, y)] = ramp(x, y, (d / 4.6) * .6 + (y - 7) / 20, ["#ffffff", "#eef7fd", "#cfe4f1", "#9cc7de"])
# a little snow resting on the hat
for (x, y) in [(41, 18), (42, 18), (43, 17), (38, 20), (39, 20)]: layer[(x, y)] = "#ffffff"

for (x, y), c in layer.items(): put(x, y, c)

# falling snow in front
for _ in range(22):
    x, y = random.randrange(N), random.randrange(0, 50)
    if (x, y) in layer: continue
    put(x, y, "#ffffff")
    if random.random() < .3: put(x + 1, y, "#d7f6ff")

Image.fromarray(img).resize((N * SC, N * SC), Image.NEAREST).save(sys.argv[1])
print("ok")
