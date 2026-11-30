"""어반스케치(펜 + 수채) 느낌의 그림을 코드로 그리는 도구.

장면 스크립트(sketches/drawn/src/*.py)에서 불러 쓴다:

    from sketchkit import Sketch
    s = Sketch(1500, 1100, seed=7)
    s.wash("M...Z", "#9db4c8", .45)      # 수채 칠(번짐·가장자리 짙어짐)
    s.ink([(x,y), ...])                   # 떨리는 펜 선
    s.hatch(polygon, angle=45, gap=9)     # 펜 해칭(그림자)
    s.tree(160, 860, 300)                 # 겨울나무 가지
    s.save("sketches/drawn/이름.jpg")     # 종이 질감 + 가장자리 비네팅까지 렌더

좌표는 왼쪽 위가 (0,0). 저장은 playwright(Chromium)로 SVG를 렌더한다.
"""
import math
import random
from pathlib import Path

from playwright.sync_api import sync_playwright

INK = "#2a2522"


class Sketch:
    def __init__(self, w=1500, h=1100, seed=1, paper="#f6f1e6"):
        self.w, self.h, self.paper = w, h, paper
        self.r = random.Random(seed)
        self.seed = seed
        self.layers = []  # svg fragments in painting order

    # ---------- helpers ----------
    def _j(self, a=1.0):
        return self.r.uniform(-a, a)

    def _wobble(self, pts, amp=1.4, step=14):
        """Densify a polyline and jitter it perpendicular to the stroke."""
        out = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            d = math.hypot(x2 - x1, y2 - y1)
            n = max(1, int(d / step))
            nx, ny = (-(y2 - y1) / d, (x2 - x1) / d) if d else (0, 0)
            for i in range(n):
                t = i / n
                o = self._j(amp)
                out.append((x1 + (x2 - x1) * t + nx * o, y1 + (y2 - y1) * t + ny * o))
        out.append(pts[-1])
        return out

    @staticmethod
    def _path(pts, close=False):
        s = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        return s + (" Z" if close else "")

    # ---------- drawing primitives ----------
    def wash(self, d, color, opacity=0.5, edge=True, blur=1.0, spread=16):
        """Watercolor wash for an SVG path string `d`."""
        fid = f"wc{len(self.layers)}"
        seed = self.r.randint(1, 999)
        self.layers.append(f"""<filter id="{fid}" x="-15%" y="-15%" width="130%" height="130%">
<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="3" seed="{seed}" result="n"/>
<feDisplacementMap in="SourceGraphic" in2="n" scale="{spread}" xChannelSelector="R" yChannelSelector="G" result="d"/>
<feGaussianBlur in="d" stdDeviation="{blur}" result="b"/>
<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="{seed+3}" result="g"/>
<feColorMatrix in="g" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -0.9 1.25" result="ga"/>
<feComposite in="b" in2="ga" operator="in"/></filter>
<g filter="url(#{fid})"><path d="{d}" fill="{color}" fill-opacity="{opacity}"
{f'stroke="{color}" stroke-opacity="{min(1, opacity * 0.9):.2f}" stroke-width="3"' if edge else ''}/></g>""")

    def fill(self, d, color):
        """Opaque base under a foreground object, so lines behind it don't show through."""
        self.layers.append(f'<path d="{d}" fill="{color}" filter="url(#inkwob)"/>')

    def fill_poly(self, pts, color):
        self.fill(self._path(pts, True), color)

    def wash_poly(self, pts, color, opacity=0.5, **kw):
        self.wash(self._path(pts, True), color, opacity, **kw)

    def ink(self, pts, w=2.0, color=INK, amp=1.3, opacity=0.9, double=True):
        """Pen line through points (list of (x,y)). Slight overshoot + second pass."""
        if len(pts) == 2:
            (x1, y1), (x2, y2) = pts
            d = math.hypot(x2 - x1, y2 - y1) or 1
            ox, oy = (x2 - x1) / d * self.r.uniform(2, 7), (y2 - y1) / d * self.r.uniform(2, 7)
            pts = [(x1 - ox, y1 - oy), (x2 + ox, y2 + oy)]
        p = self._wobble(pts, amp)
        frag = f'<path d="{self._path(p)}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity}"/>'
        if double and self.r.random() < 0.55:
            p2 = self._wobble([(x + self._j(1.2), y + self._j(1.2)) for x, y in pts], amp)
            frag += f'<path d="{self._path(p2)}" fill="none" stroke="{color}" stroke-width="{w*0.55:.2f}" stroke-linecap="round" opacity="{opacity*0.6:.2f}"/>'
        self.layers.append(frag)

    def ink_poly(self, pts, close=True, **kw):
        pts = list(pts) + ([pts[0]] if close else [])
        for a, b in zip(pts, pts[1:]):
            self.ink([a, b], **kw)

    def curve(self, d, w=2.0, color=INK, opacity=0.9):
        """Free SVG path in ink (for curves: cups, steam, ropes)."""
        self.layers.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" opacity="{opacity}" filter="url(#inkwob)"/>')

    def hatch(self, poly, angle=45, gap=9, w=1.1, color=INK, opacity=0.75, cross=False):
        """Hatching clipped to polygon."""
        cid = f"hc{len(self.layers)}"
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        R = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 10
        lines = []
        for ang in ([angle, angle + 90] if cross else [angle]):
            a = math.radians(ang)
            ux, uy = math.cos(a), math.sin(a)
            vx, vy = -uy, ux
            k = -R
            while k < R:
                x1, y1 = cx + vx * k - ux * R, cy + vy * k - uy * R
                x2, y2 = cx + vx * k + ux * R, cy + vy * k + uy * R
                lines.append(f'<line x1="{x1+self._j(2):.1f}" y1="{y1+self._j(2):.1f}" x2="{x2+self._j(2):.1f}" y2="{y2+self._j(2):.1f}"/>')
                k += gap * self.r.uniform(0.8, 1.2)
        self.layers.append(f'<clipPath id="{cid}"><path d="{self._path(poly, True)}"/></clipPath>'
                           f'<g clip-path="url(#{cid})" stroke="{color}" stroke-width="{w}" opacity="{opacity}" filter="url(#inkwob)">{"".join(lines)}</g>')

    def tree(self, x, y, h, angle=-90, depth=7, w=None, spread=28):
        """Bare winter tree, recursive ink branches."""
        w = w or h / 22

        def br(x, y, length, ang, d, width):
            if d == 0 or length < 6:
                return
            x2 = x + math.cos(math.radians(ang)) * length
            y2 = y + math.sin(math.radians(ang)) * length
            mid = ((x + x2) / 2 + self._j(length * 0.08), (y + y2) / 2 + self._j(length * 0.08))
            self.ink([(x, y), mid, (x2, y2)], w=max(0.6, width), amp=0.8, double=False)
            n = 2 if d > 2 else self.r.choice([2, 3])
            for i in range(n):
                na = ang + self.r.uniform(-spread, spread) + (i - (n - 1) / 2) * spread * 0.8
                br(x2, y2, length * self.r.uniform(0.62, 0.8), na, d - 1, width * 0.68)

        # trunk
        top = y - h * 0.38
        trunk = [(x - w / 2, y), (x + w / 2, y), (x + w / 3.2, top), (x - w / 3.2, top)]
        self.wash_poly(trunk, "#6b5a4c", .55, spread=4)
        self.ink([(x - w / 2, y), (x - w / 3.2, top)], w=1.8)
        self.ink([(x + w / 2, y), (x + w / 3.2, top)], w=1.8)
        self.hatch([(x + w * 0.05, y), (x + w / 2, y), (x + w / 3.2, top), (x, top)], angle=70, gap=5)
        for i in range(3):  # trunk splits into 3 main limbs
            br(x + (i - 1) * w / 5, top, h * self.r.uniform(.24, .3), angle + (i - 1) * 24 + self._j(6), depth, w * 0.3)

    # ---------- output ----------
    def svg(self):
        w, h = self.w, self.h
        defs = f"""<defs>
<filter id="inkwob"><feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" seed="{self.seed}" result="n"/>
<feDisplacementMap in="SourceGraphic" in2="n" scale="2.2" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="paperTex"><feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="3" seed="2"/>
<feColorMatrix type="matrix" values="0 0 0 0 0.45 0 0 0 0 0.40 0 0 0 0 0.33 0 0 0 0.10 0"/></filter>
<filter id="rag"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="4" seed="{self.seed+5}" result="n"/>
<feDisplacementMap in="SourceGraphic" in2="n" scale="90" xChannelSelector="R" yChannelSelector="G"/></filter>
<mask id="vig"><rect width="{w}" height="{h}" fill="black"/>
<rect x="{w*0.05}" y="{h*0.06}" width="{w*0.9}" height="{h*0.88}" rx="40" fill="white" filter="url(#rag)"/></mask>
</defs>"""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{defs}'
                f'<rect width="{w}" height="{h}" fill="{self.paper}"/>'
                f'<g mask="url(#vig)">{"".join(self.layers)}</g>'
                f'<rect width="{w}" height="{h}" filter="url(#paperTex)" style="mix-blend-mode:multiply"/></svg>')

    def save(self, path, scale=1):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        svg = self.svg()
        path.with_suffix(".svg").write_text(svg, encoding="utf-8")
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": self.w, "height": self.h}, device_scale_factor=scale)
            pg.set_content(f"<html><body style='margin:0'>{svg}</body></html>")
            pg.screenshot(path=str(path), type="jpeg", quality=92)
            b.close()
        return path
