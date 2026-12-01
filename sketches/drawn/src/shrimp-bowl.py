"""저녁 식당 테이블: 새우 한 접시와 앞접시 두 개, 그중 하나가 슬쩍 앞으로 밀려 나온 장면 — 「개복치도 편안한 연애를 한다」
'삐치지 않고 "내 것도 까줘" 은근슬쩍 그릇을 내밀 수는 있을 것 같다.'"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sketchkit import Sketch  # noqa: E402

s = Sketch(1500, 1100, seed=44)


def ellipse_pts(cx, cy, rx, ry, rot=0, n=48, t0=0, t1=2 * math.pi):
    a = math.radians(rot)
    out = []
    for i in range(n + (0 if t1 - t0 >= 2 * math.pi - 1e-6 else 1)):
        t = t0 + (t1 - t0) * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return out


# --- warm wall + window strip ---
s.wash("M60,60 L1440,60 L1440,560 L60,560 Z", "#ecd9bd", .5, spread=24)
s.wash("M60,60 L1440,60 L1440,180 L60,180 Z", "#c99a6a", .25, spread=26, blur=3)
# wooden wainscot
s.wash("M60,430 L1440,430 L1440,560 L60,560 Z", "#a87b52", .45, spread=10)
s.ink([(60, 430), (1440, 430)], w=1.8)
for x in range(140, 1440, 120):
    s.ink([(x, 434), (x, 556)], w=.9, opacity=.45, double=False)
# pendant lamp
s.ink([(750, 60), (750, 180)], w=1.4)
lamp = [(690, 250), (810, 250), (775, 180), (725, 180)]
s.fill_poly(lamp, "#f3e3c4")
s.wash_poly(lamp, "#d9a35c", .6, spread=4)
s.ink_poly(lamp, w=1.8)
s.wash("M750,262 m-150,0 a150,90 0 1,0 300,0 a150,90 0 1,0 -300,0", "#f7d58a", .35, edge=False, spread=30, blur=6)
s.ink(ellipse_pts(750, 250, 60, 9, n=24), w=1.2)

# --- table (perspective) ---
T = [(90, 1000), (1410, 1000), (1300, 540), (200, 540)]   # front-left, front-right, back-right, back-left
s.wash_poly(T, "#c49466", .55, spread=10)
s.ink_poly(T, w=2.0)
s.hatch([(90, 1000), (1410, 1000), (1400, 1030), (100, 1030)], angle=-80, gap=6)
s.ink([(90, 1000), (100, 1030), (1400, 1030), (1410, 1000)], w=1.8)
for y in (640, 760, 880):  # wood grain
    s.ink([(220 - (y - 540) * .22, y), (1280 + (y - 540) * .22, y)], w=.7, opacity=.3, double=False)

# --- two glasses at the back ---
for gx in (430, 1080):
    g = [(gx - 34, 520), (gx + 34, 520), (gx + 28, 640), (gx - 28, 640)]
    s.fill_poly(g, "#eef1f2")
    s.wash_poly([(gx - 31, 575), (gx + 31, 575), (gx + 28, 640), (gx - 28, 640)], "#bcd2dc", .55, spread=3)
    s.ink_poly(g, w=1.6)
    s.ink(ellipse_pts(gx, 520, 34, 7, n=20), w=1.1)
    s.ink([(gx - 18, 530), (gx - 15, 620)], w=.8, opacity=.4, double=False)
    s.wash(f"M{gx-30},646 L{gx+40},640 L{gx+60},652 L{gx-20},660 Z", "#56607a", .22, spread=4, edge=False)

# --- big oval platter with shrimp ---
PX, PY = 750, 720
plate = ellipse_pts(PX, PY, 300, 92)
s.wash_poly([(p[0] + 14, p[1] + 16) for p in plate], "#56607a", .25, spread=8, edge=False)
s.fill_poly(plate, "#f6f2ea")
s.wash_poly(plate, "#c8d4e0", .30, spread=4)
s.ink_poly(plate, w=1.8)
s.ink_poly(ellipse_pts(PX, PY - 2, 250, 70), w=.9, opacity=.5)


def shrimp(cx, cy, size, rot, peeled=False):
    """Curled shrimp seen from above: thick back tapering to a fanned tail, segment lines."""
    a = math.radians(rot)
    R = lambda x, y: (cx + (x * math.cos(a) - y * math.sin(a)) * size,  # noqa: E731
                      cy + (x * math.sin(a) + y * math.cos(a)) * size)
    degs = list(range(150, 391, 15))            # open C: head at 150deg, tail at 390deg
    n = len(degs) - 1
    outer, inner = [], []
    for k, d in enumerate(degs):
        t = math.radians(d)
        th = 0.62 - 0.38 * (k / n)              # body thickness tapers toward the tail
        outer.append(R(math.cos(t), math.sin(t) * .85))
        inner.append(R(math.cos(t) * (1 - th), math.sin(t) * .85 * (1 - th)))
    head = R(math.cos(math.radians(150)) * .7, math.sin(math.radians(150)) * .6 - .05)
    body = [head] + outer + inner[::-1]
    col, deep = ("#f6b9a0", "#ec9274") if peeled else ("#f08c5e", "#d65a3a")
    s.fill_poly(body, "#fbefe6")
    s.wash_poly(body, col, .85, spread=3)
    s.wash_poly(outer[:7] + inner[:7][::-1], deep, .35, spread=2, edge=False)   # darker back
    s.ink_poly(body, w=1.4)
    for k in range(2, n, 2):                    # shell segments
        s.ink([outer[k], inner[k]], w=.8, opacity=.55, double=False)
    o, i = outer[-1], inner[-1]                 # tail fan
    t = math.radians(degs[-1])
    tip1 = R(math.cos(t) + .55, math.sin(t) * .85 + .25)
    tip2 = R(math.cos(t) + .25, math.sin(t) * .85 + .55)
    fan = [o, tip1, R(math.cos(t) + .5, math.sin(t) * .85 + .5), tip2, i]
    s.wash_poly(fan, deep, .85, spread=2)
    s.ink_poly(fan, w=1.2)
    if not peeled:                              # feelers
        h = head
        s.curve(f"M{h[0]:.1f},{h[1]:.1f} q{-1.0*size:.1f},{-.7*size:.1f} {-1.7*size:.1f},{-.2*size:.1f}", w=.9, opacity=.7)
        s.curve(f"M{h[0]:.1f},{h[1]:.1f} q{-.7*size:.1f},{-1.1*size:.1f} {-1.4*size:.1f},{-1.1*size:.1f}", w=.9, opacity=.7)


def bowl(cx, cy, rx, ry, rot=0):
    """Small rice-style bowl: rim ellipse + rounded wall below + foot."""
    depth = 46
    rim = ellipse_pts(cx, cy, rx, ry, rot=rot)
    wall = ellipse_pts(cx, cy, rx, ry, rot=rot, n=24, t0=0, t1=math.pi)  # front half of rim (left->right reversed)
    belly = [(cx + rx * .62, cy + depth), (cx - rx * .62, cy + depth)]
    side = wall + [(cx - rx * .92, cy + depth * .55), (cx - rx * .6, cy + depth), (cx + rx * .6, cy + depth), (cx + rx * .92, cy + depth * .55)]
    s.wash(f"M{cx - rx * .7 + 14},{cy + depth + 4} a{rx * .8},{ry * .7} 0 1,0 {rx * 1.6},0 a{rx * .8},{ry * .7} 0 1,0 {-rx * 1.6},0", "#56607a", .28, spread=6, edge=False)
    s.fill_poly(side, "#f7f4ee")
    s.wash_poly(side, "#9fb3c8", .35, spread=3)
    s.ink(wall[::-1][:1] + [(cx - rx * .92, cy + depth * .55), (cx - rx * .6, cy + depth), (cx + rx * .6, cy + depth), (cx + rx * .92, cy + depth * .55)] + wall[:1], w=1.6)
    s.ink([(cx - rx * .75, cy + depth * .45), (cx + rx * .75, cy + depth * .45)], w=1.0, color="#3f5f8a", opacity=.6)  # blue band
    s.fill_poly(rim, "#fbfaf6")
    s.wash_poly(ellipse_pts(cx, cy + 3, rx * .9, ry * .75, rot=rot), "#d7dee6", .45, spread=3)
    s.ink_poly(rim, w=1.6)


for (x, y, sz, r) in [(560, 712, 42, 20), (640, 690, 40, -10), (720, 728, 44, 35), (800, 694, 40, 5),
                      (880, 724, 42, -25), (950, 700, 38, 15), (680, 760, 38, 60), (840, 758, 40, -40)]:
    shrimp(x, y, sz, r)
# a few lemon wedges
for lx, ly in ((520, 752), (990, 742)):
    w = [(lx - 26, ly), (lx + 26, ly - 6), (lx, ly - 24)]
    s.wash_poly(w, "#f2d35c", .85, spread=2)
    s.ink_poly(w, w=1.1)

# --- left bowl (stays put): one peeled shrimp in it, shells beside ---
bowl(340, 860, 100, 30)
shrimp(338, 858, 22, 15, peeled=True)
for sx, sy in ((470, 930), (494, 916), (482, 946)):   # shells
    s.wash(f"M{sx},{sy} q14,-10 26,0 q-12,10 -26,0 Z", "#e7835a", .7, spread=2)
    s.curve(f"M{sx},{sy} q14,-10 26,0 q-12,10 -26,0 Z", w=.9)

# --- right bowl: empty, nudged forward toward the platter ---
bowl(1100, 860, 100, 30)
for k, (x0, y0) in enumerate(((1225, 918), (1238, 892), (1232, 866))):
    s.ink([(x0, y0), (x0 + 50 - k * 6, y0 + 8)], w=1.2, opacity=.6, double=False)
s.curve("M990,820 q-14,-18 -6,-34 M974,828 q-20,-12 -20,-30", w=1.1, opacity=.55)

# --- chopsticks ---
s.ink([(150, 980), (250, 760)], w=2.2); s.ink([(166, 984), (264, 766)], w=1.8)
s.ink([(1300, 980), (1390, 760)], w=2.2); s.ink([(1318, 984), (1404, 768)], w=1.8)

if __name__ == "__main__":
    print(s.save(Path(__file__).resolve().parents[1] / "shrimp-bowl.jpg"))
