"""겨울 저녁, 빈 벤치 위에 놓인 종이컵과 핫팩 — 「타인의 기분을 짊어지지 않기」 샘플."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sketchkit import Sketch  # noqa: E402

s = Sketch(1500, 1100, seed=11)

# --- sky & far buildings ---
s.wash("M60,80 L1440,80 L1440,560 L60,560 Z", "#a9bfd3", .38, spread=30, blur=2)
s.wash("M60,80 L1440,80 L1440,300 L60,300 Z", "#8ea8c2", .25, spread=40, blur=3)
bld = [(380, 330, 520), (520, 380, 640), (640, 300, 760), (760, 360, 900), (900, 410, 1010), (1010, 340, 1120)]
for x1, top, x2 in bld:
    s.wash_poly([(x1, 560), (x1, top), (x2, top), (x2, 560)], "#7d8fa6", .30, spread=10)
    s.ink([(x1, 560), (x1, top), (x2, top)], w=1.1, opacity=.55)
    for wy in range(top + 30, 540, 46):
        for wx in range(x1 + 18, x2 - 20, 38):
            if s.r.random() < .35:
                s.wash_poly([(wx, wy), (wx + 14, wy), (wx + 14, wy + 20), (wx, wy + 20)], "#f2c46b", .75, edge=False, spread=4, blur=.5)

# --- ground ---
s.wash("M60,560 L1440,560 L1440,1040 L60,1040 Z", "#c9c3b8", .40, spread=22)
s.ink([(60, 565), (1440, 548)], w=1.6)            # curb
s.ink([(60, 590), (1440, 572)], w=1.0, opacity=.6)
for x in range(120, 1440, 150):                   # paving joints toward viewer
    s.ink([(x, 595), (x - 120 + (x - 750) * .35, 1030)], w=.9, opacity=.35, double=False)
for y in (700, 840, 990):
    s.ink([(70, y), (1430, y - 14)], w=.9, opacity=.3, double=False)

# shadow under bench
s.wash("M300,848 L1095,798 L1180,732 L400,772 Z", "#56607a", .42, spread=14)

# --- tree (left) ---
s.tree(210, 650, 600, depth=7, spread=24)

# --- street lamp (right) ---
s.wash("M1225,175 m-95,0 a95,80 0 1,0 190,0 a95,80 0 1,0 -190,0", "#f6d27a", .45, edge=False, spread=24, blur=6)
s.ink([(1300, 860), (1296, 190)], w=2.6)
s.ink([(1312, 860), (1308, 190)], w=1.8)
s.curve("M1302,195 C1300,150 1260,140 1230,150", w=2.4)
s.ink_poly([(1200, 150), (1250, 150), (1240, 178), (1210, 178)], w=1.8)
s.wash_poly([(1205, 168), (1245, 168), (1240, 178), (1210, 178)], "#f2c25a", .9, edge=False, spread=3)

# --- bench ---
A, B, C, D = (300, 700), (1120, 650), (1190, 610), (380, 652)   # seat top quad
th = 26                                                          # seat thickness
s.wash_poly([A, B, C, D], "#b98a5e", .55, spread=8)
s.wash_poly([A, B, (B[0], B[1] + th), (A[0], A[1] + th)], "#7d5a3c", .6, spread=6)
for t in (.25, .5, .75):                                         # slats
    p = (A[0] + (D[0] - A[0]) * t, A[1] + (D[1] - A[1]) * t)
    q = (B[0] + (C[0] - B[0]) * t, B[1] + (C[1] - B[1]) * t)
    s.ink([p, q], w=1.3, opacity=.8)
s.ink_poly([A, B, C, D], w=2.0)
s.ink([(A[0], A[1] + th), (B[0], B[1] + th)], w=2.0)
s.ink([A, (A[0], A[1] + th)]); s.ink([B, (B[0], B[1] + th)])
s.hatch([(A[0], A[1] + 4), (B[0], B[1] + 4), (B[0], B[1] + th), (A[0], A[1] + th)], angle=-75, gap=6)
# backrest
for dy, h2 in ((-92, 24), (-150, 24)):
    p1, p2 = (D[0], D[1] + dy), (C[0], C[1] + dy)
    poly = [p1, p2, (p2[0], p2[1] + h2), (p1[0], p1[1] + h2)]
    s.wash_poly(poly, "#b98a5e", .5, spread=6)
    s.ink_poly(poly, w=1.8)
    s.hatch([(p1[0], p1[1] + h2 * .55), (p2[0], p2[1] + h2 * .55), (p2[0], p2[1] + h2), (p1[0], p1[1] + h2)], angle=-80, gap=6)
for x0, y0 in ((430, 649), (1140, 612)):                         # back posts
    s.ink([(x0, y0), (x0, y0 - 160)], w=2.2)
    s.ink([(x0 + 14, y0 - 2), (x0 + 14, y0 - 162)], w=1.6)
# legs
for (x0, y0), L in (((330, 726), 120), ((1090, 676), 120), ((410, 655), 115), ((1165, 615), 115)):
    s.ink([(x0, y0), (x0 - 6, y0 + L)], w=2.2)
    s.ink([(x0 + 16, y0), (x0 + 12, y0 + L)], w=1.8)
    s.hatch([(x0 + 2, y0), (x0 + 15, y0), (x0 + 11, y0 + L), (x0 - 4, y0 + L)], angle=-80, gap=4)

# --- paper cup with steam ---
cx, by, ty = 640, 652, 560
s.fill(f"M{cx-27},{by} L{cx-36},{ty} L{cx+36},{ty} L{cx+27},{by} Z", "#f4efe6")
s.fill(f"M{cx-40},{ty} Q{cx},{ty-14} {cx+40},{ty} L{cx+34},{ty-4} L{cx+30},{ty-16} Q{cx},{ty-26} {cx-30},{ty-16} L{cx-34},{ty-4} Z", "#ece6dc")
s.wash(f"M{cx-32},{ty+52} L{cx-34},{ty+22} L{cx+34},{ty+22} L{cx+32},{ty+52} Z", "#a8754c", .75, spread=3)   # sleeve
s.hatch([(cx + 10, by), (cx + 27, by), (cx + 36, ty), (cx + 16, ty)], angle=80, gap=4)
s.curve(f"M{cx-36},{ty} L{cx-27},{by} Q{cx},{by+10} {cx+27},{by} L{cx+36},{ty}", w=2)
s.curve(f"M{cx-40},{ty} Q{cx},{ty-14} {cx+40},{ty} Q{cx},{ty+12} {cx-40},{ty} Z", w=1.8)
s.curve(f"M{cx-34},{ty-4} L{cx-30},{ty-16} Q{cx},{ty-26} {cx+30},{ty-16} L{cx+34},{ty-4}", w=1.8)            # lid
for i, dx in enumerate((-12, 6, 22)):
    s.curve(f"M{cx+dx},{ty-30} C{cx+dx-14},{ty-60} {cx+dx+16},{ty-80} {cx+dx},{ty-110-i*12}", w=1.2, opacity=.55)

# --- hand warmer (핫팩) lying on the seat ---
hp = [(735, 640), (820, 634), (836, 656), (750, 663)]
s.wash_poly(hp, "#e9a07f", .8, spread=4)
s.ink_poly(hp, w=1.7)
s.ink([(752, 646), (812, 641)], w=1.0, opacity=.6, double=False)
s.ink([(756, 652), (800, 649)], w=1.0, opacity=.6, double=False)
s.wash("M735,664 L836,657 L850,668 L748,676 Z", "#56607a", .35, spread=6, edge=False)

if __name__ == "__main__":
    out = s.save(Path(__file__).resolve().parents[1] / "bench-hotpack.jpg")
    print(out)
