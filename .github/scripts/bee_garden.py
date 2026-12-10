"""Bee garden: a pixel bee (in a Santa hat, in winter) flies over the contribution graph
and every day with contributions blooms into a flower. Writes an animated SVG.

Usage: bee_garden.py OUT.svg            (reads GITHUB_TOKEN and GITHUB_REPOSITORY_OWNER)
       bee_garden.py OUT.svg --demo     (random data, for testing)
No dependencies beyond the Python standard library."""
import json, math, os, random, sys, urllib.request, datetime

OUT = sys.argv[1]
DEMO = "--demo" in sys.argv
USER = os.environ.get("GITHUB_REPOSITORY_OWNER", "KubaFracek")

# ---------------------------------------------------------------- data
def fetch():
    q = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"login": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json",
                 "User-Agent": "bee-garden"})
    cal = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    lv = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    weeks = [[(d["weekday"], d["contributionCount"], lv[d["contributionLevel"]], d["date"]) for d in w["contributionDays"]]
             for w in cal["weeks"]]
    return cal["totalContributions"], weeks

def demo():
    random.seed(4)
    weeks, total, day = [], 0, datetime.date.today() - datetime.timedelta(days=364)
    day -= datetime.timedelta(days=(day.weekday() + 1) % 7)
    for w in range(53):
        col = []
        for d in range(7):
            c = random.choice([0, 0, 0, 1, 2, 4, 7, 12]) if random.random() < .55 else 0
            col.append((d, c, 0 if c == 0 else 1 if c < 3 else 2 if c < 6 else 3 if c < 10 else 4, str(day)))
            total += c; day += datetime.timedelta(days=1)
        weeks.append(col)
    return total, weeks

total, weeks = demo() if DEMO else fetch()

# ---------------------------------------------------------------- layout
C, G = 12, 3                      # cell, gap
S = C + G
PADX, TOP = 16, 40
W = PADX * 2 + len(weeks) * S - G
H = TOP + 7 * S - G + 18
NIGHT, PANEL = "#0c1932", "#0f2040"
CELL = ["#183857", "#24496b", "#346891", "#69b3dc", "#c3e3f4"]
PETAL = [None, "#e9dcff", "#ffd0e4", "#ff8fb1", "#e85c76"]
HONEY, AMBER, CREAM = "#ffc81e", "#d98a00", "#fff5d8"

FONT = {
 "0":["01110","10001","10011","10101","11001","10001","01110"], "1":["00100","01100","00100","00100","00100","00100","01110"],
 "2":["01110","10001","00001","00010","00100","01000","11111"], "3":["11110","00001","00001","01110","00001","00001","11110"],
 "4":["00010","00110","01010","10010","11111","00010","00010"], "5":["11111","10000","11110","00001","00001","10001","01110"],
 "6":["00110","01000","10000","11110","10001","10001","01110"], "7":["11111","00001","00010","00100","01000","01000","01000"],
 "8":["01110","10001","10001","01110","10001","10001","01110"], "9":["01110","10001","10001","01111","00001","00010","01100"],
 "A":["01110","10001","10001","11111","10001","10001","10001"], "B":["11110","10001","10001","11110","10001","10001","11110"],
 "C":["01111","10000","10000","10000","10000","10000","01111"], "D":["11110","10001","10001","10001","10001","10001","11110"],
 "E":["11111","10000","10000","11110","10000","10000","11111"], "F":["11111","10000","10000","11110","10000","10000","10000"],
 "G":["01111","10000","10000","10011","10001","10001","01111"], "H":["10001","10001","10001","11111","10001","10001","10001"],
 "I":["111","010","010","010","010","010","111"], "K":["10001","10010","10100","11000","10100","10010","10001"],
 "L":["10000","10000","10000","10000","10000","10000","11111"], "M":["10001","11011","10101","10101","10001","10001","10001"],
 "N":["10001","11001","10101","10011","10001","10001","10001"], "O":["01110","10001","10001","10001","10001","10001","01110"],
 "P":["11110","10001","10001","11110","10000","10000","10000"], "R":["11110","10001","10001","11110","10100","10010","10001"],
 "S":["01111","10000","10000","01110","00001","00001","11110"], "T":["11111","00100","00100","00100","00100","00100","00100"],
 "U":["10001","10001","10001","10001","10001","10001","01110"], "V":["10001","10001","10001","10001","10001","01010","00100"],
 "W":["10001","10001","10001","10101","10101","10101","01010"], "Y":["10001","10001","01010","00100","00100","00100","00100"],
 "'":["1","1","0","0","0","0","0"], ",":["0","0","0","0","0","1","1"], "·":["0","0","0","1","0","0","0"],
 " ":["00","00","00","00","00","00","00"],
}
def text(s, x, y, px, col):
    out, cx = [], x
    for ch in s.upper():
        g = FONT.get(ch, FONT[" "])
        for r, row in enumerate(g):
            run = None
            for c, bit in enumerate(row + "0"):
                if bit == "1" and run is None: run = c
                if bit != "1" and run is not None:
                    out.append(f'<rect x="{cx+run*px}" y="{y+r*px}" width="{(c-run)*px}" height="{px}" fill="{col}"/>'); run = None
        cx += (len(g[0]) + 1) * px
    return "".join(out), cx

# ---------------------------------------------------------------- the route
cells = []
for wi, col in enumerate(weeks):
    days = [d for d in col if d[1] > 0]
    days.sort(key=lambda d: d[0], reverse=(wi % 2 == 1))       # snake: down one week, up the next
    for wd, cnt, lv, date in days:
        cells.append((PADX + wi * S + C / 2, TOP + wd * S + C / 2, max(1, lv), wi, wd))

hops, t = [], 0.0
pos = (PADX - 30, TOP - 22)
for (x, y, lv, wi, wd) in cells:
    d = math.dist(pos, (x, y))
    t += max(.07, min(.45, d / 520))
    hops.append((t, x, y)); t += .06                              # a short stop on each flower
    pos = (x, y)
FLY = max(t, 4.0)
HOLD, FADE = 3.0, 1.0
T = FLY + 1.2 + HOLD + FADE
end = (W + 30, TOP - 22)

# ---------------------------------------------------------------- svg
o = []
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges" '
         f'role="img" aria-label="{total} contributions in the last year, drawn as a bee garden">')
o.append(f'<title>{total} contributions in the last year</title>')
o.append("<style>.wing{animation:fl .24s steps(2) infinite}@keyframes fl{50%{transform:translateY(2px)}}"
         ".tw{animation:tw 2.6s steps(2) infinite}@keyframes tw{50%{opacity:.2}}"
         "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
o.append(f'<rect width="{W}" height="{H}" rx="10" fill="{PANEL}"/>')
random.seed(7)
for i in range(46):
    x, y = random.randrange(8, W - 8), random.randrange(6, H - 6)
    if TOP - 4 < y < TOP + 7 * S and PADX - 4 < x < W - PADX + 4: continue
    o.append(f'<rect class="tw" style="animation-delay:-{random.random()*2.6:.2f}s" x="{x}" y="{y}" width="2" height="2" fill="{random.choice(["#5690ad","#a9d9ff","#f7fdff"])}"/>')
label, lx = text(f"{total} contributions in the last year", PADX, 14, 2, "#c3e3f4")
o.append(label)
tag, _ = text("every one a flower", W - PADX - 18 * 12 + 4, 14, 2, HONEY)
o.append(tag)

# the cells
lvl = {}
for wi, col in enumerate(weeks):
    for wd, cnt, lv, date in col:
        x, y = PADX + wi * S, TOP + wd * S
        lvl[(wi, wd)] = lv
        o.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" rx="2" fill="{CELL[lv]}"/>')

# a flower appears on each visited cell, all fade together at the end of the loop
def kt(a): return f"{min(max(a / T, 0), 1):.4f}"
for (tt, x, y), (_, _, lv, wi, wd) in zip(hops, cells):
    px = 3; x0, y0 = x - 6, y - 6
    pet = PETAL[lv]
    f = (f'<rect x="{x0+3}" y="{y0}" width="6" height="3" fill="{pet}"/><rect x="{x0}" y="{y0+3}" width="12" height="6" fill="{pet}"/>'
         f'<rect x="{x0+3}" y="{y0+9}" width="6" height="3" fill="{pet}"/><rect x="{x0+3}" y="{y0+3}" width="6" height="6" fill="{HONEY}"/>'
         f'<rect x="{x0+4}" y="{y0+4}" width="2" height="2" fill="{CREAM}"/>')
    a, b, c = kt(tt), kt(tt + .12), kt(T - FADE)
    o.append(f'<g opacity="0">{f}<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{a};{b};{c};1" dur="{T:.2f}s" repeatCount="indefinite"/></g>')

# the bee with a hat
BEE = ["....ww.ww....", "...wwwwwww...", "....wwwww....", "..kyykyykyk..", ".kyykyykyyek.", ".kyykyykyyyk.", "..kyykyykyk..", "....k..k....."]
HAT = [".wRk..", "wkrRk.", "..rRRk", ".kwwwk", ".kWWwk"]
cm = {"w": "#ffffff", "y": HONEY, "k": "#28132f", "e": CREAM}
hm = {"w": "#fff8ed", "k": "#28132f", "r": "#c22c4c", "R": "#fa5870", "W": "#a9d8e9"}
winter = datetime.date.today().month in (12, 1, 2)
bp = 2
spr = []
for r, row in enumerate(BEE):
    for c, ch in enumerate(row):
        if ch in cm:
            cls = ' class="wing"' if ch == "w" else ""
            spr.append(f'<rect{cls} x="{c*bp-13}" y="{r*bp-14}" width="{bp}" height="{bp}" fill="{cm[ch]}"/>')
if winter:
    for r, row in enumerate(HAT):
        for c, ch in enumerate(row):
            if ch in hm: spr.append(f'<rect x="{(7+c)*bp-13}" y="{(r-2)*bp-14}" width="{bp}" height="{bp}" fill="{hm[ch]}"/>')
vals = [f"{pos[0]:.1f} {pos[1]:.1f}" for pos in [(PADX - 30, TOP - 22)]]
times = ["0"]
prev_t = 0
for (tt, x, y) in hops:
    vals.append(f"{x:.1f} {y-2:.1f}"); times.append(kt(tt))
    vals.append(f"{x:.1f} {y-2:.1f}"); times.append(kt(tt + .06))
vals.append(f"{end[0]:.1f} {end[1]:.1f}"); times.append(kt(FLY + 1.2))
vals.append(f"{end[0]:.1f} {end[1]:.1f}"); times.append("1")
# keyTimes must be non-decreasing and start at 0 / end at 1
ts = [float(x) for x in times]
for i in range(1, len(ts)): ts[i] = max(ts[i], ts[i - 1])
o.append('<g><animateTransform attributeName="transform" type="translate" calcMode="linear" '
         f'values="{";".join(vals)}" keyTimes="{";".join(f"{x:.4f}" for x in ts)}" dur="{T:.2f}s" repeatCount="indefinite"/>'
         + "".join(spr) + "</g>")
o.append("</svg>")
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
open(OUT, "w").write("".join(o))
print(f"{OUT}: {total} contributions, {len(cells)} flowers, loop {T:.1f}s, {sum(map(len,o))//1024} KB")
