"""표지용 장면 그림 도구(범생이 + 간단한 배경). 결과는 배경이 투명한 PNG.

- 범생이는 모델링시트에서 자른 포즈(`characters/poses/*.png`)를 그대로 얹는다(캐릭터 모양을 바꾸지 않기 위해).
- 다른 사람은 시트와 같은 선 스타일의 '머리 없는 기본 캐릭터'(sitting_person 등)로 그린다.
- 배경 소품은 테마색의 연한 선으로만 간단히(참고: 12/03 지수가 보낸 예시 — 소파 선 + 인물).
장면 스크립트 예: characters/scenes/scene_yangsuni.py
"""
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

LINE = "#1d1d1f"
SW = 8  # outline width that matches the sheet poses at ~470px height


class Scene:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts = []

    def raw(self, svg):
        self.parts.append(svg)

    def pose(self, path, cx, bottom, height):
        from PIL import Image
        im = Image.open(path)
        w = im.width * height / im.height
        data = base64.b64encode(Path(path).read_bytes()).decode()
        self.parts.append(f'<image href="data:image/png;base64,{data}" x="{cx - w / 2:.0f}" y="{bottom - height:.0f}" '
                          f'width="{w:.0f}" height="{height}"/>')

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                + "".join(self.parts) + "</svg>")

    def save(self, out):
        out = Path(out)
        svg = self.svg()
        out.with_suffix(".svg").write_text(svg, encoding="utf-8")
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": self.w, "height": self.h})
            pg.set_content(f"<html><body style='margin:0;background:transparent'>{svg}</body></html>")
            pg.screenshot(path=str(out), omit_background=True)
            b.close()
        return out


def eyes_svg(x, y, kind, gap):
    if kind == "happy":   # closed, smiling ∩
        return "".join(f'<path d="M{x + dx - 13},{y + 4} q13,-14 26,0" fill="none" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>'
                       for dx in (-gap, gap))
    if kind == "closed":  # calm closed ‿
        return "".join(f'<path d="M{x + dx - 13},{y - 3} q13,12 26,0" fill="none" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>'
                       for dx in (-gap, gap))
    return "".join(f'<circle cx="{x + dx}" cy="{y}" r="9" fill="{LINE}"/>' for dx in (-gap, gap))


def blush(x, y, gap):
    out = ""
    for dx in (-gap, gap):
        for k in range(3):
            out += f'<line x1="{x + dx - 14 + k * 10}" y1="{y + 6}" x2="{x + dx - 8 + k * 10}" y2="{y - 2}" stroke="#ef8f9c" stroke-width="4" stroke-linecap="round"/>'
    return out


def sitting_person(s, hx, hy, r=90, lean=0, eyes="dots", cheeks=True, legs_visible=True):
    """Plain round-headed person (no hair) sitting, front view, hands on lap."""
    bottom = hy + r * 2.2
    body = (f'M{hx - r * .62},{hy + r * .8} C{hx - r * .9},{hy + r * 1.4} {hx - r * .95},{hy + r * 2.1} {hx - r * .82},{bottom} '
            f'L{hx + r * .82},{bottom} C{hx + r * .95},{hy + r * 2.1} {hx + r * .9},{hy + r * 1.4} {hx + r * .62},{hy + r * .8} Z')
    legs = "".join(f'<ellipse cx="{hx + dx * r * .42}" cy="{bottom + r * .05}" rx="{r * .4}" ry="{r * .28}"/>' for dx in (-1, 1)) if legs_visible else ""

    arms = "".join(f'<path d="M{hx + d * r * .66},{hy + r * 1.05} C{hx + d * r * .85},{hy + r * 1.6} {hx + d * r * .55},{hy + r * 2.05} {hx + d * r * .18},{hy + r * 1.8}" '
                   f'fill="none" stroke="{LINE}" stroke-width="{SW}" stroke-linecap="round"/>'
                   f'<circle cx="{hx + d * r * .16}" cy="{hy + r * 1.78}" r="{r * .17}" fill="#fff" stroke="{LINE}" stroke-width="{SW * .8}"/>'
                   for d in (-1, 1))
    face = eyes_svg(hx, hy + r * .12, eyes, r * .34) + (blush(hx, hy + r * .38, r * .5) if cheeks else "")
    s.raw(f'<g transform="rotate({lean} {hx} {bottom})" fill="#fff" stroke="{LINE}" stroke-width="{SW}" stroke-linejoin="round">'
          f'{legs}<path d="{body}"/>{arms}<circle cx="{hx}" cy="{hy}" r="{r}"/>'
          f'<g stroke="none">{face}</g></g>')


def feet(s, x, y, r=90):
    """Two small dangling feet (draw after a seat cushion that hides the legs)."""
    s.raw("".join(f'<ellipse cx="{x + d * r * .3}" cy="{y}" rx="{r * .22}" ry="{r * .3}" fill="#fff" stroke="{LINE}" stroke-width="{SW}"/>' for d in (-1, 1)))
