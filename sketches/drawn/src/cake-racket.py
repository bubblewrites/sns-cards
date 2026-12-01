"""해 질 녘 창가 테이블: 케이크 한 조각 옆에 기대 놓인 배드민턴 라켓 — 「나의 달콤한 치트키」
'오늘 저녁엔 케이크 대신 라켓을 챙긴다.'"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sketchkit import Sketch  # noqa: E402

s = Sketch(1500, 1100, seed=21)


def ellipse_pts(cx, cy, rx, ry, rot=0, n=48):
    a = math.radians(rot)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return out


# --- wall ---
s.wash("M60,60 L1440,60 L1440,700 L60,700 Z", "#e9dcc6", .45, spread=24)

# --- window with dusk sky ---
W0, W1, H0, H1 = 300, 1200, 110, 600
s.wash(f"M{W0},{H0} L{W1},{H0} L{W1},{H1} L{W0},{H1} Z", "#f2b47e", .55, spread=10, blur=2)
s.wash(f"M{W0},{H0} L{W1},{H0} L{W1},{H0+190} L{W0},{H0+190} Z", "#9fb0cf", .45, spread=18, blur=3)
s.wash(f"M{W0},{H0+150} L{W1},{H0+150} L{W1},{H0+300} L{W0},{H0+300} Z", "#e98f8a", .30, spread=22, blur=4)
s.wash("M820,470 m-60,0 a60,60 0 1,0 120,0 a60,60 0 1,0 -120,0", "#f7d27a", .8, edge=False, spread=8, blur=3)  # setting sun
# far rooftops in the window
roof = [(W0, 520), (380, 520), (380, 470), (470, 470), (470, 500), (560, 500), (560, 440), (640, 440), (640, 495),
        (760, 495), (760, 515), (900, 515), (900, 455), (990, 455), (990, 505), (1100, 505), (1100, 475), (W1, 475), (W1, H1), (W0, H1)]
s.wash_poly(roof, "#6f6a86", .45, spread=6)
s.ink([(p[0], p[1]) for p in roof[:-2]], w=1.0, opacity=.5)
# frame + mullions
for (a, b) in [((W0, H0), (W1, H0)), ((W1, H0), (W1, H1)), ((W1, H1), (W0, H1)), ((W0, H1), (W0, H0))]:
    s.ink([a, b], w=2.4)
s.ink([(W0 - 22, H0 - 18), (W1 + 22, H0 - 18)], w=1.6)
s.ink([(750, H0), (750, H1)], w=2.2)
s.ink([(762, H0), (762, H1)], w=1.4)
s.ink([(W0, 352), (W1, 352)], w=1.8)
s.hatch([(W0 - 22, H1), (W1 + 22, H1), (W1 + 40, H1 + 30), (W0 - 40, H1 + 30)], angle=-80, gap=6)  # sill shadow
s.ink([(W0 - 40, H1 + 30), (W1 + 40, H1 + 30)], w=2.0)

# --- table ---
T = [(150, 790), (1350, 760), (1290, 690), (230, 712)]   # front-left, front-right, back-right, back-left
s.wash_poly(T, "#b98a5e", .55, spread=8)
s.wash_poly([T[0], T[1], (T[1][0], T[1][1] + 28), (T[0][0], T[0][1] + 28)], "#7d5a3c", .65, spread=5)
s.ink_poly(T, w=2.0)
s.ink([(T[0][0], T[0][1] + 28), (T[1][0], T[1][1] + 28)], w=2.0)
s.ink([T[0], (T[0][0], T[0][1] + 28)]); s.ink([T[1], (T[1][0], T[1][1] + 28)])
s.hatch([(T[0][0], T[0][1] + 6), (T[1][0], T[1][1] + 6), (T[1][0], T[1][1] + 28), (T[0][0], T[0][1] + 28)], angle=-78, gap=6)
for x0, y0 in ((190, 818), (1310, 788)):
    s.ink([(x0, y0), (x0 - 4, 1030)], w=2.2)
    s.ink([(x0 + 18, y0), (x0 + 14, 1030)], w=1.8)
    s.hatch([(x0 + 2, y0), (x0 + 17, y0), (x0 + 13, 1030), (x0 - 2, 1030)], angle=-80, gap=4)

# --- plate ---
plate = ellipse_pts(600, 748, 150, 32)
s.fill_poly(plate, "#f4f0e8")
s.wash_poly(plate, "#c9d3df", .35, spread=4)
s.ink_poly(plate, w=1.6)
s.ink_poly(ellipse_pts(600, 746, 112, 22), w=0.9, opacity=.5)

# --- cake slice (wedge, tip toward viewer) ---
B1, B2, Tp = (520, 718), (690, 706), (585, 766)
h = 78
up = lambda p: (p[0], p[1] - h)  # noqa: E731
left_face = [Tp, B1, up(B1), up(Tp)]
right_face = [Tp, B2, up(B2), up(Tp)]
top = [up(Tp), up(B1), (605, 628 - 6), up(B2)]
for face, shade in ((left_face, "#f0d79a"), (right_face, "#e8c983")):
    s.fill_poly(face, "#f6ead2")
    s.wash_poly(face, shade, .7, spread=3)
# cream layers on the cut faces
for frac in (.38, .70):
    for a, b in ((Tp, B1), (Tp, B2)):
        p1 = (a[0], a[1] - h * frac); p2 = (b[0], b[1] - h * frac)
        s.wash_poly([p1, p2, (p2[0], p2[1] - 9), (p1[0], p1[1] - 9)], "#fbf6ee", .95, edge=False, spread=2, blur=.5)
        s.ink([p1, p2], w=.8, opacity=.45, double=False)
s.fill_poly(top, "#fbf7ef")
s.wash_poly(top, "#f3e6e0", .5, spread=3)
s.ink_poly(left_face, w=1.6); s.ink_poly(right_face, w=1.6); s.ink_poly(top, w=1.4)
s.hatch(right_face, angle=70, gap=6, opacity=.45)
# strawberry on top
s.wash("M600,628 C588,610 596,592 608,590 C622,592 628,610 614,628 Z", "#d2493f", .9, spread=3)
s.curve("M600,628 C588,610 596,592 608,590 C622,592 628,610 614,628 Z", w=1.3)
s.curve("M603,592 L598,582 M608,590 L612,580 M606,591 L606,578", w=1.1, color="#3f6b3a")
# fork
s.curve("M710,770 L800,752", w=2.4)
s.curve("M800,752 L835,745 M802,758 L838,751 M798,746 L832,739", w=1.4)

# --- shuttlecock on the table ---
s.fill("M880,734 L975,690 L992,728 Z", "#f7f5f0")
s.wash("M880,734 L975,690 L992,728 Z", "#dfe3ea", .5, spread=3)
s.curve("M880,734 L975,690 M880,734 L992,728 M880,734 L986,707", w=1.3)
s.curve("M975,690 Q990,707 992,728", w=1.3)
s.curve("M900,725 Q930,718 950,720 M915,731 Q945,726 970,726", w=.8, opacity=.5)
s.wash("M880,734 m-17,0 a17,14 0 1,0 34,0 a17,14 0 1,0 -34,0", "#c8a77a", .9, spread=2)
s.curve("M880,734 m-17,0 a17,14 0 1,0 34,0 a17,14 0 1,0 -34,0", w=1.3)
s.wash("M862,748 L990,736 L1000,746 L870,756 Z", "#56607a", .25, spread=5, edge=False)

# --- badminton racket leaning against the table edge ---
R = -16                                   # tilt: head leans left, grip goes down-right
cx, cy, rx, ry = 1090, 540, 76, 108
ax, ay = -math.sin(math.radians(R)), math.cos(math.radians(R))   # axis pointing down the handle
head = ellipse_pts(cx, cy, rx, ry, rot=R)
s.fill_poly(head, "#f1e6d4")
s.hatch(head, angle=R, gap=13, w=.8, opacity=.55, cross=True)
s.ink_poly(head, w=2.6)
s.ink_poly(ellipse_pts(cx, cy, rx - 8, ry - 8, rot=R), w=1.0, opacity=.6)
bx, by = cx + ax * ry, cy + ay * ry       # bottom of the head
nx, ny = ay, -ax                          # perpendicular
g0 = (bx + ax * 235, by + ay * 235)       # grip starts
g1 = (bx + ax * 370, by + ay * 370)       # grip ends (on the floor)
s.ink([(bx - nx * 4, by - ny * 4), (g0[0] - nx * 4, g0[1] - ny * 4)], w=2.2)
s.ink([(bx + nx * 4, by + ny * 4), (g0[0] + nx * 4, g0[1] + ny * 4)], w=1.8)
s.ink([(bx - nx * 4, by - ny * 4), (bx - nx * 18, by - ny * 18 - 16)], w=1.6)   # throat
s.ink([(bx + nx * 4, by + ny * 4), (bx + nx * 18, by + ny * 18 - 16)], w=1.6)
grip = [(g0[0] - nx * 11, g0[1] - ny * 11), (g0[0] + nx * 11, g0[1] + ny * 11),
        (g1[0] + nx * 12, g1[1] + ny * 12), (g1[0] - nx * 12, g1[1] - ny * 12)]
s.wash_poly(grip, "#3f5f8a", .85, spread=3)
s.ink_poly(grip, w=1.8)
for k in range(1, 6):
    t = k / 6
    px, py = g0[0] + (g1[0] - g0[0]) * t, g0[1] + (g1[1] - g0[1]) * t
    s.ink([(px - nx * 11, py - ny * 11 + 6), (px + nx * 11, py + ny * 11 - 6)], w=.9, opacity=.6, double=False)

# --- shadows ---
s.wash("M480,770 L700,760 L760,776 L520,790 Z", "#56607a", .30, spread=6, edge=False)
s.wash("M150,1032 L1350,1010 L1360,1050 L170,1060 Z", "#56607a", .25, spread=12, edge=False)

if __name__ == "__main__":
    print(s.save(Path(__file__).resolve().parents[1] / "cake-racket.jpg"))
