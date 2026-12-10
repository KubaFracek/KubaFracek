"""Two polished pixel-art avatars (52x52). Shapes: hair silhouette traced from the hand-drawn
portrait (itself traced from the photo), face, ears, neck and shoulders built as clean shapes.
Shading in clean clusters (no dither), coloured selective outlines, face drawn by hand."""
import math, sys
import numpy as np
from PIL import Image

exec(open("/home/claude/portrait3.py").read().split("for i, r in enumerate(G)")[0])   # G (24x24)
N = 52
CX = 25.5
def H(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

# ------------------------------------------------------------ masks: 0 bg, 1 hair, 2 skin, 3 shirt
m = np.zeros((N, N), np.int8)
facem = np.zeros((N, N), bool)
# face: wide cheekbones, a rounded narrow jaw
def face_hw(y):
    if y < 20 or y > 44: return -1
    if y <= 32: return 12.0
    t = (y - 32) / 12.0                          # 0 at the cheekbones, 1 at the chin
    return 12.0 * (1 - t ** 1.9) ** .6 + 4.2 * t ** 1.4 if t < 1 else 4.2
for y in range(N):
    hw = face_hw(y)
    for x in range(N):
        if hw > 0 and abs(x + .5 - CX) <= hw: m[y, x] = 2; facem[y, x] = True
# ears
for y in range(N):
    for x in range(N):
        for ex in (13.0, 38.0):
            if ((x + .5 - ex) / 2.4) ** 2 + ((y + .5 - 31.5) / 4.2) ** 2 <= 1 and m[y, x] == 0: m[y, x] = 2
# neck
for y in range(40, 49):
    for x in range(N):
        if abs(x + .5 - CX) <= 5.2: m[y, x] = 2
# shoulders and shirt
for y in range(44, N):
    hw = 6.5 + (y - 44) * 4.2
    for x in range(N):
        if abs(x + .5 - CX) <= min(hw, 30) and not (m[y, x] == 2 and y < 47 and abs(x + .5 - CX) <= 5.2):
            m[y, x] = 3
# collar opening: a small V of skin
for y in range(46, 51):
    w = 3.2 - (y - 46) * .75
    for x in range(N):
        if abs(x + .5 - CX) <= w: m[y, x] = 2
# hair: silhouette from the 24x24 portrait, scaled x2 (+1 col, +2 rows margin as in the avatar), smoothed
h24 = np.array([[1 if c in "HB" else 0 for c in r] for r in G], np.int8)
h26 = np.zeros((26, 26), np.int8); h26[2:26, 1:25] = h24
hm = np.kron(h26, np.ones((2, 2), np.int8))
for _ in range(2):
    h2 = hm.copy()
    for y in range(1, N - 1):
        for x in range(1, N - 1):
            s = hm[y - 1:y + 2, x - 1:x + 2].sum()
            if hm[y, x] and s <= 3: h2[y, x] = 0
            if not hm[y, x] and s >= 6: h2[y, x] = 1
    hm = h2
# the fringe: hair covers the forehead down to a wavy line, with two tips falling lower
for x in range(N):
    fr = 23.5 + (1.6 if 15 <= x <= 18 else 0) + (1.0 if 22 <= x <= 23 else 0) + (.8 if x >= 33 else 0) - (.6 if 26 <= x <= 30 else 0)
    for y in range(N):
        if hm[y, x] and y < fr + 2: m[y, x] = 1
        elif hm[y, x] and m[y, x] == 0: m[y, x] = 1
    for y in range(18, int(fr)):
        if m[y, x] == 2: m[y, x] = 1
# sideburns down to the top of the ears
for y in range(24, 29):
    for x in (13, 14, 37, 38):
        if m[y, x] in (0, 2): m[y, x] = 1

def ins(y, x, k): return 0 <= y < N and 0 <= x < N and m[y, x] == k

def render(T):
    img = np.zeros((N, N, 3), np.float32)
    for y in range(N):
        for x in range(N): img[y, x] = T["bg"](x, y)
    HR, SK, SH = T["hair"], T["skin"], T["shirt"]
    for y in range(N):
        for x in range(N):
            k = m[y, x]
            if k == 1:
                # hair: base, a dark mass on the right and at the fringe tips, two clean sheen strands
                c = HR[1]
                if x - CX > 4 + (y - 10) * .2: c = HR[2]
                if not ins(y + 1, x, 1) or not ins(y + 2, x, 1): c = HR[2]
                yc = 9.5 + .42 * (x - 12) - .011 * (x - 12) ** 2
                if abs(y - yc) < 1.0 and 11 <= x <= 37: c = HR[0]
                if abs(y - (yc + 6.5)) < .6 and 10 <= x <= 33 and (x // 3) % 3: c = HR[0]
                if abs(y - (yc - 3.5)) < .5 and 15 <= x <= 30: c = HR[2]
                if abs(y - (yc + 3.2)) < .5 and 12 <= x <= 38: c = HR[3]
                img[y, x] = H(c)
            elif k == 2:
                d = x + .5 - CX
                c = SK[1]
                if d < -3 and 24 <= y <= 36: c = SK[0]             # lit cheek and forehead
                if d > 6 + max(0, 34 - y) * .1: c = SK[2]          # shadow side
                if ins(y - 1, x, 1) or ins(y - 2, x, 1): c = SK[2]  # cast by the fringe
                if not facem[y, x] and y >= 40 and abs(d) < 6: c = SK[3] if not facem[y - 2, x] and facem[y - 3, x] or (y > 0 and facem[y - 1, x]) else SK[2]  # neck under the jaw
                if facem[y, x] and y >= 40 and d > 2: c = SK[2]
                if y >= 46: c = SK[2]
                img[y, x] = H(c)
            elif k == 3:
                d = x + .5 - CX
                c = SH[1]
                if d < -12 and y < 49: c = SH[0]
                if d > 8: c = SH[2]
                img[y, x] = H(c)
    # selective outlines
    out = img.copy()
    for y in range(N):
        for x in range(N):
            k = m[y, x]
            if k == 0: continue
            nb = [(dy, dx) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= y + dy < N and 0 <= x + dx < N]
            to_bg = [(dy, dx) for dy, dx in nb if m[y + dy, x + dx] == 0]
            hair_skin = k == 1 and any(m[y + dy, x + dx] == 2 for dy, dx in nb) and y < 40
            skin_shirt = k == 2 and any(m[y + dy, x + dx] == 3 for dy, dx in nb)
            if to_bg or hair_skin or skin_shirt:
                lit = bool(to_bg) and x < CX and all(dx <= 0 and dy <= 0 for dy, dx in to_bg)
                out[y, x] = H(T["ol"][k][1 if lit else 0])
    img = out
    if T.get("rim"):
        for y in range(N):
            for x in range(1, N - 1):
                if m[y, x] and m[y, x - 1] == 0 and y < 47 and x < CX:
                    img[y, x] = H(T["rim"][0])
                    if m[y, x + 1]: img[y, x + 1] = img[y, x + 1] * .55 + H(T["rim"][1]) * .45
    # ------------------------------------------------------- the face, by hand
    F = {}
    def put(x, y, c): F[(x, y)] = c
    # ear detail
    for (x, y) in [(12, 30), (12, 31), (12, 32), (12, 33), (38, 30), (38, 31), (38, 32), (38, 33)]: put(x, y, SK[3])
    # brows: straight, 2 px, tapering outward
    for x in range(16, 23): put(x, 25, T["brow"])
    for x in range(15, 22): put(x, 26, T["brow"])
    for x in range(29, 36): put(x, 25, T["brow"])
    for x in range(30, 37): put(x, 26, T["brow"])
    # eyes (6 wide, 3 tall): lid, white, iris + pupil + light, lower lid
    for ex in (16, 30):
        for dx in range(6): put(ex + dx, 29, T["lid"])
        put(ex - 1, 30, T["lid"]) if ex == 16 else put(ex + 6, 30, T["lid"])
        for dx in range(6): put(ex + dx, 30, T["white"])
        ic = ex + (3 if ex == 16 else 2)
        put(ic - 1, 30, T["iris"][1]); put(ic, 30, T["pupil"]); put(ic + 1, 30, T["iris"][1])
        put(ic - 1, 31, T["iris"][0]); put(ic, 31, T["iris"][0]); put(ic + 1, 31, T["iris"][0])
        put(ic + 1 if ex == 16 else ic - 1, 30, T["glint"])
        for dx in (0, 1, 4, 5): put(ex + dx, 31, SK[2])
        for dx in range(1, 5): put(ex + dx, 32, SK[2]) if dx not in (2, 3) else None
    # nose: a shadow down the right of the bridge, tip, nostrils
    for y in range(30, 36): put(27, y, SK[2])
    put(26, 35, SK[0]); put(25, 35, SK[0])
    put(23, 36, SK[2]); put(24, 37, SK[3]); put(25, 37, SK[2]); put(26, 37, SK[2]); put(27, 37, SK[3]); put(28, 36, SK[2])
    # mouth
    for x in range(22, 30): put(x, 39, T["lip"][1])
    put(21, 39, SK[2]); put(30, 39, SK[2])
    for x in range(23, 29): put(x, 40, T["lip"][0])
    put(24, 40, T["lip"][2]); put(25, 40, T["lip"][2])
    for x in range(24, 28): put(x, 42, SK[2])
    for (x, y), c in F.items():
        if m[y, x] == 2: img[y, x] = H(c)
    # polo collar: two points and the placket
    for (x, y) in [(19, 45), (20, 46), (21, 47), (22, 48), (32, 45), (31, 46), (30, 47), (29, 48),
                   (18, 45), (33, 45)]:
        if m[y, x] in (2, 3): img[y, x] = H(SH[0])
    for y in range(50, N): img[y, 25] = H(SH[3]); img[y, 26] = H(SH[0])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((520, 520), Image.NEAREST)

# ------------------------------------------------------------------ backgrounds
BAY4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
def grad_bg(x, y):
    stops = ["#9d8cff", "#8676fb", "#6f62ef", "#5c52df", "#4b44c8"]
    t = (x * .5 + y) / (N * 1.5) * (len(stops) - 1)
    i = int(t); f = t - i
    if i + 1 < len(stops) and f > BAY4[y % 4][x % 4] * .999 and (f > .5 or (x + y) % 2): i += 1
    c = H(stops[min(i, len(stops) - 1)])
    d = math.hypot(x + .5 - CX, y + .5 - 25)
    if d < 22.5: c = c * .78 + H("#d8d2ff") * .22
    if 22.5 <= d < 23.5: c = c * .7 + H("#efeaff") * .3
    return c
def neon_bg(x, y):
    c = H("#0a101d")
    if x % 13 == 6 or y % 13 == 6: c = H("#101a2e")
    d = math.hypot(x + .5 - CX, y + .5 - 26)
    if d < 23: c = c * .7 + H("#0f2b33") * .3
    if 23 <= d < 24: c = H("#1b4d55")
    return c

SKIN = ["#ffe3cc", "#f3c8a5", "#dba383", "#b97c63"]
A = dict(bg=grad_bg, hair=["#a46a40", "#7a4a2b", "#59321e", "#3f2215"], skin=SKIN,
         shirt=["#3d3d52", "#262636", "#1a1a26", "#101018"],
         ol={1: ("#241209", "#4a2a18"), 2: ("#7a4535", "#b57c62"), 3: ("#0b0b12", "#2b2b3c")},
         brow="#3b2317", lid="#26160e", white="#f6f8fb", iris=["#5b86a6", "#7aa6c4"], pupil="#18222e", glint="#ffffff",
         lip=["#cf8a7c", "#9e5a4e", "#e6aa98"])
B = dict(bg=neon_bg, hair=["#8e5d3b", "#66402a", "#48291b", "#2e1a10"], skin=["#f6dac3", "#e3b997", "#c29275", "#93675a"],
         shirt=["#2e374c", "#1d2333", "#141927", "#0c0f18"],
         ol={1: ("#110a06", "#3a2416"), 2: ("#4b2f27", "#8d6250"), 3: ("#05070c", "#1d2333")},
         brow="#2e1a10", lid="#1c110b", white="#eef4f6", iris=["#3aa995", "#6fe0c8"], pupil="#10201f", glint="#d8fff6",
         lip=["#bd7d6f", "#8a5246", "#d9a08e"], rim=["#5ff5d1", "#5ff5d1"])
render(A).save(sys.argv[1]); render(B).save(sys.argv[2])
print("ok")
