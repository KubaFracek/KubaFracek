"""Hand-drawn 24x24 pixel portrait (flat colours, bold outline), proportions traced from the photo."""
import sys
import numpy as np
from PIL import Image

P = {".": "#e98b3a", "K": "#1a0f14", "H": "#3b2216", "B": "#7a4527", "S": "#f4cfaa", "s": "#d99a74",
     "i": "#5f8396", "m": "#b86a5c", "T": "#17171d", "t": "#2c2c36"}
G = [
    "........................",
    "........KKKK.KKKK.......",
    ".......KHHHHKHHHHKK.....",
    "......KHBBBHHHBBBBHHK...",
    ".....KHBBHHHHHHHHBBHHK..",
    "....KHHHHHHHHHHHHHBBHK..",
    "....KHHHHHHHHHHHHHHHHK..",
    "....KHHHBBHHHHHHHHHHHK..",
    "....KHHHHBBBHHHHHHHHK...",
    "....KHHHHHHHHHHHHHHHK...",
    "....KHHHHSSHSSSSSHHHK...",
    "....KHSKKKSSSSKKKsHK....",
    "...KSSSSSSSSSSSSssssK...",
    "...KSSSSKiSsSSiKssssK...",
    "...KSSSSSSSsSSSSssssK...",
    ".....KSSSSsSKSSSssK.....",
    ".....KSSSSSSSSSSssK.....",
    "......KSSSmmmSSssK......",
    "......KSSSSssSSsK.......",
    ".......KKSSSSssKK.......",
    "........KKsssKK.........",
    "..KKKKTTtsSSSstTTKKKK...",
    "KKTTTTTTTtTSSTtTTTTTTTKK",
    "TTTTTTTTTTTtTTTTTTTTTTTT",
]
for i, r in enumerate(G): assert len(r) == 24, (i, len(r))
# margin for the round crop: 26x26, the shirt runs on to the edges
G = ["." * 26, "." * 26] + [("." + r + ".") if i < 21 else (r[0] + r + r[-1]) for i, r in enumerate(G)]
G = G[:26]
N, SC = 26, 20
img = np.array([[[int(P[c][k:k + 2], 16) for k in (1, 3, 5)] for c in r] for r in G], np.uint8)
Image.fromarray(img).resize((N * SC, N * SC), Image.NEAREST).save(sys.argv[1])
print("ok")
