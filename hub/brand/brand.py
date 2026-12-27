#!/usr/bin/env python3
"""Puts the channel's pictures together from the paper art, the films' own bee and the films' own lettering.

    brand.py   ->  youtube-banner.jpg (2560 x 1440) and youtube-picture.png (800 x 800)

YouTube crops the banner: phones show the middle 1546 x 423, computers up to 2560 x 423, TVs all of it. So the name and the
bee stay in the middle, and the six subjects sit in the strip that computers show. The picture is shown as a circle.
"""
import os, sys, cv2, numpy as np, skia
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../engine")); import stage
GOLD, CREAM, INK = "#f0b13c", "#fbf1dc", "#1d1a45"; CAM = (1.0, 0, 0, 0)
load = lambda n: cv2.cvtColor(cv2.imread(os.path.join(H, "art", n + ".webp")), cv2.COLOR_BGR2RGB)
pic = lambda a: skia.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy() if a.shape[2] == 3 else a.copy(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
def bee(c, f, x, y, h, rot=0):
    im, sh, m, w, hh = f.cut("bee", h); c.save(); c.translate(x, y); c.rotate(rot); c.drawImage(sh, -w / 2 - m + h * .03, -hh / 2 - m + h * .06); c.drawImage(im, -w / 2, -hh / 2); c.restore()
# the outer edge of each lit cluster, traced on art/cells.webp at 2.838 pixels a step
LEFT = [(33, 464), (158, 240), (399, 238), (513, 39), (766, 39), (804, 62), (909, 260), (787, 458), (909, 660), (788, 878), (764, 884), (509, 884), (397, 680), (156, 676)]
RIGHT = [(50, 256), (167, 47), (186, 42), (442, 40), (558, 240), (798, 240), (919, 460), (798, 678), (559, 683), (443, 886), (181, 886), (167, 877), (50, 660), (167, 458)]
def cluster(src, pts, x0):
    k = 2.838; p = np.float32([((x0 * 4.3 + x / .66), (195 * 4.3 + y / .66)) for x, y in pts]); a, b = np.floor(p.min(0)).astype(int) - 4, np.ceil(p.max(0)).astype(int) + 4
    m = np.zeros((b[1] - a[1], b[0] - a[0]), np.uint8); cv2.fillPoly(m, [np.int32(np.round(p - a))], 255); return np.dstack([src[a[1]:b[1], a[0]:b[0]], m]).astype(np.float32)
def place(c, a, cx, cy, h):
    w = round(a.shape[1] * h / a.shape[0]); r = a.copy(); r[..., :3] *= r[..., 3:] / 255; r = cv2.resize(r, (w, h), interpolation=cv2.INTER_AREA).clip(0, 255); r[..., :3] = np.minimum(r[..., :3], r[..., 3:]); m = 90
    for blur, al, dy in ((34, .85, 16), (9, .7, 8)):
        s = np.zeros((h + 2 * m, w + 2 * m, 4), np.float32); s[m:-m, m:-m, 3] = r[..., 3] * al; s[..., 3] = cv2.GaussianBlur(s[..., 3], (0, 0), blur); c.drawImage(pic(s.astype(np.uint8)), cx - w / 2 - m, cy - h / 2 - m + dy)
    g = np.zeros((h + 2 * m, w + 2 * m, 4), np.float32); g[m:-m, m:-m, 3] = r[..., 3]; v = cv2.GaussianBlur(g[..., 3], (0, 0), 30) * .28; g[...] = np.dstack([v, v * .68, v * .25, v * 0]); p = skia.Paint(BlendMode=skia.BlendMode.kPlus)
    c.drawImage(pic(g.astype(np.uint8)), cx - w / 2 - m, cy - h / 2 - m, skia.SamplingOptions(), p); c.drawImage(pic(r.astype(np.uint8)), cx - w / 2, cy - h / 2)

def banner():
    W, HH = 2560, 1440; f = stage.Film(os.path.join(H, "../films/origins-of-the-bee"), (W, HH)); wall = cv2.resize(load("wall"), (W, round(W * 1536 / 2752)), interpolation=cv2.INTER_AREA); wall = cv2.resize(wall, (W + 24, HH + 24), interpolation=cv2.INTER_AREA)[12:-12, 12:-12]
    y, x = np.mgrid[0:HH, 0:W].astype(np.float32); d = np.clip(1.12 - .55 * np.exp(-(((x - W / 2) / 720) ** 4 + ((y - HH / 2) / 190) ** 4)), 0, 1.12); wall = np.clip(cv2.GaussianBlur(wall, (0, 0), 1.6) * d[..., None], 0, 255).astype(np.uint8)
    s = skia.Surface(W, HH); c = s.getCanvas(); c.drawImage(pic(wall), 0, 0); src = load("cells"); place(c, cluster(src, LEFT, 5), 262, HH / 2, 392); place(c, cluster(src, RIGHT, 950), W - 262, HH / 2, 392)
    bee(c, f, 706, 676, 288, -4)
    c.save(); f.d_title(c, dict(t="Bizzing Hub", x=.558, y=.462, px=.150, wide=.448, face=GOLD, back=INK), 99, 99, (0,), CAM, 0); c.restore()
    c.save(); f.d_tag(c, dict(t="Spelling  ·  English  ·  Maths  ·  Geography  ·  India  ·  Money", x=.5, y=.5575, px=.0345, rot=-.4), 99, 99, (0,), CAM, 0); c.restore()
    return s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
def picture():
    n = 1600; f = stage.Film(os.path.join(H, "../films/origins-of-the-bee"), (n, n)); a = load("cell"); k = round(a.shape[0] * .12); a = cv2.resize(a[k:-k, k:-k], (n, n), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); g = np.exp(-(((x - n / 2) ** 2 + (y - n / 2) ** 2) / (n * .24) ** 2))[..., None]; a = np.clip(a + g * (np.float32([255, 236, 190]) - a) * .62, 0, 255).astype(np.uint8)
    s = skia.Surface(n, n); c = s.getCanvas(); c.drawImage(pic(a), 0, 0); bee(c, f, n * .505, n * .485, round(n * .70), -5); return cv2.resize(s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3], (800, 800), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    b, p = banner(), picture(); cv2.imwrite(os.path.join(H, "youtube-banner.jpg"), cv2.cvtColor(b, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93]); cv2.imwrite(os.path.join(H, "youtube-picture.png"), cv2.cvtColor(p, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    for n in ("youtube-banner.jpg", "youtube-picture.png"): print(n, cv2.imread(os.path.join(H, n)).shape[1::-1], f"{os.path.getsize(os.path.join(H, n)) / 1e6:.2f} MB")
