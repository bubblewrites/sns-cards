"""범생이 포즈로 다른 사람(엄마·아빠·친구·연인 등)을 만든다 — 그림체는 그대로, 머리 모양만 바꿈.

    python3 characters/variants.py <pose.png> <out.png> man      # 포니테일·고무줄을 지운 민머리(남자)
    python3 characters/variants.py <pose.png> <out.png> woman    # 포니테일은 두고 빨간 고무줄만 지움(여자, 범생이와 구별)

머리 원은 포니테일이 없는 쪽(왼쪽·위·아래) 윤곽에서 맞춰 찾고, 포니테일 쪽(오른쪽 위)은 지운 뒤 같은 굵기로 윤곽을 다시 그린다.
뒷모습·옆모습처럼 포니테일 위치가 다른 포즈는 결과를 꼭 열어 확인한다.
"""
import sys

import cv2
import numpy as np


def fit_head(img):
    a = img[..., 3]
    g = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY)
    h, w = g.shape
    blur = cv2.medianBlur(g, 5)
    c = cv2.HoughCircles(blur, cv2.HOUGH_GRADIENT, dp=1.2, minDist=w, param1=100, param2=30,
                         minRadius=int(w * 0.2), maxRadius=int(w * 0.6))
    cx, cy, r0 = c[0][0]
    # refine with outline points away from the ponytail (angles 95..350 deg, y up)
    pts = []
    for ang in range(100, 350, 4):
        t = np.radians(ang)
        run = []
        for rr in range(int(r0 * .7), int(r0 * 1.3)):
            x, y = int(cx + rr * np.cos(t)), int(cy - rr * np.sin(t))
            if 0 <= x < w and 0 <= y < h and a[y, x] > 0 and g[y, x] < 110:
                run.append(rr)
        if run and run[-1] - run[0] < r0 * .15:
            m = (run[0] + run[-1]) / 2
            pts.append((cx + m * np.cos(t), cy - m * np.sin(t), run[-1] - run[0] + 1))
    P = np.array([(x, y) for x, y, _ in pts])
    A = np.c_[2 * P, np.ones(len(P))]
    b = (P ** 2).sum(1)
    sol = np.linalg.lstsq(A, b, rcond=None)[0]
    cx, cy = sol[0], sol[1]
    r = np.sqrt(sol[2] + cx ** 2 + cy ** 2)
    th = float(np.median([t for *_, t in pts]))
    return cx, cy, r, th


def remove_ponytail(img):
    out = img.copy()
    cx, cy, r, th = fit_head(img)
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    ang = (np.degrees(np.arctan2(cy - yy, xx - cx)) + 360) % 360
    dist = np.hypot(xx - cx, yy - cy)
    sector = (ang <= 100) | (ang >= 345)
    inner = r - th / 2
    out[sector & (dist > inner - 1), 3] = 0
    # inside the head in that sector: make sure it is clean white (band roots)
    inside = sector & (dist <= inner - 1)
    out[inside, :3] = np.where(out[inside, :3].mean(axis=1, keepdims=True) > 140, 255, out[inside, :3])
    ink = np.median(img[(img[..., 3] > 200) & (cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY) < 60)][:, :3], axis=0)
    # redraw the outline over the erased sector with anti-aliasing (slightly longer arc so the ends join)
    layer = np.zeros((h, w), np.uint8)
    S = 8  # subpixel shift
    cv2.ellipse(layer, (int(cx * (1 << 3)), int(cy * (1 << 3))), (int(r * (1 << 3)), int(r * (1 << 3))), 0,
                -104, 14, 255, int(round(th)), cv2.LINE_AA, 3)
    m = layer.astype(np.float32)[..., None] / 255.0
    out[..., :3] = (out[..., :3] * (1 - m) + ink * m).astype(np.uint8)
    out[..., 3] = np.maximum(out[..., 3], layer)
    ys, xs = np.where(out[..., 3] > 10)
    return out[max(0, ys.min() - 4):ys.max() + 4, max(0, xs.min() - 4):xs.max() + 4]


def remove_band(img):
    out = img.copy()
    hsv = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2HSV)
    red = ((hsv[..., 0] < 14) | (hsv[..., 0] > 165)) & (hsv[..., 1] > 70) & (img[..., 3] > 0)
    red = cv2.dilate(red.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY) > 70)
    out[red, :3] = 250
    return out


if __name__ == "__main__":
    src, dst, kind = sys.argv[1:4]
    im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
    res = remove_ponytail(im) if kind == "man" else remove_band(im)
    cv2.imwrite(dst, res)
    print(dst)
