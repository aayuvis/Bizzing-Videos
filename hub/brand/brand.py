#!/usr/bin/env python3
"""Puts the channel's pictures together from the paper art, the films' own bee and the films' own lettering.

    brand.py   ->  youtube-banner.jpg (2560 x 1440) and youtube-picture.png (800 x 800)

YouTube crops the banner: phones show the middle 1546 x 423, computers up to 2560 x 423, TVs all of it. So the name, the
bee, the line and the six rooms all stay inside the phone strip, and the night runs on around them. The picture is shown as a circle.
art/hive.webp is one hive with a room for each app: the six characters are the apps' own, recut in paper (art/s-*.webp).
"""
import os, sys, cv2, numpy as np, skia
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../engine")); import stage
GOLD, CREAM, INK = "#f0b13c", "#fbf1dc", "#1d1a45"; CAM = (1.0, 0, 0, 0)
load = lambda n: cv2.cvtColor(cv2.imread(os.path.join(H, "art", n + ".webp")), cv2.COLOR_BGR2RGB)
pic = lambda a: skia.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy() if a.shape[2] == 3 else a.copy(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
def bee(c, f, x, y, h, rot=0):
    im, sh, m, w, hh = f.cut("bee", h); c.save(); c.translate(x, y); c.rotate(rot); c.drawImage(sh, -w / 2 - m + h * .03, -hh / 2 - m + h * .06); c.drawImage(im, -w / 2, -hh / 2); c.restore()
# each app's name, and the middle of the paper front of its room on the finished banner
ROOMS = [("Bee", 1536, 684), ("English", 1739, 684), ("Maths", 1941, 684), ("Geography", 1539, 901), ("India", 1741, 904), ("Money", 1937, 900)]; SAFE = (507, 509, 2053, 931)     # what a phone shows
def carve(c, f, t, x, y, px, wide):
    """A name cut into the front of a room: the dark paper behind shows through, the upper edge is in shadow and the lower edge catches the light."""
    ft = stage.font("fraunces-800", px); gs = f.glyphs(t, ft); gap = px * .004; tot = sum(a for _, a in gs) + gap * (len(gs) - 1); k = min(1, wide / tot); word = skia.Path(); word.setFillType(skia.PathFillType.kEvenOdd); X = 0
    for p, a in gs: word.addPath(p, X, 0); X += a + gap
    c.save(); c.translate(x - tot * k / 2, y + px * .30 * k); c.scale(k, k); c.save(); c.translate(px * .022, px * .045); c.drawPath(word, skia.Paint(AntiAlias=True, Color=stage.col("#fff6df", .75))); c.restore(); c.drawPath(word, skia.Paint(AntiAlias=True, Color=stage.col("#5a2438")))
    c.save(); c.clipPath(word, True); c.translate(px * .02, px * .045); q = stage.line("#1f0a18", px * .09, .55); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, px * .035)); c.drawPath(word, q); c.restore(); c.restore()
def banner():
    W, HH = 2560, 1440; f = stage.Film(os.path.join(H, "../films/origins-of-the-bee"), (W, HH)); s = skia.Surface(W, HH); c = s.getCanvas(); c.drawImage(pic(cv2.resize(load("hive"), (2580, HH), interpolation=cv2.INTER_AREA)[:, 10:2570]), 0, 0)
    trail = skia.Path(); trail.moveTo(560, 640); trail.cubicTo(640, 560, 730, 560, 742, 606); trail.cubicTo(750, 648, 690, 652, 700, 606); trail.cubicTo(716, 540, 850, 560, 960, 590); q = stage.line(CREAM, 5, .85); q.setPathEffect(skia.DashPathEffect.Make([1, 17], 0)); c.drawPath(trail, q)
    c.save(); c.translate(1050, 588); c.scale(-1, 1); bee(c, f, 0, 0, 138, -5); c.restore()
    for t, y0, px, wide, face in (("Bizzing Hive", .5050, .125, .310, GOLD), ("For kids who want more", .5930, .054, .295, CREAM)): c.save(); f.d_title(c, dict(t=t, x=950 / W, y=y0, px=px, wide=wide, face=face, back=INK), 99, 99, (0,), CAM, 0); c.restore()
    for name, x, y in ROOMS: carve(c, f, name, x, y, 32, 118); assert SAFE[0] < x - 70 and x + 70 < SAFE[2] and SAFE[1] < y - 20 and y + 18 < SAFE[3], f"{name} would be cut off on a phone"
    return s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
def picture():
    n = 1600; f = stage.Film(os.path.join(H, "../films/origins-of-the-bee"), (n, n)); a = load("cell"); k = round(a.shape[0] * .12); a = cv2.resize(a[k:-k, k:-k], (n, n), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); g = np.exp(-(((x - n / 2) ** 2 + (y - n / 2) ** 2) / (n * .24) ** 2))[..., None]; a = np.clip(a + g * (np.float32([255, 236, 190]) - a) * .62, 0, 255).astype(np.uint8)
    s = skia.Surface(n, n); c = s.getCanvas(); c.drawImage(pic(a), 0, 0); bee(c, f, n * .505, n * .485, round(n * .70), -5); return cv2.resize(s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3], (800, 800), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    b, p = banner(), picture(); cv2.imwrite(os.path.join(H, "youtube-banner.jpg"), cv2.cvtColor(b, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93]); cv2.imwrite(os.path.join(H, "youtube-picture.png"), cv2.cvtColor(p, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    for n in ("youtube-banner.jpg", "youtube-picture.png"): print(n, cv2.imread(os.path.join(H, n)).shape[1::-1], f"{os.path.getsize(os.path.join(H, n)) / 1e6:.2f} MB")
