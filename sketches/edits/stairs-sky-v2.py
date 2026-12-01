"""stairs-sky.jpg 재구성 → stairs-sky-v2.jpg (「모범생은 서른에 길을 잃는다」용)

글: 남들이 짜 준 대로 한 칸씩 올라왔는데, 서른에 길을 잃었다.
     서두르는 대신 이번에는 내가 어디로 가고 싶은지부터 생각해 보려 한다.
바꾼 점:
  1. 좌우 반전 — 교재 그림과 다른 구도로.
  2. 왼쪽 광고판과 가로등 팔 지우기 — 계단 끝 너머가 비어 보이게(아직 정해지지 않은 방향).
  (사람 뒷모습을 넣어 봤지만 아련한 느낌이 줄어서 뺐다 — ADD_FIGURE = False)
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "sketches/stairs-sky.jpg"
OUT = ROOT / "sketches/stairs-sky-v2.jpg"

# ---- 1) erase billboard + lamp arms (original coordinates) ----
img = cv2.imread(str(SRC))
mask = np.zeros(img.shape[:2], np.uint8)
cv2.rectangle(mask, (18, 888), (118, 1082), 255, -1)     # billboard panel
cv2.rectangle(mask, (33, 1070), (104, 1128), 255, -1)    # billboard legs
cv2.rectangle(mask, (0, 874), (204, 932), 255, -1)       # two lamp arms
img = cv2.inpaint(img, mask, 18, cv2.INPAINT_TELEA)
# soften the patched sky with a little paper grain so it doesn't look smeared
rng = np.random.default_rng(3)
grain = rng.normal(0, 4.5, img.shape[:2]).astype(np.float32)
patch = cv2.GaussianBlur(mask, (31, 31), 0).astype(np.float32)[..., None] / 255
img = np.clip(img.astype(np.float32) + grain[..., None] * patch, 0, 255).astype(np.uint8)
base = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

# ---- 2) mirror ----
base = ImageOps.mirror(base)
W, H = base.size

ADD_FIGURE = False   # 지수: 사람은 빼기(아련한 느낌이 안 남)

# ---- 3) figure at the top of the stairs (drawn at 4x, then reduced) ----
FX, FY, FH = 628, 1173, 168          # feet centre x, feet y, figure height (px in final image)
S = 4
fw, fh = 90, 180                      # local drawing box
SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{fw*S}" height="{fh*S}" viewBox="0 0 {fw} {fh}">
<defs><filter id="wob"><feTurbulence type="fractalNoise" baseFrequency="0.25" numOctaves="2" seed="4"/>
<feDisplacementMap in="SourceGraphic" scale="1.1" xChannelSelector="R" yChannelSelector="G"/></filter></defs>
<g filter="url(#wob)" stroke="#2b2a2c" stroke-width="0.9" stroke-linejoin="round" stroke-linecap="round">
  <!-- legs -->
  <path d="M30,102 L29,163 L39,163 L42,106 Z" fill="#3c4250"/>
  <path d="M46,106 L49,163 L59,163 L58,102 Z" fill="#353a47"/>
  <!-- shoes -->
  <path d="M27,162 L40,162 L41,170 Q33,172 26,169 Z" fill="#26262a"/>
  <path d="M48,162 L61,162 L62,169 Q55,172 47,170 Z" fill="#26262a"/>
  <!-- arms -->
  <path d="M24,36 Q17,58 17,92 L25,93 Q26,62 31,42 Z" fill="#4c586c"/>
  <path d="M64,36 Q71,58 71,92 L63,93 Q62,62 57,42 Z" fill="#455063"/>
  <path d="M17,92 L25,93 L24,99 Q19,99 17,96 Z" fill="#d9b49a"/>
  <path d="M63,93 L71,92 L71,96 Q68,99 64,99 Z" fill="#d9b49a"/>
  <!-- coat -->
  <path d="M25,35 Q44,28 63,35 L67,104 Q44,110 21,104 Z" fill="#53607a"/>
  <!-- backpack -->
  <path d="M29,43 Q29,38 34,38 L54,38 Q59,38 59,43 L60,84 Q60,89 55,89 L33,89 Q28,89 28,84 Z" fill="#b8673f"/>
  <path d="M32,62 L56,62 L56,80 Q56,83 53,83 L35,83 Q32,83 32,80 Z" fill="#a85a35"/>
  <path d="M36,38 Q37,32 44,31 Q51,32 52,38" fill="none" stroke-width="1.2"/>
  <path d="M29,40 Q26,37 25,35 M59,40 Q62,37 63,35" fill="none"/>
  <!-- neck + head (back of head = hair) -->
  <path d="M39,26 L49,26 L49,33 L39,33 Z" fill="#d1a98e"/>
  <ellipse cx="44" cy="15" rx="11" ry="13" fill="#2f2723"/>
  <path d="M33.2,15 Q33,27 38,30 Q44,31.5 50,30 Q55,27 54.8,15 Z" fill="#2f2723"/>
  <path d="M37,22 Q38,27 39,29 M44,23 L44,30 M51,22 Q50,27 49,29" fill="none" stroke="#5a4a40" stroke-width="0.6"/>
</g>
<!-- pen hatching on the shaded side -->
<g stroke="#2b2a2c" stroke-width="0.5" opacity="0.7">
  <line x1="58" y1="44" x2="64" y2="38"/><line x1="58" y1="52" x2="65" y2="45"/><line x1="59" y1="60" x2="66" y2="53"/>
  <line x1="60" y1="68" x2="66" y2="62"/><line x1="60" y1="76" x2="67" y2="70"/><line x1="60" y1="86" x2="67" y2="80"/>
  <line x1="60" y1="96" x2="67" y2="90"/><line x1="51" y1="112" x2="57" y2="106"/><line x1="51" y1="124" x2="58" y2="118"/>
  <line x1="52" y1="136" x2="58" y2="130"/><line x1="52" y1="148" x2="58" y2="142"/><line x1="53" y1="158" x2="58" y2="153"/>
  <line x1="49" y1="70" x2="55" y2="64"/><line x1="49" y1="78" x2="55" y2="72"/>
</g>
</svg>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": fw * S, "height": fh * S})
    pg.set_content(f"<html><body style='margin:0;background:transparent'>{SVG}</body></html>")
    png = pg.screenshot(omit_background=True)
    b.close()

import io  # noqa: E402
fig = Image.open(io.BytesIO(png)).convert("RGBA")
scale = FH / 170                                   # local figure is ~170 units tall (0..170)
fig = fig.resize((round(fw * scale), round(fh * scale)), Image.LANCZOS)
# watercolor feel: uneven pigment + paper grain inside the figure, so it sits in the painting
fa = np.asarray(fig).astype(np.float32)
blot = cv2.GaussianBlur(rng.normal(0, 1, fa.shape[:2]).astype(np.float32), (0, 0), 3.5)
blot = blot / (np.abs(blot).max() + 1e-6)
fine = rng.normal(0, 1, fa.shape[:2]).astype(np.float32)
mod = 1 + blot[..., None] * 0.10 + fine[..., None] * 0.035
fa[..., :3] = np.clip(fa[..., :3] * mod, 0, 255)
fa[..., :3] = fa[..., :3] * 0.9 + np.array([214, 210, 200], np.float32) * 0.1   # pull toward paper tone
fig = Image.fromarray(fa.astype(np.uint8), "RGBA")

# cast shadow on the top step (light comes from upper right after the mirror → shadow falls down-left)
shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
sh = np.zeros((H, W), np.uint8)
pts = np.array([[FX - 26, FY - 3], [FX + 22, FY - 3], [FX - 18, FY + 26], [FX - 82, FY + 30]], np.int32)
cv2.fillPoly(sh, [pts], 255)
sh = cv2.GaussianBlur(sh, (9, 9), 0)
shadow.putalpha(Image.fromarray((sh * 0.42).astype(np.uint8)))
shadow_rgb = Image.new("RGBA", base.size, (40, 44, 62, 0))
shadow_rgb.putalpha(shadow.getchannel("A"))

out = base.convert("RGBA")
if not ADD_FIGURE:
    out.convert("RGB").save(OUT, quality=93)
    print(OUT)
    raise SystemExit
out = Image.alpha_composite(out, shadow_rgb)
fx0 = FX - round(44 * scale)                       # local x=44 is the figure's centre
fy0 = FY - round(170 * scale)
out.alpha_composite(fig, (fx0, fy0))
out.convert("RGB").save(OUT, quality=93)
print(OUT)
