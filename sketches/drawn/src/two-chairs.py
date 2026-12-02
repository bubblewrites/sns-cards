"""해 질 녘 창가, 나란히 놓인 안락의자 두 개 — 「타인의 기분을 짊어지지 않기」
'결국 각자의 온도는 각자가 품고 살아가는 법.'
왼쪽 의자: 담요와 식은 머그(김 없음) / 오른쪽 의자: 김 나는 머그 / 사이 협탁: 비타민 병과 핫팩.
사람·손·얼굴·간판 없음. 창밖은 이름 없는 도시 지붕선."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sketchkit import Sketch  # noqa: E402

s = Sketch(1500, 1020, seed=47)
R = s.r


def ellipse_pts(cx, cy, rx, ry, n=40):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def rrect(x0, y0, x1, y1, r):
    return (f"M{x0+r},{y0} L{x1-r},{y0} Q{x1},{y0} {x1},{y0+r} L{x1},{y1-r} Q{x1},{y1} {x1-r},{y1} "
            f"L{x0+r},{y1} Q{x0},{y1} {x0},{y1-r} L{x0},{y0+r} Q{x0},{y0} {x0+r},{y0} Z")


# ---------------- wall ----------------
s.wash("M60,60 L1440,60 L1440,700 L60,700 Z", "#e6dccb", .5, spread=24)

# ---------------- window with dusk city ----------------
W0, W1, H0, H1 = 400, 1100, 110, 520
s.wash(f"M{W0},{H0} L{W1},{H0} L{W1},{H1} L{W0},{H1} Z", "#f0b98a", .55, spread=10, blur=2)
s.wash(f"M{W0},{H0} L{W1},{H0} L{W1},{H0+170} L{W0},{H0+170} Z", "#8fa3c8", .5, spread=18, blur=3)
s.wash(f"M{W0},{H0+130} L{W1},{H0+130} L{W1},{H0+260} L{W0},{H0+260} Z", "#e7948c", .28, spread=22, blur=4)
# far skyline (lighter) then near buildings (darker) with lit windows
x = W0
far = []
while x < W1:
    w = R.randint(40, 90); h = R.randint(150, 230)
    far.append((x, H1 - h, x + w))
    x += w
for (a, top, b) in far:
    s.wash(f"M{a},{top} L{b},{top} L{b},{H1} L{a},{H1} Z", "#8a86a3", .35, spread=4, edge=False)
x = W0
while x < W1:
    w = R.randint(55, 120); h = R.randint(70, 170)
    top = H1 - h
    s.wash(f"M{x},{top} L{x+w},{top} L{x+w},{H1} L{x},{H1} Z", "#5c5a78", .55, spread=4)
    s.ink([(x, top), (x + w, top)], w=1.0, opacity=.55, double=False)
    s.ink([(x + w, top), (x + w, H1)], w=.9, opacity=.45, double=False)
    for wy in range(top + 14, H1 - 10, 22):
        for wx in range(x + 10, x + w - 12, 18):
            if R.random() < .35:
                s.wash(f"M{wx},{wy} L{wx+8},{wy} L{wx+8},{wy+10} L{wx},{wy+10} Z", "#f6d27c", .9, edge=False, spread=1, blur=.4)
    if R.random() < .4:  # rooftop water tank / antenna
        cx = x + w * R.uniform(.3, .7)
        s.ink([(cx, top), (cx, top - R.randint(14, 30))], w=1.0, opacity=.6, double=False)
    x += w
# frame, mullions, sill
for a, b in [((W0, H0), (W1, H0)), ((W1, H0), (W1, H1)), ((W1, H1), (W0, H1)), ((W0, H1), (W0, H0))]:
    s.ink([a, b], w=2.6)
for mx in (633, 867):
    s.ink([(mx, H0), (mx, H1)], w=2.2)
    s.ink([(mx + 9, H0), (mx + 9, H1)], w=1.2, opacity=.7)
s.ink([(W0, 300), (W1, 300)], w=1.6)
s.fill(f"M{W0-30},{H1} L{W1+30},{H1} L{W1+44},{H1+22} L{W0-44},{H1+22} Z", "#efe8da")
s.ink_poly([(W0 - 30, H1), (W1 + 30, H1), (W1 + 44, H1 + 22), (W0 - 44, H1 + 22)], w=1.8)
s.hatch([(W0 - 44, H1 + 22), (W1 + 44, H1 + 22), (W1 + 40, H1 + 38), (W0 - 40, H1 + 38)], angle=-80, gap=5, opacity=.5)

# ---------------- curtains ----------------
for (c0, c1, side) in ((300, 410, -1), (1090, 1200, 1)):
    d = f"M{c0},86 L{c1},86 Q{c1 + side*6},400 {c1 + side*-10},690 L{c0 + side*-14},690 Q{c0 - side*4},400 {c0},86 Z"
    s.fill(d, "#efe6d6")
    s.wash(d, "#b7a3c4", .55, spread=6)
    s.curve(d, w=1.8)
    for k in range(1, 4):
        fx = c0 + (c1 - c0) * k / 4
        s.curve(f"M{fx},92 Q{fx + R.uniform(-8, 8)},380 {fx + side*-6 + R.uniform(-6, 6)},684", w=1.0, opacity=.55)
    s.hatch([(c0 + (c1 - c0) * .62, 90), (c1, 90), (c1 + side*-10, 688), (c0 + (c1 - c0) * .6, 688)], angle=82, gap=7, opacity=.35)
s.ink([(270, 82), (1230, 82)], w=3.0)
for rx in (290, 1210):
    s.wash(f"M{rx},82 m-9,0 a9,9 0 1,0 18,0 a9,9 0 1,0 -18,0", "#6b5a4c", .9, spread=1)

# ---------------- floor, baseboard, rug ----------------
s.wash("M60,700 L1440,700 L1440,1040 L60,1040 Z", "#bf9467", .5, spread=14)
for y, off in ((760, 0), (840, -4), (930, -8), (1010, -10)):
    s.ink([(70, y), (1430, y + off)], w=.8, opacity=.32, double=False)
for k in range(9):  # board joints
    bx = 120 + k * 150 + R.randint(-30, 30)
    by = R.choice((760, 840, 930))
    s.ink([(bx, by), (bx + 3, by + (80 if by < 930 else 78))], w=.7, opacity=.3, double=False)
s.fill("M60,682 L1440,682 L1440,702 L60,702 Z", "#efe7d6")
s.ink([(60, 682), (1440, 682)], w=1.6)
s.ink([(60, 702), (1440, 702)], w=1.8)
rug = ellipse_pts(760, 850, 640, 78, n=60)
s.wash_poly(rug, "#9db3a6", .5, spread=6)
s.ink_poly(rug, w=1.4, opacity=.7)
s.ink_poly(ellipse_pts(760, 850, 600, 64, n=60), w=.8, opacity=.4)

# ---------------- plant (left corner) ----------------
s.fill("M120,800 L210,800 L198,700 L132,700 Z", "#e8d8c4")
s.wash("M120,800 L210,800 L198,700 L132,700 Z", "#b86b4b", .6, spread=3)
s.ink_poly([(120, 800), (210, 800), (198, 700), (132, 700)], w=1.8)
s.ink([(128, 714), (202, 714)], w=1.2, opacity=.7)
for (ang, L) in ((-100, 210), (-80, 230), (-120, 170), (-60, 180), (-140, 130), (-40, 140), (-92, 260)):
    a = math.radians(ang)
    x1, y1 = 165 + math.cos(a) * L, 700 + math.sin(a) * L
    mx, my = 165 + math.cos(a) * L * .55 + R.uniform(-10, 10), 700 + math.sin(a) * L * .55
    s.curve(f"M165,700 Q{mx},{my} {x1:.0f},{y1:.0f}", w=1.4, color="#3e5e3a")
    for t in (.45, .7, .92):
        lx, ly = 165 + math.cos(a) * L * t, 700 + math.sin(a) * L * t
        la = a + R.choice((-1, 1)) * 0.9
        pts = [(lx + math.cos(la) * 20 + 22 * math.cos(u) * math.cos(la) - 8 * math.sin(u) * math.sin(la),
                ly + math.sin(la) * 20 + 22 * math.cos(u) * math.sin(la) + 8 * math.sin(u) * math.cos(la))
               for u in [2 * math.pi * i / 18 for i in range(18)]]
        s.wash_poly(pts, "#6f9a5e", .85, spread=2)
        s.ink_poly(pts, w=.9, color="#2f4a2c", opacity=.8)

# ---------------- floor lamp (right) ----------------
s.wash("M1340,330 m-170,0 a170,150 0 1,0 340,0 a170,150 0 1,0 -340,0", "#f8dc96", .32, spread=20, blur=6, edge=False)
s.ink([(1340, 380), (1340, 800)], w=2.6)
s.ink([(1346, 380), (1346, 800)], w=1.2, opacity=.6)
base = ellipse_pts(1343, 804, 46, 10)
s.fill_poly(base, "#5a4a3e"); s.ink_poly(base, w=1.6)
shade = [(1270, 390), (1416, 390), (1384, 290), (1302, 290)]
s.fill_poly(shade, "#fbf1d8"); s.wash_poly(shade, "#f1c76e", .6, spread=4)
s.ink_poly(shade, w=1.8)
s.hatch([(1370, 390), (1416, 390), (1384, 290), (1360, 290)], angle=74, gap=7, opacity=.35)


# ---------------- armchairs ----------------
def armchair(x0, w, color, dark):
    xb0, xb1 = x0 + 34, x0 + w - 34
    back = rrect(xb0, 440, xb1, 660, 48)
    s.fill(back, "#f1e8da"); s.wash(back, color, .7, spread=4); s.curve(back, w=2.2)
    # button tufting
    for bx in (xb0 + (xb1 - xb0) * t for t in (.25, .5, .75)):
        for by in (510, 580):
            s.wash(f"M{bx:.0f},{by} m-4,0 a4,4 0 1,0 8,0 a4,4 0 1,0 -8,0", dark, .8, spread=1, edge=False)
            s.curve(f"M{bx-14:.0f},{by+10} Q{bx:.0f},{by+2} {bx+14:.0f},{by+10}", w=.8, opacity=.45)
    s.hatch([(xb1 - 60, 450), (xb1, 470), (xb1, 655), (xb1 - 60, 655)], angle=70, gap=7, opacity=.35)
    # seat cushion (top face + front)
    seat_top = [(x0 + 58, 650), (x0 + w - 58, 650), (x0 + w - 50, 690), (x0 + 50, 690)]
    s.fill_poly(seat_top, "#f3ebdf"); s.wash_poly(seat_top, color, .55, spread=3); s.ink_poly(seat_top, w=1.8)
    seat_front = rrect(x0 + 50, 690, x0 + w - 50, 742, 12)
    s.fill(seat_front, "#ece2d2"); s.wash(seat_front, color, .78, spread=3); s.curve(seat_front, w=1.9)
    s.hatch([(x0 + 50, 724), (x0 + w - 50, 724), (x0 + w - 50, 742), (x0 + 50, 742)], angle=-80, gap=6, opacity=.4)
    # arms
    for ax0 in (x0, x0 + w - 64):
        arm = rrect(ax0, 560, ax0 + 64, 770, 26)
        s.fill(arm, "#f1e8da"); s.wash(arm, color, .8, spread=3); s.curve(arm, w=2.1)
        s.curve(f"M{ax0+10},590 Q{ax0+32},574 {ax0+54},590", w=1.0, opacity=.55)
        s.hatch([(ax0 + 40, 600), (ax0 + 64, 600), (ax0 + 64, 765), (ax0 + 40, 765)], angle=80, gap=6, opacity=.4)
    # base + legs
    s.wash(f"M{x0+10},770 L{x0+w-10},770 L{x0+w-10},784 L{x0+10},784 Z", dark, .7, spread=2)
    s.ink([(x0 + 10, 784), (x0 + w - 10, 784)], w=1.6)
    for lx in (x0 + 26, x0 + w - 40):
        s.ink([(lx, 784), (lx + 4, 818)], w=2.6)
        s.ink([(lx + 12, 784), (lx + 10, 818)], w=1.8)
    s.wash(f"M{x0-10},820 L{x0+w+10},820 L{x0+w+40},842 L{x0+10},846 Z", "#4f4b5e", .3, spread=8, edge=False)


def mug(mx, my, col, steam):
    body = [(mx - 22, my - 50), (mx + 22, my - 50), (mx + 20, my), (mx - 20, my)]
    s.fill_poly(body, "#f8f4ec"); s.wash_poly(body, col, .8, spread=2); s.ink_poly(body, w=1.6)
    s.ink_poly(ellipse_pts(mx, my - 50, 22, 6, n=24), w=1.2)
    s.wash(f"M{mx-18},{my-50} a18,4 0 1,0 36,0 a18,4 0 1,0 -36,0", "#6b4a33", .7, edge=False, spread=1)
    s.curve(f"M{mx+21},{my-40} C{mx+42},{my-42} {mx+42},{my-12} {mx+20},{my-12}", w=1.6)
    if steam:
        for k, dx in enumerate((-8, 6)):
            s.curve(f"M{mx+dx},{my-60} C{mx+dx-10},{my-80} {mx+dx+10},{my-96} {mx+dx},{my-118 - k*10}", w=1.8, opacity=.75)


armchair(230, 380, "#d9a48f", "#8a5a48")     # left: warm rose
armchair(910, 380, "#9fb6c9", "#55708a")     # right: dusty blue

# left chair: blanket over its right arm + cooled mug on the left arm (no steam)
blanket = "M546,548 C590,540 628,552 636,580 L640,760 C618,772 588,770 566,758 L560,610 C556,590 548,570 546,548 Z"
s.fill(blanket, "#f4eee2"); s.wash(blanket, "#e4c27a", .7, spread=3); s.curve(blanket, w=1.8)
for yy in (600, 650, 700):
    s.curve(f"M562,{yy} Q600,{yy-6} 638,{yy+2}", w=1.4, color="#b4553f", opacity=.7)
for xx in (580, 606):
    s.curve(f"M{xx},560 L{xx+2},764", w=1.2, color="#b4553f", opacity=.6)
s.curve("M566,758 l-4,18 M578,764 l-2,18 M590,768 l0,18 M602,769 l2,18 M614,768 l3,17 M626,765 l4,16", w=1.0, opacity=.7)
mug(262, 566, "#c9cfd6", steam=False)

# right chair: warm mug with steam on its right arm
mug(1258, 566, "#e3a3b0", steam=True)

# ---------------- side table between the chairs ----------------
top = ellipse_pts(760, 640, 92, 20)
s.fill_poly(top, "#efe2c8"); s.wash_poly(top, "#9a6e46", .6, spread=3); s.ink_poly(top, w=1.9)
s.wash("M668,640 L852,640 L852,652 L668,652 Z", "#6b4a2e", .6, spread=2, edge=False)
s.ink([(668, 641), (668, 652)], w=1.4); s.ink([(852, 641), (852, 652)], w=1.4)
s.ink([(668, 652), (852, 652)], w=1.6)
s.ink([(754, 656), (750, 790)], w=2.6); s.ink([(768, 656), (770, 790)], w=2.0)
s.hatch([(760, 656), (769, 656), (770, 790), (758, 790)], angle=-80, gap=4, opacity=.6)
foot = ellipse_pts(760, 794, 52, 10)
s.fill_poly(foot, "#7a5638"); s.ink_poly(foot, w=1.6)
s.wash("M700,800 L840,798 L880,812 L720,816 Z", "#4f4b5e", .3, spread=5, edge=False)
# vitamin bottle
s.fill("M712,638 L744,638 L744,590 L712,590 Z", "#f3e3c2")
s.wash("M712,638 L744,638 L744,590 L712,590 Z", "#c7832e", .8, spread=2)
s.ink_poly([(712, 638), (744, 638), (744, 590), (712, 590)], w=1.6)
s.fill("M710,590 L746,590 L746,574 L710,574 Z", "#fbfaf6")
s.ink_poly([(710, 590), (746, 590), (746, 574), (710, 574)], w=1.5)
for yy in (578, 582, 586):
    s.ink([(711, yy), (745, yy)], w=.6, opacity=.5, double=False)
s.wash("M716,608 L740,608 L740,624 L716,624 Z", "#fbf6ea", .9, edge=False, spread=1)
s.ink([(716, 616), (738, 616)], w=.6, opacity=.5, double=False)
# hot pack lying flat on the table
hp = [(770, 642), (828, 636), (836, 622), (780, 627)]
s.fill_poly(hp, "#fbf7f1"); s.wash_poly(hp, "#e98a63", .75, spread=2); s.ink_poly(hp, w=1.5)
s.curve("M786,634 Q803,628 822,630", w=.8, opacity=.5)
s.wash("M772,644 L830,639 L842,646 L782,651 Z", "#4f4b5e", .3, spread=2, edge=False)

if __name__ == "__main__":
    print(s.save(Path(__file__).resolve().parents[1] / "two-chairs.jpg"))
