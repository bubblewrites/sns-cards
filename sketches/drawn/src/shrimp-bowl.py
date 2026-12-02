"""새우 까 주기 장면 — 「개복치도 편안한 연애를 한다」
남자친구의 두 손이 새우를 까서 친구 앞접시에 쌓아 주고 있고(친구 그릇엔 깐 새우가 수북),
아래쪽에서 내 손이 빈 앞접시를 은근슬쩍 밀어 넣으며 "내 것도 까줘".
얼굴은 그리지 않는다(손과 소매만)."""
import base64
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sketchkit import Sketch  # noqa: E402

HERE = Path(__file__).resolve().parent
s = Sketch(1500, 1100, seed=44)

SKIN, SKIN_SH = "#f1d2b8", "#d9a283"
SHRIMP, SHRIMP_DK = "#ef8a5a", "#cf5634"
PEELED, PEELED_ST = "#f8cdb8", "#ef9b78"


def ellipse_pts(cx, cy, rx, ry, rot=0, n=48, t0=0.0, t1=2 * math.pi):
    a = math.radians(rot)
    closed = abs(t1 - t0 - 2 * math.pi) < 1e-6
    out = []
    for i in range(n + (0 if closed else 1)):
        t = t0 + (t1 - t0) * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return out


def capsule(p1, p2, r1, r2=None, n=10):
    """Rounded stroke shape from p1 to p2 (finger, sleeve)."""
    r2 = r1 if r2 is None else r2
    (x1, y1), (x2, y2) = p1, p2
    a = math.atan2(y2 - y1, x2 - x1)
    pts = []
    for i in range(n + 1):  # cap around p2
        t = a - math.pi / 2 + math.pi * i / n
        pts.append((x2 + r2 * math.cos(t), y2 + r2 * math.sin(t)))
    for i in range(n + 1):  # cap around p1
        t = a + math.pi / 2 + math.pi * i / n
        pts.append((x1 + r1 * math.cos(t), y1 + r1 * math.sin(t)))
    return pts


def blob(pts, fill, wash, wash_op=.55, w=1.6, hatch=None):
    s.fill_poly(pts, fill)
    s.wash_poly(pts, wash, wash_op, spread=3)
    if hatch:
        s.hatch(pts, **hatch)
    s.ink_poly(pts, w=w)


# ---------------------------------------------------------------- shrimp
def shrimp(cx, cy, R, a0, a1, flip=False, peeled=False, scale=1.0):
    """Side-view shrimp curled along an arc (center cx,cy, radius R, from angle a0 head to a1 tail)."""
    N = 16
    top, bot, spine = [], [], []
    for i in range(N + 1):
        t = i / N
        ang = math.radians(a0 + (a1 - a0) * t)
        px, py = cx + R * math.cos(ang), cy + R * math.sin(ang)
        nx, ny = math.cos(ang), math.sin(ang)          # outward normal = dorsal side
        wd = (0.42 - 0.30 * t) * R * scale             # dorsal thickness
        wv = (0.30 - 0.22 * t) * R * scale             # ventral thickness
        if peeled:
            wd *= .9; wv *= .9
        top.append((px + nx * wd, py + ny * wd))
        bot.append((px - nx * wv, py - ny * wv))
        spine.append((px, py, nx, ny))
    body = top + bot[::-1]
    col = PEELED if peeled else SHRIMP
    s.fill_poly(body, "#fff4ec")
    s.wash_poly(body, col, .85, spread=3)
    s.wash_poly(top[2:] + [(p[0] - (p[0] - q[0]) * .45, p[1] - (p[1] - q[1]) * .45) for p, q in zip(top[2:], bot[2:])][::-1],
                PEELED_ST if peeled else SHRIMP_DK, .55, spread=2, edge=False)
    s.ink_poly(body, w=1.5)
    # segment bands
    for i in range(4 if not peeled else 2, N, 2):
        s.curve(f"M{top[i][0]:.1f},{top[i][1]:.1f} Q{(top[i][0]+bot[i][0])/2 + spine[i][2]*4:.1f},{(top[i][1]+bot[i][1])/2 + spine[i][3]*4:.1f} {bot[i][0]:.1f},{bot[i][1]:.1f}",
                w=.9, opacity=.6)
    # tail fan (3 lobes)
    ex, ey, enx, eny = spine[-1]
    tx, ty = -eny, enx                                  # tangent direction (continuing the curl)
    if a1 < a0:
        tx, ty = -tx, -ty
    L = R * .55 * scale
    fan = [top[-1]]
    for k, spread in enumerate((-0.75, -0.25, 0.25, 0.75)):
        ang = math.atan2(ty, tx) + spread * .9
        fan.append((ex + math.cos(ang) * L, ey + math.sin(ang) * L))
    fan.append(bot[-1])
    s.fill_poly(fan, "#fff4ec")
    s.wash_poly(fan, SHRIMP_DK, .9, spread=2)
    s.ink_poly(fan, w=1.3)
    for p in fan[2:4]:
        s.ink([(ex, ey), p], w=.8, opacity=.6, double=False)
    if peeled:
        return
    # head / carapace with rostrum
    hx, hy, hnx, hny = spine[0]
    hdx, hdy = hny, -hnx                                # direction pointing forward (away from the curl)
    if a1 < a0:
        hdx, hdy = -hdx, -hdy
    head = [top[0], (hx + hnx * R * .30 + hdx * R * .28, hy + hny * R * .30 + hdy * R * .28),
            (hx + hdx * R * .62 + hnx * R * .12, hy + hdy * R * .62 + hny * R * .12),   # rostrum tip
            (hx + hdx * R * .30 - hnx * R * .10, hy + hdy * R * .30 - hny * R * .10), bot[0]]
    s.fill_poly(head, "#fff4ec")
    s.wash_poly(head, SHRIMP, .9, spread=2)
    s.wash_poly(head[:3], SHRIMP_DK, .5, spread=2, edge=False)
    s.ink_poly(head, w=1.5)
    ex_, ey_ = hx + hdx * R * .22 + hnx * R * .14, hy + hdy * R * .22 + hny * R * .14
    s.wash(f"M{ex_:.1f},{ey_:.1f} m-4,0 a4,4 0 1,0 8,0 a4,4 0 1,0 -8,0", "#2a2522", .95, edge=False, spread=1, blur=.3)
    # antennae
    ax, ay = head[3]
    for k, (bend, length) in enumerate(((0.7, 1.15), (0.4, 1.0))):
        c1 = (ax + hdx * R * .8 - hnx * R * bend * .3, ay + hdy * R * .8 - hny * R * bend * .3)
        e = (ax + hdx * R * length + hnx * R * bend * .6, ay + hdy * R * length + hny * R * bend * .6)
        s.curve(f"M{ax:.1f},{ay:.1f} Q{c1[0]:.1f},{c1[1]:.1f} {e[0]:.1f},{e[1]:.1f}", w=.9, opacity=.75)
    # little legs on the ventral side
    for i in range(1, 8, 1):
        bx, by = bot[i]
        _, _, nx, ny = spine[i]
        s.ink([(bx, by), (bx - nx * R * .14 + hdx * 3, by - ny * R * .14 + hdy * 3)], w=.8, opacity=.6, double=False)


# ---------------------------------------------------------------- table (top-down-ish, close)
s.wash("M40,40 L1460,40 L1460,1060 L40,1060 Z", "#c99a6c", .55, spread=18)
for y in (190, 360, 560, 760, 950):                   # plank seams
    s.ink([(40, y), (1460, y + 6)], w=1.0, opacity=.45)
for y0 in (120, 280, 470, 660, 860, 1010):            # grain
    s.curve(f"M60,{y0} C400,{y0-14} 800,{y0+16} 1440,{y0-6}", w=.7, opacity=.25)

# glasses (top-left), seen from above: ellipses
for gx, gy in ((170, 150), (330, 110)):
    g = ellipse_pts(gx, gy, 58, 52)
    s.wash_poly([(x + 12, y + 16) for x, y in g], "#56607a", .25, spread=6, edge=False)
    s.fill_poly(g, "#edf2f4")
    s.wash_poly(ellipse_pts(gx, gy, 46, 41), "#b7cfda", .6, spread=3)
    s.ink_poly(g, w=1.6)
    s.ink_poly(ellipse_pts(gx, gy, 46, 41), w=.9, opacity=.5)
    s.curve(f"M{gx-30},{gy-18} q10,-12 26,-14", w=1.2, color="#ffffff", opacity=.9)

# ---------------------------------------------------------------- platter of whole shrimp (top center)
PX, PY = 700, 300
plate = ellipse_pts(PX, PY, 330, 170)
s.wash_poly([(x + 18, y + 22) for x, y in plate], "#56607a", .28, spread=10, edge=False)
s.fill_poly(plate, "#f7f4ee")
s.wash_poly(plate, "#cfd9e3", .35, spread=4)
s.ink_poly(plate, w=1.9)
s.ink_poly(ellipse_pts(PX, PY, 285, 135), w=1.0, opacity=.5)
for (x, y, R, a0, a1) in [(520, 250, 62, 200, 470), (650, 210, 64, 190, 460), (790, 230, 62, 210, 480),
                         (900, 300, 58, 230, 500), (590, 360, 60, 180, 450), (740, 360, 62, 200, 470)]:
    shrimp(x, y, R, a0 - 360 if a0 > 360 else a0, a1 - 360 if a1 > 360 else a1)
# lemon wedges
for lx, ly, rot in ((430, 330, -20), (960, 210, 25)):
    w = ellipse_pts(lx, ly, 40, 20, rot=rot, n=20, t0=math.pi, t1=2 * math.pi)
    s.fill_poly(w, "#fbf3c8")
    s.wash_poly(w, "#f2d35c", .9, spread=2)
    s.ink_poly(w, w=1.2)

# ---------------------------------------------------------------- his hands peeling a shrimp (upper right)
SLV, SLV_DK = "#46577a", "#2f3d5a"
# sleeves coming in from the top-right edge
sl1 = capsule((1290, -40), (1150, 250), 62, 54)
sl2 = capsule((1500, 120), (1330, 330), 62, 54)
for sl in (sl1, sl2):
    blob(sl, "#dfe4ee", SLV, .85, hatch=dict(angle=60, gap=10, opacity=.35))
# cuffs
for (c, a) in (((1150, 250), 60), ((1330, 330), 40)):
    s.ink(ellipse_pts(c[0], c[1], 54, 22, rot=a, n=16, t0=0, t1=math.pi), w=1.6)

# left hand (holding the shrimp's tail end)
palm1 = ellipse_pts(1130, 300, 58, 48, rot=60)
blob(palm1, "#fbefe6", SKIN, .8)
for (a, b, r) in (((1105, 330), (1085, 372), 13), ((1125, 340), (1112, 388), 13), ((1145, 342), (1140, 386), 12)):
    blob(capsule(a, b, r), "#fbefe6", SKIN, .8, w=1.3)
blob(capsule((1090, 300), (1060, 352), 15, 13), "#fbefe6", SKIN, .85, w=1.3)    # thumb
# right hand (pulling the shell off)
palm2 = ellipse_pts(1300, 382, 58, 48, rot=40)
blob(palm2, "#fbefe6", SKIN, .8)
for (a, b, r) in (((1268, 410), (1238, 446), 13), ((1288, 420), (1266, 462), 13), ((1308, 424), (1294, 466), 12)):
    blob(capsule(a, b, r), "#fbefe6", SKIN, .8, w=1.3)
blob(capsule((1258, 380), (1222, 420), 15, 13), "#fbefe6", SKIN, .85, w=1.3)    # thumb
# the shrimp being peeled, held between the hands: half shell, half pink
shrimp(1160, 450, 46, 200, 390, peeled=True, scale=1.35)
shell = [(1196, 418), (1232, 410), (1250, 436), (1222, 452), (1200, 444)]
s.wash_poly(shell, SHRIMP, .9, spread=2)
s.ink_poly(shell, w=1.2)
s.curve("M1206,424 q10,8 6,22 M1220,418 q10,8 8,24", w=.8, opacity=.6)

# ---------------------------------------------------------------- friend's bowl, piled with peeled shrimp (right middle)
def bowl(cx, cy, rx, ry, rot=0, inner="#eef2f5"):
    rim = ellipse_pts(cx, cy, rx, ry, rot=rot)
    s.wash_poly([(x + 14, y + 18) for x, y in rim], "#56607a", .30, spread=8, edge=False)
    s.fill_poly(rim, "#fbfaf6")
    s.wash_poly(ellipse_pts(cx, cy, rx * .86, ry * .84, rot=rot), "#cfdbe6", .45, spread=3)
    s.ink_poly(rim, w=1.8)
    s.ink_poly(ellipse_pts(cx, cy, rx * .86, ry * .84, rot=rot), w=1.0, opacity=.55)
    s.ink_poly(ellipse_pts(cx, cy, rx * .93, ry * .92, rot=rot), w=.9, color="#3f5f8a", opacity=.55)   # blue rim line
    crescent = ellipse_pts(cx, cy, rx * .84, ry * .82, rot=rot, n=20, t0=math.pi * .95, t1=math.pi * 1.75) + \
        ellipse_pts(cx + rx * .10, cy + ry * .12, rx * .70, ry * .66, rot=rot, n=20, t0=math.pi * 1.75, t1=math.pi * .95 + 0.0001)[::-1][:0]
    inner_sh = ellipse_pts(cx, cy, rx * .84, ry * .82, rot=rot, n=20, t0=math.pi * .9, t1=math.pi * 1.8) + \
        ellipse_pts(cx + rx * .12, cy + ry * .14, rx * .74, ry * .70, rot=rot, n=20, t0=math.pi * .9, t1=math.pi * 1.8)[::-1]
    s.wash_poly(inner_sh, "#8fa3b8", .35, spread=3, edge=False)
    s.ink_poly(ellipse_pts(cx + rx * .05, cy + ry * .07, rx * .32, ry * .28, rot=rot), w=.8, opacity=.35)   # foot ring seen through
    return rim


bowl(1150, 690, 150, 118)
for (x, y, R, a0, a1) in [(1085, 650, 36, 200, 420), (1185, 640, 36, 210, 430), (1205, 730, 34, 180, 400),
                         (1095, 740, 34, 190, 410), (1150, 692, 36, 220, 440)]:
    shrimp(x, y, R, a0, a1, peeled=True, scale=1.45)

# shells on a small saucer (bottom right)
sauc = ellipse_pts(1290, 960, 110, 60)
s.fill_poly(sauc, "#f6f3ec"); s.wash_poly(sauc, "#d5dde6", .4, spread=3); s.ink_poly(sauc, w=1.5)
for (x, y, r) in ((1250, 950, 10), (1290, 940, -20), (1320, 970, 30), (1270, 978, 60), (1330, 940, -50)):
    sh = ellipse_pts(x, y, 26, 18, rot=r, n=12, t0=math.pi, t1=2 * math.pi) + ellipse_pts(x, y + 4, 18, 9, rot=r, n=8, t0=2 * math.pi, t1=math.pi)
    s.wash_poly(sh, SHRIMP, .85, spread=2)
    s.ink_poly(sh, w=1.0)
    s.ink(ellipse_pts(x, y - 2, 10, 14, rot=r + 90, n=6, t0=-.6, t1=.6), w=.7, opacity=.5, double=False)

# ---------------------------------------------------------------- my empty bowl, slid forward by my hand (bottom left)
BX, BY = 560, 700
bowl(BX, BY, 150, 118, rot=-6)
# motion lines behind the bowl
for k, (x0, y0) in enumerate(((430, 860), (470, 880), (510, 892))):
    s.ink([(x0, y0), (x0 - 40 + k * 4, y0 + 46)], w=1.4, opacity=.6, double=False)
s.curve("M420,640 q-22,30 -14,62 M400,610 q-30,40 -20,88", w=1.3, opacity=.55)
# my sleeve (cream knit) from the bottom edge
sl3 = capsule((520, 1140), (600, 905), 66, 58)
blob(sl3, "#fbf6ec", "#e7d7bb", .9, hatch=dict(angle=-70, gap=9, opacity=.25))
s.ink(ellipse_pts(600, 905, 58, 22, rot=-18, n=16, t0=math.pi, t1=2 * math.pi), w=1.6)   # cuff
# my hand: palm behind the bowl, fingertips on the rim, pushing
palm3 = ellipse_pts(612, 860, 62, 48, rot=-20)
blob(palm3, "#fbefe6", SKIN, .8)
for (a, b, r) in (((572, 836), (556, 800), 14), ((600, 826), (592, 786), 14), ((628, 826), (626, 788), 13), ((652, 836), (658, 804), 12)):
    blob(capsule(a, b, r), "#fbefe6", SKIN, .8, w=1.3)
blob(capsule((670, 870), (712, 846), 15, 13), "#fbefe6", SKIN, .85, w=1.3)        # thumb
s.ink([(560, 868), (600, 878)], w=.8, opacity=.5, double=False)                    # knuckle crease

# ---------------------------------------------------------------- speech bubble: "내 것도 까줘"
font = base64.b64encode((HERE / "fonts" / "gaegu-korean-700-normal.woff2").read_bytes()).decode()
bub = "M120,470 C120,420 170,392 260,392 C350,392 400,420 400,470 C400,520 350,548 270,548 L250,600 L238,546 C168,540 120,516 120,470 Z"
s.fill(bub, "#fffdf8")
s.curve(bub, w=2.2)
s.layers.append(
    f'<style>@font-face{{font-family:Gaegu;src:url(data:font/woff2;base64,{font}) format("woff2");}}</style>'
    '<text x="260" y="486" text-anchor="middle" font-family="Gaegu" font-weight="700" font-size="52" fill="#2a2522">내 것도 까줘</text>')

if __name__ == "__main__":
    print(s.save(Path(__file__).resolve().parents[1] / "shrimp-bowl.jpg"))
