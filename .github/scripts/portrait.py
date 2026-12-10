"""Flat pixel-art portrait (32x32): few colours, bold dark outline, built from shapes traced
off the photo's low-res map, with hand-placed features."""
import math, sys
import numpy as np
from PIL import Image

N, SC = 32, 16
P = {
    ".": "#ffc81e",   # background (Waggle honey)
    "K": "#1b1020",   # outline
    "H": "#3d2418",   # hair dark
    "h": "#5c3622",   # hair mid
    "L": "#83532f",   # hair light
    "S": "#f3c7a3",   # skin
    "s": "#d99878",   # skin shadow
    "w": "#eef4f6",   # eye white
    "i": "#4f6f82",   # iris (blue-grey)
    "m": "#b5655a",   # lips
    "T": "#1c1c26",   # shirt
    "t": "#33333f",   # shirt light
}
g = [["."] * N for _ in range(N)]
def inside_ell(x, y, cx, cy, rx, ry): return ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1

CX = 15.5
# ---- shirt and shoulders
for y in range(28, N):
    hw = 5 + (y - 28) * 4
    for x in range(N):
        if abs(x + .5 - CX) <= hw: g[y][x] = "T"
# ---- neck
for y in range(25, 28):
    for x in range(13, 19): g[y][x] = "S" if x < 17 else "s"
# ---- face: an egg, narrower at the jaw
def face(x, y):
    cy = 18.0
    t = (y + .5 - cy) / 9.8
    rx = 7.4 * (1 - .3 * max(0, t) ** 2.2)
    return abs(x + .5 - CX) <= rx * math.sqrt(max(0, 1 - min(1, t * t) ** 1.0)) + (.6 if t < 0 else 0) and -1 <= t <= 1
for y in range(N):
    for x in range(N):
        if face(x, y): g[y][x] = "S"
# ears
for (ex, sgn) in ((7.4, -1), (23.6, 1)):
    for y in range(15, 21):
        for x in range(N):
            if inside_ell(x, y, ex, 18.3, 1.6, 2.6) and g[y][x] == ".": g[y][x] = "S" if sgn < 0 else "s"
# ---- hair: a big swept volume with a fringe across the forehead
for y in range(N):
    for x in range(N):
        top = inside_ell(x, y, CX + .3, 9.2, 10.4, 8.2)
        if not top: continue
        # fringe line: falls lower on the left, swept to the right, wavy tips
        fr = 12.6 + (CX - x) * .12 + (1.2 if x % 4 == 1 else 0) - (0.8 if x in (20, 21) else 0)
        side = (x < 8.5 or x > 22.5) and y < 16
        if y < fr or side: g[y][x] = "H"
# hair tones: clean swept strands, no noise
for y in range(N):
    for x in range(N):
        if g[y][x] != "H": continue
        yc = 4.2 + .32 * (x - 8) - .012 * (x - 8) ** 2
        if abs(y - yc) < .75 and 6 <= x <= 23: g[y][x] = "L"
        elif abs(y - (yc + 3.2)) < .5 and 5 <= x <= 24: g[y][x] = "h"
# ---- skin shading: right side of the face, under the fringe, under the jaw
for y in range(N):
    for x in range(N):
        if g[y][x] == "S":
            if x >= 20 and y < 24: g[y][x] = "s"
            if y > 0 and g[y - 1][x] in "HhL": g[y][x] = "s"
for x in range(13, 19): g[27][x] = "s"
# ---- features
F = {
    (10, 15): "K", (11, 15): "K", (12, 15): "K",           # brows
    (18, 15): "K", (19, 15): "K", (20, 15): "K",
    (10, 17): "K", (11, 17): "K", (12, 17): "K",           # upper lids
    (18, 17): "K", (19, 17): "K", (20, 17): "K",
    (10, 18): "w", (11, 18): "i", (12, 18): "K",           # eyes
    (18, 18): "K", (19, 18): "i", (20, 18): "w",
    (16, 18): "s", (16, 19): "s", (16, 20): "s",           # nose
    (15, 21): "s", (16, 21): "s", (17, 21): "K",
    (14, 23): "m", (15, 23): "m", (16, 23): "m", (17, 23): "m",  # mouth
    (15, 24): "s", (16, 24): "s",
}
for (x, y), c in F.items(): g[y][x] = c
# ---- polo collar
for (x, y) in [(11, 29), (12, 30), (13, 30), (20, 29), (19, 30), (18, 30), (10, 29), (21, 29)]: g[y][x] = "t"
for y in range(30, N): g[y][15] = "t"
# ---- outline: dark pixels where the figure meets the background, and where hair meets skin
out = [row[:] for row in g]
for y in range(N):
    for x in range(N):
        if g[y][x] != ".": continue
        if any(0 <= x + dx < N and 0 <= y + dy < N and g[y + dy][x + dx] != "." for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            out[y][x] = "K"
for y in range(1, N):
    for x in range(N):
        if g[y][x] in "Ss" and g[y - 1][x] in "HhL": out[y - 1][x] = "K"
        if g[y][x] in "Ss" and 0 < x and g[y][x - 1] in "HhL": out[y][x - 1] = "K"
        if g[y][x] in "Ss" and x < N - 1 and g[y][x + 1] in "HhL": out[y][x + 1] = "K"
        if g[y][x] == "T" and g[y - 1][x] in "Ss": out[y - 1][x] = "K"
# jaw line
for y in range(N):
    for x in range(N):
        if g[y][x] in "Ss" and y + 1 < N and g[y + 1][x] in ".T" and 9 < x < 22:
            out[y][x] = "K" if g[y + 1][x] == "." else out[y][x]
# chin and neck, set by hand: jaw line on row 26, a short shadowed neck under it
for x in range(12, 20): out[26][x] = "K"
for x in range(13, 19): out[26][x] = "K"
out[25][12] = "K"; out[25][19] = "K"
for x in range(13, 19): out[27][x] = "s" if 13 < x < 18 else "K"
# polo collar: a small V of skin and two collar points
for x in range(N):
    if out[28][x] in "SsK" and 11 < x < 20: out[28][x] = "T"
for (x, y), c in {(14, 28): "K", (15, 28): "s", (16, 28): "s", (17, 28): "K", (15, 29): "K", (16, 29): "K",
                  (12, 28): "t", (13, 28): "t", (18, 28): "t", (19, 28): "t", (13, 29): "t", (18, 29): "t"}.items():
    out[y][x] = c
for y in range(29, N):
    for x in range(N):
        if out[y][x] in "SsK" and 9 < x < 22 and not (y == 29 and x in (15, 16)): out[y][x] = "T"
g = out

# a margin so the round crop keeps the hair: 36x36, the shirt runs on to the edges
M = 36
canvas = [["."] * M for _ in range(M)]
for y in range(N):
    for x in range(N): canvas[y + 3][x + 2] = g[y][x]
for y in range(3, M):
    for x in range(M):
        src = canvas[min(y, N + 2)][min(max(x, 2), N + 1)]
        if y >= 28 + 3 and canvas[y][x] == "." and src in "TtK": canvas[y][x] = "T" if src != "K" or y > 31 + 3 else "K"
    if y > N + 2:
        canvas[y] = canvas[N + 2][:]
g = canvas; N = M
img = np.array([[[int(P[c][k:k + 2], 16) for k in (1, 3, 5)] for c in row] for row in g], np.uint8)
Image.fromarray(img).resize((N * SC, N * SC), Image.NEAREST).save(sys.argv[1])
print("\n".join("".join(r) for r in g))
