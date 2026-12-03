"""어반스케치 위에 캐릭터 포즈를 얹는다(스케치 톤에 맞춰 색을 살짝 바꾸고 바닥 그림자를 넣음).

    python3 characters/blend.py <sketch.jpg> <pose.png> <feet_x> <feet_y> <height> <out.jpg>

- feet_x, feet_y: 캐릭터 발 가운데가 닿을 바닥 위치(스케치 픽셀 좌표)
- 흰 몸은 종이색(#f7f1e4)으로, 검은 선은 스케치 잉크색(#2a2522)으로 바꿔 그림에서 튀지 않게 한다.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter


def blend(sketch, pose, fx, fy, h, out, thin=2):
    """thin: how many px (at pose resolution) to thin the thick sheet outline so it matches the pen lines of the sketch."""
    base = Image.open(sketch).convert("RGB")
    p = Image.open(pose).convert("RGBA")
    if thin:
        import cv2
        arr = np.asarray(p).copy()
        k = np.ones((2 * thin + 1, 2 * thin + 1), np.uint8)
        arr[..., :3] = cv2.dilate(arr[..., :3], k)        # brighter wins -> dark lines get thinner
        arr[..., 3] = cv2.erode(arr[..., 3], np.ones((3, 3), np.uint8), iterations=thin + 1)
        p = Image.fromarray(arr, "RGBA")
    p = p.resize((round(p.width * h / p.height), h), Image.LANCZOS)
    a = np.asarray(p).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3:]
    # tighten the soft edge: drop the faint halo, and make edge pixels paper-coloured instead of grey
    al = np.where(al < 90, 0, np.minimum(255, (al - 90) * 255 / 120))
    lum = rgb.mean(axis=2, keepdims=True) / 255.0
    sat = (rgb.max(axis=2, keepdims=True) - rgb.min(axis=2, keepdims=True)) / 255.0
    paper = np.array([247, 241, 228], np.float32)
    ink = np.array([58, 50, 44], np.float32)   # warm pen grey, softer than pure black
    lum = np.clip((lum - 0.25) / 0.6, 0, 1)    # stronger contrast: lines dark, body clean
    toned = ink + (paper - ink) * lum           # grayscale parts -> ink..paper
    rgb = np.where(sat > 0.18, rgb * 0.92 + paper * 0.08, toned)  # keep colored bits (ribbon, blush, marks)
    # soft watercolour shading on the side away from the light, so the figure sits in the painting
    hh, ww = rgb.shape[:2]
    xs = np.linspace(0, 1, ww)[None, :, None]
    shade = np.clip((xs - 0.55) / 0.45, 0, 1) * 0.16
    rgb = rgb * (1 - shade) + np.array([150, 130, 120], np.float32) * shade
    p = Image.fromarray(np.concatenate([rgb, al], axis=2).clip(0, 255).astype(np.uint8), "RGBA")
    # soft floor shadow
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sw, shh = int(p.width * 0.75), int(p.width * 0.14)
    pad = shh
    ell = Image.new("L", (sw + 2 * pad, shh + 2 * pad), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(ell).ellipse((pad, pad, pad + sw - 1, pad + shh - 1), fill=95)
    ell = ell.filter(ImageFilter.GaussianBlur(shh / 3))
    sh.paste(Image.new("RGBA", ell.size, (79, 75, 94, 255)), (int(fx - sw / 2 - pad), int(fy - shh / 2 - pad)), ell)
    base = Image.alpha_composite(base.convert("RGBA"), sh)
    base.alpha_composite(p, (int(fx - p.width / 2), int(fy - p.height)))
    base.convert("RGB").save(out, quality=92)
    return out


if __name__ == "__main__":
    a = sys.argv
    print(blend(a[1], a[2], int(a[3]), int(a[4]), int(a[5]), a[6], int(a[7]) if len(a) > 7 else 2))
