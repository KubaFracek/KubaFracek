"""The 'Gradient' avatar in Waggle's theme: Waggle's night sky, the real globe behind the head
with a honey flight line, and a bee in a Santa hat."""
import math, sys
import numpy as np
from PIL import Image

src = open("/home/claude/pro_avatar.py").read().split("render(A).save")[0]
exec(src)

NIGHT, PLUM, UV, LILAC, HONEY, AMBER, PINK, CREAM = "#160a33", "#2a1566", "#5a2be0", "#d9c2ff", "#ffc81e", "#d98a00", "#ff4f9a", "#fff5d8"
grid = np.load("/home/claude/grid.npy").reshape(1800, 3600)
GX, GY, GR = 44.0, 24.0, 20.0
lat0, lon0 = math.radians(45), math.radians(14)
PAST = ["#e9dcff", "#f6d4ec", "#d4e4ff", "#cdbdf6", "#ffd0e4", "#dcd0ff", "#efe6ff"]

def proj(la, lo):
    la, lo = math.radians(la), math.radians(lo)
    x = math.cos(la) * math.sin(lo - lon0)
    y = math.cos(lat0) * math.sin(la) - math.sin(lat0) * math.cos(la) * math.cos(lo - lon0)
    z = math.sin(lat0) * math.sin(la) + math.cos(lat0) * math.cos(la) * math.cos(lo - lon0)
    return GX + x * GR, GY - y * GR, z

# country id per cell of the globe, for fills and borders
cid = {}
for y in range(N):
    for x in range(N):
        rx, ry = (x + .5 - GX) / GR, -(y + .5 - GY) / GR
        d = rx * rx + ry * ry
        if d > 1: continue
        z = math.sqrt(1 - d)
        lat = math.asin(z * math.sin(lat0) + ry * math.cos(lat0))
        lon = lon0 + math.atan2(rx, z * math.cos(lat0) - ry * math.sin(lat0))
        la, lo = math.degrees(lat), (math.degrees(lon) + 180) % 360 - 180
        cid[(x, y)] = int(grid[min(1799, int((90 - la) * 10)), min(3599, int((lo + 180) * 10))])
# the route: Lisbon -> Helsinki, countries under it turn honey
A_, B_ = (38.0, 22.6), (70.6, 25.8)
route = []
v1 = np.array([math.cos(math.radians(A_[0])) * math.cos(math.radians(A_[1])), math.cos(math.radians(A_[0])) * math.sin(math.radians(A_[1])), math.sin(math.radians(A_[0]))])
v2 = np.array([math.cos(math.radians(B_[0])) * math.cos(math.radians(B_[1])), math.cos(math.radians(B_[0])) * math.sin(math.radians(B_[1])), math.sin(math.radians(B_[0]))])
om = math.acos(float(np.clip(v1 @ v2, -1, 1)))
for s in range(120):
    t = s / 119; v = (math.sin((1 - t) * om) * v1 + math.sin(t * om) * v2) / math.sin(om)
    route.append((math.degrees(math.asin(v[2])), math.degrees(math.atan2(v[1], v[0]))))
hit = set(int(grid[min(1799, int((90 - la) * 10)), min(3599, int((lo + 180) * 10))]) for la, lo in route) - {0}

def waggle_bg(x, y):
    # Waggle's sky: night -> plum -> violet -> a pink glow at the bottom, banded with dithered seams
    bands = [(0, NIGHT), (12, "#1f0f4a"), (22, PLUM), (32, "#3b1d8f"), (40, UV), (47, "#8a3bd6")]
    c = bands[0][1]
    for i, (y0, col) in enumerate(bands):
        if y >= y0: c = col
        if i + 1 < len(bands) and y == bands[i + 1][0] - 1 and (x + y) % 2 == 0: c = bands[i + 1][1]
    c = H(c)
    k = cid.get((x, y))
    if k is not None:
        d = math.hypot(x + .5 - GX, y + .5 - GY)
        if d > GR - 1: return H(LILAC)
        if k == 0:
            c = H("#4a25c6")
        else:
            nb = [cid.get((x + dx, y + dy), -1) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))]
            if 0 in nb: c = H(PLUM)
            elif k in hit: c = H(HONEY) if not any(n != k and n > 0 and n not in hit for n in nb) else H(AMBER)
            else: c = H("#e9dcff") if (k * 7) % 3 else H("#f6d4ec")
        # night side on the right
    else:
        # a dotted glow ring and stars
        d = math.hypot(x + .5 - GX, y + .5 - GY)
        if GR + 1 < d < GR + 2 and (x + y) % 2 == 0: c = c * .5 + H("#7a5cff") * .5
    return c

C = dict(A); C["bg"] = waggle_bg
C["ol"] = {1: ("#1e0d08", "#4a2a18"), 2: ("#6e3a32", "#b57c62"), 3: ("#0b0820", "#2b2350")}
C["shirt"] = ["#3a3358", "#251f3d", "#1a152d", "#100c1e"]
img = render(C)

# ---- overlay at the cell level: route line, flower, hive, stars, the bee
a = np.asarray(img.resize((N, N), Image.NEAREST)).astype(np.float32)
def put(x, y, c):
    if 0 <= x < N and 0 <= y < N: a[y, x] = H(c)
def free(x, y): return 0 <= x < N and 0 <= y < N and m[y, x] == 0
pts = [proj(la, lo) for la, lo in route]
for (x, y, z) in pts:
    xi, yi = int(round(x)), int(round(y))
    if z > 0 and free(xi, yi): put(xi, yi, CREAM)
# flower at the start, hive at the end (only where the head does not cover them)
fx, fy, _ = proj(*A_); hx, hy, _ = proj(*B_)
for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
    if free(int(round(fx)) + dx, int(round(fy)) + dy): put(int(round(fx)) + dx, int(round(fy)) + dy, PINK)
if free(int(round(fx)), int(round(fy))): put(int(round(fx)), int(round(fy)), HONEY)
for dx in range(-1, 2):
    for dy in range(0, 2):
        if free(int(round(hx)) + dx, int(round(hy)) + dy): put(int(round(hx)) + dx, int(round(hy)) + dy, HONEY if dy == 0 else AMBER)
# stars in the sky
import random
random.seed(4)
for _ in range(40):
    x, y = random.randrange(N), random.randrange(0, 44)
    if free(x, y) and math.hypot(x + .5 - GX, y + .5 - GY) > GR + 2.5:
        put(x, y, random.choice([CREAM, LILAC, HONEY, CREAM]))
for (x, y) in [(20, 3), (30, 2), (5, 30)]:
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        if free(x + dx, y + dy): put(x + dx, y + dy, CREAM)
# the bee with a Santa hat, top right, flying towards the globe
BEE = ["....ww.ww....", "...wwwwwww...", "....wwwww....", "..kyykyykyk..", ".kyykyykyyek.", ".kyykyykyyyk.", "..kyykyykyk..", "....k..k....."]
HAT = [".wRk..", "wkrRk.", "..rRRk", ".kwwwk", ".kWWwk"]
cm = {"w": "#ffffff", "y": HONEY, "k": "#28132f", "e": CREAM}
hm = {"w": "#fff8ed", "k": "#28132f", "r": "#c22c4c", "R": "#fa5870", "W": "#a9d8e9"}
bx, by = 1, 3
for r, row in enumerate(BEE):
    for c, ch in enumerate(row):
        if ch in cm and free(bx + c, by + r): put(bx + c, by + r, cm[ch])
for r, row in enumerate(HAT):
    for c, ch in enumerate(row):
        if ch in hm and free(bx + 7 + c, by + r - 2): put(bx + 7 + c, by + r - 2, hm[ch])
# a little dotted trail behind the bee
for (x, y) in [(3, 13), (5, 14), (7, 15)]:
    if free(x, y): put(x, y, HONEY)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((520, 520), Image.NEAREST).save(sys.argv[1])
print("ok, honey countries:", len(hit))
