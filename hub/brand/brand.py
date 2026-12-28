#!/usr/bin/env python3
"""Puts the channel's pictures together from the paper art, the films' own bee and the films' own lettering.

    brand.py   ->  youtube-banner.jpg (2560 x 1440) and youtube-picture.png (800 x 800)

YouTube crops the banner: phones show the middle 1546 x 423, computers up to 2560 x 423, TVs all of it. So the name and the
bee and the six apps stay in the middle, and the lit cells sit in the strip that computers show. The picture is shown as a circle.
The six mascots are the apps' own, recut in paper: art/s-*.webp, asked for in art.json with the app's logo as the reference.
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

APPS = [("bee", "Bee"), ("english", "English"), ("maths", "Maths"), ("geography", "Geography"), ("india", "India"), ("finance", "Money")]; SAFE = (507, 509, 2053, 931)     # what a phone shows
def mascot(n):
    """An app's character, lifted off its magenta sheet."""
    a = load("s-" + n).astype(np.float32); b = np.median(a[:12].reshape(-1, 3), 0); m = lambda q: np.minimum(q[..., 0], q[..., 2]) - q[..., 1]; al = np.clip((.60 - m(a) / max(60, m(b[None])[0])) / .42, 0, 1); al = cv2.GaussianBlur(cv2.erode(al, np.ones((3, 3))), (0, 0), .9)
    n_, lab, st, _ = cv2.connectedComponentsWithStats((al > .5).astype(np.uint8)); k = 1 + int(np.argmax(st[1:, 4])); al *= cv2.dilate((lab == k).astype(np.uint8), np.ones((9, 9))); edge = cv2.GaussianBlur((al < .98).astype(np.float32), (0, 0), 5) > .08
    a[..., 1] = np.where(edge, np.maximum(a[..., 1], np.minimum(a[..., 0], a[..., 2])), a[..., 1]); x, y, w, h = st[k, :4]; return np.dstack([a, al * 255])[max(0, y - 4):y + h + 4, max(0, x - 4):x + w + 4]
def hexagon():
    """One lit cell, cut out along its plum layer."""
    a = load("cell").astype(np.float32); n = a.shape[0]; cx, cy, r = .5014 * n, .5 * n, .402 * n; p = np.float32([(cx + r * np.sin(np.pi / 3 * i), cy - r * np.cos(np.pi / 3 * i)) for i in range(6)]); m = np.zeros((n, n), np.uint8); cv2.fillPoly(m, [np.int32(p * 16)], 255, cv2.LINE_AA, 4); x0, y0, x1, y1 = *np.int32(p.min(0)), *np.int32(p.max(0)); return np.dstack([a, m])[y0:y1, x0:x1]
def stick(c, a, cx, base, h, blur=9, al=.6, dy=8):
    """Puts one cut-out down with its shadow. base is its lowest edge."""
    h = round(h); w = round(a.shape[1] * h / a.shape[0]); r = a.copy(); r[..., :3] *= r[..., 3:] / 255; r = cv2.resize(r, (w, h), interpolation=cv2.INTER_AREA).clip(0, 255); r[..., :3] = np.minimum(r[..., :3], r[..., 3:]); m = 40; s = np.zeros((h + 2 * m, w + 2 * m, 4), np.float32); s[m:-m, m:-m, 3] = r[..., 3] * al; s[..., 3] = cv2.GaussianBlur(s[..., 3], (0, 0), blur)
    c.drawImage(pic(s.astype(np.uint8)), cx - w / 2 - m + dy * .4, base - h - m + dy); c.drawImage(pic(r.astype(np.uint8)), cx - w / 2, base - h); return cx - w / 2, base - h, cx + w / 2, base
def banner():
    W, HH = 2560, 1440; f = stage.Film(os.path.join(H, "../films/origins-of-the-bee"), (W, HH)); wall = cv2.resize(load("wall"), (W + 24, HH + 24), interpolation=cv2.INTER_AREA)[12:-12, 12:-12]
    y, x = np.mgrid[0:HH, 0:W].astype(np.float32); d = np.clip(1.12 - .62 * np.exp(-(((x - W / 2) / 800) ** 4 + ((y - HH / 2) / 215) ** 4)), 0, 1.12); wall = np.clip(cv2.GaussianBlur(wall, (0, 0), 1.6) * d[..., None], 0, 255).astype(np.uint8)
    s = skia.Surface(W, HH); c = s.getCanvas(); c.drawImage(pic(wall), 0, 0); src = load("cells"); place(c, cluster(src, LEFT, 5), 250, HH / 2, 392); place(c, cluster(src, RIGHT, 950), W - 250, HH / 2, 392)
    bee(c, f, 774, 600, 160, -4)
    c.save(); f.d_title(c, dict(t="Bizzing Hub", x=.533, y=.4085, px=.108, wide=.36, face=GOLD, back=INK), 99, 99, (0,), CAM, 0); c.restore()
    cell = hexagon(); step = 247
    for i, (n, name) in enumerate(APPS):
        X = W / 2 + (i - 2.5) * step; stick(c, cell, X, 890, 212, 14, .8, 10); b = stick(c, mascot(n), X, 872, 176, 6, .55, 6)
        assert SAFE[0] < b[0] and b[2] < SAFE[2] and SAFE[1] < b[1], f"{name} would be cut off on a phone"
        c.save(); f.d_tag(c, dict(t=name, x=X / W, y=866 / HH, px=.0225, rot=(-1) ** i * .8), 99, 99, (0,), CAM, 0); c.restore()
    return s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
def picture():
    n = 1600; f = stage.Film(os.path.join(H, "../films/origins-of-the-bee"), (n, n)); a = load("cell"); k = round(a.shape[0] * .12); a = cv2.resize(a[k:-k, k:-k], (n, n), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); g = np.exp(-(((x - n / 2) ** 2 + (y - n / 2) ** 2) / (n * .24) ** 2))[..., None]; a = np.clip(a + g * (np.float32([255, 236, 190]) - a) * .62, 0, 255).astype(np.uint8)
    s = skia.Surface(n, n); c = s.getCanvas(); c.drawImage(pic(a), 0, 0); bee(c, f, n * .505, n * .485, round(n * .70), -5); return cv2.resize(s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3], (800, 800), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    b, p = banner(), picture(); cv2.imwrite(os.path.join(H, "youtube-banner.jpg"), cv2.cvtColor(b, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93]); cv2.imwrite(os.path.join(H, "youtube-picture.png"), cv2.cvtColor(p, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    for n in ("youtube-banner.jpg", "youtube-picture.png"): print(n, cv2.imread(os.path.join(H, n)).shape[1::-1], f"{os.path.getsize(os.path.join(H, n)) / 1e6:.2f} MB")
