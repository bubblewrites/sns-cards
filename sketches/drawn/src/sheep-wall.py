"""거실 장식장 위, 벽을 보고 돌아앉은 양 인형(뒷모습) — 「1부 1화. 내가 알던 단 하나의 사랑」
'양순이가 벽을 보고 돌아앉아 있으면, 무언가 서운한 일이 있다는 뜻이었다.'
사람·손·얼굴 없음. 앞쪽 낮은 탁자 위 머그 두 개 = 두 사람."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sketchkit import Sketch  # noqa: E402

s = Sketch(1500, 1100, seed=34)


def ellipse_pts(cx, cy, rx, ry, rot=0, n=48, a0=0, a1=2 * math.pi):
    a = math.radians(rot)
    out = []
    for i in range(n + (0 if a1 - a0 >= 2 * math.pi - 1e-6 else 1)):
        t = a0 + (a1 - a0) * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return out


def scallop(cx, cy, rx, ry, n=14, bump=0.16):
    """Wool outline: an ellipse made of small outward arcs."""
    pts = ellipse_pts(cx, cy, rx, ry, n=n)
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ox, oy = mx - cx, my - cy
        L = math.hypot(ox, oy) or 1
        k = math.hypot(x2 - x1, y2 - y1) * bump * 2.2
        qx, qy = mx + ox / L * k, my + oy / L * k
        d += f" Q{qx:.1f},{qy:.1f} {x2:.1f},{y2:.1f}"
    return d + " Z"


# --- wall ---
s.wash("M60,60 L1440,60 L1440,770 L60,770 Z", "#eadfca", .48, spread=24)
# afternoon light from a window out of frame (left)
s.wash("M150,180 L380,150 L410,560 L180,600 Z", "#f6e2a8", .22, spread=40, blur=8, edge=False)

# --- picture frame on the wall (plain landscape, no text) ---
F = (980, 190, 1220, 380)
s.fill(f"M{F[0]},{F[1]} L{F[2]},{F[1]} L{F[2]},{F[3]} L{F[0]},{F[3]} Z", "#f3eee2")
s.wash(f"M{F[0]+22},{F[1]+22} L{F[2]-22},{F[1]+22} L{F[2]-22},{F[3]-22} L{F[0]+22},{F[3]-22} Z", "#b9cde0", .45, spread=6)
s.wash(f"M{F[0]+22},{F[3]-70} Q1060,{F[3]-120} 1120,{F[3]-80} T{F[2]-22},{F[3]-95} L{F[2]-22},{F[3]-22} L{F[0]+22},{F[3]-22} Z", "#8fb08a", .6, spread=6)
s.ink_poly([(F[0], F[1]), (F[2], F[1]), (F[2], F[3]), (F[0], F[3])], w=2.4)
s.ink_poly([(F[0] + 22, F[1] + 22), (F[2] - 22, F[1] + 22), (F[2] - 22, F[3] - 22), (F[0] + 22, F[3] - 22)], w=1.0, opacity=.6)
s.hatch([(F[2], F[1] + 8), (F[2] + 12, F[1] + 14), (F[2] + 12, F[3] + 10), (F[2], F[3])], angle=80, gap=5, opacity=.5)

# --- floor + baseboard ---
s.wash("M60,770 L1440,770 L1440,1040 L60,1040 Z", "#c49a6c", .45, spread=14)
for y in (840, 930, 1010):
    s.ink([(70, y), (1430, y - 6)], w=.8, opacity=.35, double=False)
s.fill("M60,752 L1440,752 L1440,772 L60,772 Z", "#efe7d6")
s.ink([(60, 752), (1440, 752)], w=1.6)
s.ink([(60, 772), (1440, 772)], w=1.8)

# --- sideboard (front face + top seen slightly from above) ---
TOP = [(470, 640), (1230, 640), (1190, 598), (510, 598)]
FRONT = [(470, 640), (1230, 640), (1230, 860), (470, 860)]
s.fill_poly(FRONT, "#e9dcc4")
s.wash_poly(FRONT, "#a8764c", .62, spread=6)
s.fill_poly(TOP, "#f0e4cc")
s.wash_poly(TOP, "#c79a6c", .55, spread=4)
s.ink_poly(TOP, w=2.0)
s.ink_poly(FRONT, w=2.2)
s.ink([(470, 652), (1230, 652)], w=1.0, opacity=.6)
# doors and knobs
for x0, x1 in ((490, 845), (855, 1210)):
    s.ink_poly([(x0, 670), (x1, 670), (x1, 842), (x0, 842)], w=1.4, opacity=.8)
for kx in (828, 872):
    s.wash(f"M{kx},756 m-7,0 a7,7 0 1,0 14,0 a7,7 0 1,0 -14,0", "#6b4a2e", .9, spread=1)
s.hatch([(470, 820), (1230, 820), (1230, 860), (470, 860)], angle=-80, gap=6, opacity=.5)
# legs
for lx in (500, 1196):
    s.ink([(lx, 860), (lx + 4, 900)], w=2.6)
    s.ink([(lx + 22, 860), (lx + 20, 900)], w=2.0)
# shadow under the sideboard
s.wash("M450,902 L1250,902 L1300,940 L420,944 Z", "#5d5a6e", .28, spread=10, edge=False)

# --- table lamp on the left of the top ---
s.wash("M600,330 m-150,0 a150,130 0 1,0 300,0 a150,130 0 1,0 -300,0", "#f8de9a", .35, spread=20, blur=6, edge=False)  # glow
s.fill("M570,612 L630,612 L622,596 L578,596 Z", "#d9cbb3")
s.wash("M570,612 L630,612 L622,596 L578,596 Z", "#7c6a58", .6, spread=2)
s.ink_poly([(570, 612), (630, 612), (622, 596), (578, 596)], w=1.6)
s.ink([(600, 596), (600, 470)], w=2.4)
shade = [(540, 470), (660, 470), (636, 380), (564, 380)]
s.fill_poly(shade, "#fbf1d8")
s.wash_poly(shade, "#f1c76e", .55, spread=4)
s.ink_poly(shade, w=1.8)
s.hatch([(620, 470), (660, 470), (636, 380), (612, 380)], angle=72, gap=7, opacity=.35)

# --- the sheep, seen from behind, facing the wall ---
cx, cy = 870, 528
# shadow on the sideboard top
s.wash(f"M{cx},{612} m-120,0 a120,16 0 1,0 240,0 a120,16 0 1,0 -240,0", "#5d5a6e", .35, spread=4, edge=False)
# back legs (stubby, dark)
for lx in (cx - 46, cx + 30):
    leg = f"M{lx},590 L{lx+18},590 L{lx+18},612 Q{lx+9},618 {lx},612 Z"
    s.fill(leg, "#4a3f3a")
    s.wash(leg, "#3a302c", .8, spread=1)
# head behind the body (toward the wall) — wool cap only, face hidden
head_d = scallop(cx + 4, cy - 92, 56, 48, n=10, bump=.18)
s.fill(head_d, "#f7f3ea")
s.wash(head_d, "#d9d4c8", .45, spread=3)
s.curve(head_d, w=1.7)
# ears sticking out sideways
for sx in (-1, 1):
    ex = cx + 4 + sx * 74
    ear = ellipse_pts(ex, cy - 86, 30, 13, rot=sx * 14, n=28)
    s.fill_poly(ear, "#ecd6c4")
    s.wash_poly(ear, "#d9a99a", .65, spread=2)
    s.ink_poly(ear, w=1.6)
# fluffy body
body_d = scallop(cx, cy, 108, 82, n=16, bump=.17)
s.fill(body_d, "#faf7f0")
s.wash(body_d, "#dcd7cc", .40, spread=4)
s.curve(body_d, w=2.0)
# wool curls + side shading
for (ux, uy, r) in ((-50, -30, 14), (-8, -46, 12), (36, -24, 15), (-30, 14, 13), (20, 20, 12), (60, 8, 11), (-66, 2, 10)):
    s.curve(f"M{cx+ux-r},{cy+uy} a{r},{r*0.8} 0 1,1 {r*1.6},{r*0.5}", w=1.0, opacity=.55)
s.hatch([(cx + 50, cy - 70), (cx + 112, cy - 20), (cx + 104, cy + 50), (cx + 50, cy + 80)], angle=60, gap=8, opacity=.35)
# little tail tuft
tail_d = scallop(cx - 2, cy + 46, 20, 16, n=7, bump=.2)
s.fill(tail_d, "#fffdf8")
s.curve(tail_d, w=1.4)
# a ribbon around the neck, bow hidden at the front
s.curve(f"M{cx-70},{cy-62} Q{cx},{cy-40} {cx+74},{cy-60}", w=4.2, color="#c4536c", opacity=.85)

# --- low coffee table in the foreground with two mugs ---
CT = [(110, 1000), (760, 990), (720, 930), (150, 938)]
s.fill_poly(CT, "#efe2c8")
s.wash_poly(CT, "#8c6440", .55, spread=6)
s.ink_poly(CT, w=2.0)
s.wash_poly([(110, 1000), (760, 990), (760, 1018), (110, 1028)], "#5f4329", .6, spread=3)
s.ink([(110, 1028), (760, 1018)], w=1.8)
for (mx, my, col) in ((330, 978, "#8fb0d4"), (452, 974, "#e3a3b0")):
    body = [(mx - 26, my - 62), (mx + 26, my - 62), (mx + 24, my), (mx - 24, my)]
    s.fill_poly(body, "#f8f4ec")
    s.wash_poly(body, col, .75, spread=2)
    s.ink_poly(body, w=1.6)
    s.ink_poly(ellipse_pts(mx, my - 62, 26, 7, n=24), w=1.3)
    s.curve(f"M{mx+25},{my-48} C{mx+50},{my-50} {mx+50},{my-14} {mx+24},{my-14}", w=1.6)
    s.wash(f"M{mx-30},{my+2} L{mx+34},{my} L{mx+44},{my+8} L{mx-26},{my+10} Z", "#5d5a6e", .3, spread=3, edge=False)

if __name__ == "__main__":
    print(s.save(Path(__file__).resolve().parents[1] / "sheep-wall.jpg"))
