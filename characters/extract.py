"""모델링시트에서 캐릭터 포즈 하나를 잘라 배경을 투명하게 만든다.

    python3 characters/extract.py <sheet.jpg> x0 y0 x1 y1 <out.png> [scale]

- 바깥쪽 흰 배경만 투명하게 한다(가장자리에서 흰색을 채워 나감) → 몸 안쪽 흰색은 그대로 남는다.
- scale(기본 3)배로 키운 뒤 살짝 선명하게 한다. 시트 원본이 작아서 카드 표지용으로 키워야 하기 때문.
- 지수가 X 친 포즈는 쓰지 않는다(characters/POSES.md 참고).
"""
import sys

import cv2
import numpy as np


def extract(sheet, box, out, scale=3):
    img = cv2.imread(sheet)
    x0, y0, x1, y1 = box
    crop = img[y0:y1, x0:x1]
    crop = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    blur = cv2.GaussianBlur(crop, (0, 0), 1.2)
    crop = cv2.addWeighted(crop, 1.5, blur, -0.5, 0)  # unsharp
    h, w = crop.shape[:2]
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    # foreground ink + coloured bits; close small gaps in the outline (e.g. at the shoulders) so the body
    # isn't treated as background, then shrink back so the edge stays on the outline
    fg = ((gray < 150) | (hsv[..., 1] > 60)).astype(np.uint8)
    k = max(3, int(round(3 * scale)))
    kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))
    d = cv2.dilate(fg, kern)
    flood = (1 - d).astype(np.uint8) * 255
    pad = np.zeros((h + 2, w + 2), np.uint8)
    for sx, sy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)] + [(x, 0) for x in range(0, w, 15)] + [(x, h - 1) for x in range(0, w, 15)] + [(0, y) for y in range(0, h, 15)] + [(w - 1, y) for y in range(0, h, 15)]:
        if flood[sy, sx] == 255:
            cv2.floodFill(flood, pad, (sx, sy), 128)
    sil = (flood != 128).astype(np.uint8)
    sil = cv2.erode(sil, kern)
    sil = sil | fg  # never cut the ink itself
    bg = 1 - sil
    alpha = (1 - bg) * 255
    alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), 0.8).clip(0, 255).astype(np.uint8)
    rgba = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
    rgba[..., 3] = alpha
    # trim
    ys, xs = np.where(alpha > 10)
    rgba = rgba[max(0, ys.min() - 6):ys.max() + 6, max(0, xs.min() - 6):xs.max() + 6]
    cv2.imwrite(out, rgba)
    return out


if __name__ == "__main__":
    a = sys.argv
    print(extract(a[1], tuple(map(int, a[2:6])), a[6], float(a[7]) if len(a) > 7 else 3))
