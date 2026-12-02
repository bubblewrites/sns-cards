"""셋이 앉은 둥근 식탁을 위에서 본 장면 — 「개복치도 편안한 연애를 한다」
가운데 통새우 한 접시, 자리마다 잔 하나·앞접시 하나(잔 3개 = 3명).
오른쪽 위(남자친구) 접시엔 새우 껍질·머리만, 왼쪽 위(친구) 접시엔 깐 새우만 수북,
아래(나) 접시는 비어 있고 가운데 쪽으로 슬쩍 밀려 나와 있다. 사람·손은 그리지 않는다."""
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



W, H = 1500, 1100
CX, CY, TR = 750, 520, 395            # round table

# ---------------------------------------------------------------- floor + chairs
s.wash(f"M40,40 L{W-40},40 L{W-40},{H-40} L40,{H-40} Z", "#d9c8ae", .5, spread=20)
for x in range(40, W - 40, 150):      # floor boards
    s.ink([(x, 40), (x + 4, H - 40)], w=.8, opacity=.25, double=False)


def seat_xy(deg, r):
    a = math.radians(deg)
    return CX + r * math.cos(a), CY + r * math.sin(a)


SEATS = {"bf": -30, "friend": 210, "me": 90}   # degrees (screen coords: 90 = bottom)
for deg in SEATS.values():
    x, y = seat_xy(deg, TR + 28)
    seat = ellipse_pts(x, y, 120, 70, rot=deg + 90)
    s.wash_poly([(a + 10, b + 12) for a, b in seat], "#56607a", .25, spread=8, edge=False)
    s.fill_poly(seat, "#efe6d6")
    s.wash_poly(seat, "#8a6a4a", .65, spread=4)
    s.ink_poly(seat, w=1.6)
    bx, by = seat_xy(deg, TR + 92)  # chair back rail
    back = ellipse_pts(bx, by, 130, 22, rot=deg + 90)
    s.fill_poly(back, "#efe6d6")
    s.wash_poly(back, "#6f533a", .75, spread=3)
    s.ink_poly(back, w=1.6)

# ---------------------------------------------------------------- table top
table = ellipse_pts(CX, CY, TR, TR, n=72)
s.wash_poly([(x + 16, y + 20) for x, y in table], "#56607a", .30, spread=12, edge=False)
s.fill_poly(table, "#f2e6d4")
s.wash_poly(table, "#c49466", .6, spread=8)
s.ink_poly(table, w=2.2)
s.ink_poly(ellipse_pts(CX, CY, TR - 14, TR - 14, n=72), w=.9, opacity=.45)
for k in range(-3, 4):                # wood grain
    y = CY + k * 105
    half = math.sqrt(max(0, (TR - 30) ** 2 - (y - CY) ** 2))
    s.curve(f"M{CX-half:.0f},{y} C{CX-half/3:.0f},{y-10} {CX+half/3:.0f},{y+12} {CX+half:.0f},{y-4}", w=.7, opacity=.25)


def plate(x, y, r):
    pts = ellipse_pts(x, y, r, r, n=40)
    s.wash_poly([(a + 10, b + 13) for a, b in pts], "#56607a", .28, spread=6, edge=False)
    s.fill_poly(pts, "#fbfaf6")
    s.wash_poly(ellipse_pts(x, y, r * .78, r * .78, n=36), "#d3dde7", .45, spread=3)
    s.ink_poly(pts, w=1.7)
    s.ink_poly(ellipse_pts(x, y, r * .78, r * .78, n=36), w=.9, opacity=.5)
    s.ink_poly(ellipse_pts(x, y, r * .9, r * .9, n=36), w=.8, color="#3f5f8a", opacity=.5)


def glass(x, y, fill="#e9c46a"):
    g = ellipse_pts(x, y, 40, 40, n=30)
    s.wash_poly([(a + 9, b + 12) for a, b in g], "#56607a", .25, spread=5, edge=False)
    s.fill_poly(g, "#eef3f5")
    s.wash_poly(ellipse_pts(x, y, 31, 31, n=26), fill, .55, spread=3)
    s.ink_poly(g, w=1.5)
    s.ink_poly(ellipse_pts(x, y, 31, 31, n=26), w=.8, opacity=.5)
    s.curve(f"M{x-20},{y-14} q8,-10 20,-12", w=1.3, color="#ffffff", opacity=.9)


def chopsticks(x, y, deg):
    a = math.radians(deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    for o in (-7, 7):
        p1 = (x - ux * 95 + vx * o, y - uy * 95 + vy * o)
        p2 = (x + ux * 95 + vx * o * .6, y + uy * 95 + vy * o * .6)
        s.ink([p1, p2], w=2.0)
    rest = ellipse_pts(x - ux * 60, y - uy * 60, 16, 8, rot=deg + 90, n=12)
    s.fill_poly(rest, "#eef0f2"); s.ink_poly(rest, w=1.1)


# ---------------------------------------------------------------- centre platter of whole shrimp
plat = ellipse_pts(CX, CY, 150, 150, n=56)
s.wash_poly([(x + 14, y + 18) for x, y in plat], "#56607a", .3, spread=8, edge=False)
s.fill_poly(plat, "#f7f4ee")
s.wash_poly(ellipse_pts(CX, CY, 124, 124, n=50), "#cfd9e3", .4, spread=4)
s.ink_poly(plat, w=1.9)
s.ink_poly(ellipse_pts(CX, CY, 124, 124, n=50), w=1.0, opacity=.5)
for (dx, dy, R, a0) in [(-55, -50, 38, 190), (35, -62, 38, 230), (70, 15, 36, 260),
                        (5, 62, 38, 300), (-62, 40, 36, 150)]:
    shrimp(CX + dx, CY + dy, R, a0, a0 + 230)
for (dx, dy, rot) in ((-108, -20, 70), (98, 80, -30)):
    w_ = ellipse_pts(CX + dx, CY + dy, 30, 15, rot=rot, n=16, t0=math.pi, t1=2 * math.pi)
    s.fill_poly(w_, "#fbf3c8"); s.wash_poly(w_, "#f2d35c", .9, spread=2); s.ink_poly(w_, w=1.1)

# ---------------------------------------------------------------- three place settings
PR, PD = 98, 262            # plate radius, distance from centre
for who, deg in SEATS.items():
    off = 40 if who == "me" else 0                       # my plate nudged toward the middle
    px, py = seat_xy(deg, PD - off)
    gx, gy = seat_xy(deg - 24, PD + 40)
    glass(gx, gy, "#e9c46a")
    cx_, cy_ = seat_xy(deg + 22, PD + 25)
    chopsticks(cx_, cy_, deg + 90 + 15)
    plate(px, py, PR)
    if who == "bf":
        # shells only: shrimp heads with feelers, empty curled shell strips, tail fans
        def shell_head(hx, hy, rot, L=40):
            a = math.radians(rot)
            ux, uy = math.cos(a), math.sin(a)
            vx, vy = -uy, ux
            P = lambda f, g: (hx + ux * f * L + vx * g * L, hy + uy * f * L + vy * g * L)  # noqa: E731
            body = [P(-.55, .38), P(.05, .42), P(.45, .22), P(.95, .06), P(.5, -.02), P(.45, -.24),
                    P(.05, -.40), P(-.55, -.34), P(-.62, 0)]
            s.fill_poly(body, "#fff4ec"); s.wash_poly(body, SHRIMP, .92, spread=2)
            s.wash_poly(body[:4] + [P(.1, .1), P(-.5, .12)], SHRIMP_DK, .5, spread=2, edge=False)
            s.ink_poly(body, w=1.3)
            e = P(.3, .12)
            s.wash(f"M{e[0]:.1f},{e[1]:.1f} m-3.5,0 a3.5,3.5 0 1,0 7,0 a3.5,3.5 0 1,0 -7,0", "#2a2522", .95, edge=False, spread=1, blur=.3)
            for g, c in ((.25, 1.0), (-.2, .7)):
                p0, p1, p2 = P(.55, g * .3), P(1.3, g + .3), P(1.9, g * 2.2)
                s.curve(f"M{p0[0]:.1f},{p0[1]:.1f} Q{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}", w=.85, opacity=.75)
            for k in range(4):  # legs
                q0 = P(-.3 + k * .15, -.34 + k * .02); q1 = P(-.36 + k * .15, -.62)
                s.ink([q0, q1], w=.8, opacity=.6, double=False)

        def shell_strip(sx, sy, r, a0, a1):
            outer = ellipse_pts(sx, sy, r, r, n=12, t0=math.radians(a0), t1=math.radians(a1))
            inner = ellipse_pts(sx, sy, r * .62, r * .62, n=12, t0=math.radians(a0), t1=math.radians(a1))[::-1]
            band = outer + inner
            s.fill_poly(band, "#fff4ec"); s.wash_poly(band, SHRIMP, .8, spread=2); s.ink_poly(band, w=1.0)
            for k in range(2, 12, 3):
                s.ink([outer[k], inner[11 - k]], w=.7, opacity=.5, double=False)

        def tail_fan(tx, ty, rot, L=22):
            a = math.radians(rot)
            fan = [(tx, ty)]
            for sp in (-.55, -.18, .18, .55):
                fan.append((tx + math.cos(a + sp) * L, ty + math.sin(a + sp) * L))
            s.fill_poly(fan, "#fff4ec"); s.wash_poly(fan, SHRIMP_DK, .9, spread=2); s.ink_poly(fan, w=1.0)
            for q in fan[2:4]:
                s.ink([(tx, ty), q], w=.6, opacity=.5, double=False)

        shell_strip(px - 30, py + 30, 26, 200, 420)
        shell_strip(px + 34, py + 36, 24, 160, 380)
        shell_strip(px + 44, py - 46, 22, 90, 300)
        for (dx, dy, rot) in ((-62, 30, 200), (62, 0, 20), (-10, 66, 90)):
            tail_fan(px + dx, py + dy, rot)
        for (dx, dy, rot) in ((-42, -40, 200), (22, -14, -35), (-38, 8, 140)):
            shell_head(px + dx, py + dy, rot, L=44)
    elif who == "friend":
        for (dx, dy, R, a0) in ((-28, -22, 28, 200), (24, -26, 28, 250), (-26, 26, 27, 150), (26, 22, 27, 300), (0, 0, 28, 220)):
            shrimp(px + dx * 1.1, py + dy * 1.1, R * 1.1, a0, a0 + 220, peeled=True, scale=1.4)

if __name__ == "__main__":
    print(s.save(Path(__file__).resolve().parents[1] / "shrimp-bowl.jpg"))
