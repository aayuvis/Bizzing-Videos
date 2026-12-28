#!/usr/bin/env python3
"""Puts the channel's pictures together from the paper art, the films' own bee and the films' own lettering.

    brand.py   ->  youtube-banner.jpg (2560 x 1440) and youtube-picture.png (800 x 800)

YouTube crops the banner: phones show the middle 1546 x 423, computers up to 2560 x 423, TVs all of it. So the name, the
bee, the line and the six apps all stay inside the phone strip, and the wall runs on around them. The picture is shown as a circle.
The six mascots are the apps' own, recut in paper: art/s-*.webp, asked for in art.json with the app's logo as the reference.
"""
import os, sys, cv2, numpy as np, skia
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../engine")); import stage
GOLD, CREAM, INK = "#f0b13c", "#fbf1dc", "#1d1a45"; CAM = (1.0, 0, 0, 0)
load = lambda n: cv2.cvtColor(cv2.imread(os.path.join(H, "art", n + ".webp")), cv2.COLOR_BGR2RGB)
pic = lambda a: skia.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy() if a.shape[2] == 3 else a.copy(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
def bee(c, f, x, y, h, rot=0):
    im, sh, m, w, hh = f.cut("bee", h); c.save(); c.translate(x, y); c.rotate(rot); c.drawImage(sh, -w / 2 - m + h * .03, -hh / 2 - m + h * .06); c.drawImage(im, -w / 2, -hh / 2); c.restore()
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
def cell(c, f, art, n, name, X, Y, h):
    """One app in one cell of the comb: its character sits behind a front sheet of paper, and its name is cut through that sheet, so the light inside shines through the letters."""
    w = h * np.sqrt(3) / 2; stick(c, art, X, Y + h / 2, h, 13, .8, 9); hx = skia.Path(); [(hx.lineTo if k else hx.moveTo)(X + h * .497 * np.sin(np.pi / 3 * k), Y - h * .497 * np.cos(np.pi / 3 * k)) for k in range(6)]; hx.close()
    m = mascot(n); q = min(h * .70, w * .90 * m.shape[0] / m.shape[1]); top = Y + h * .125; c.save(); c.clipPath(hx, True); box = stick(c, m, X, Y - h * .385 + q, q, 6, .55, 5)
    wave = skia.Path(); wave.moveTo(X - w * .52, top + h * .015); wave.cubicTo(X - w * .26, top - h * .075, X - w * .14, top + h * .085, X + w * .06, top + h * .02); wave.cubicTo(X + w * .24, top - h * .04, X + w * .34, top + h * .05, X + w * .52, top - h * .03); wave.lineTo(X + w, Y + h); wave.lineTo(X - w, Y + h); wave.close(); front = skia.Op(hx, wave, skia.PathOp.kIntersect_PathOp)
    c.save(); c.translate(0, -5); c.drawPath(front, stage.shade(.85, 8)); c.restore(); c.drawPath(front, stage.fill("#7a4a7c")); c.save(); c.translate(0, h * .026); c.drawPath(front, stage.shade(.55, 4)); c.drawPath(front, stage.fill("#33296f")); c.restore(); c.restore()
    px = h * .186; ft = stage.font("fraunces-800", px); gs = f.glyphs(name, ft); gap = px * .035; tot = sum(a for _, a in gs) + gap * (len(gs) - 1); k = min(1, w * .83 / tot); word = skia.Path(); x = 0
    for p, a in gs: word.addPath(p, x, 0); x += a + gap
    c.save(); c.translate(X - tot * k / 2, Y + h * .305); c.scale(k, k); glow = skia.Paint(AntiAlias=True, Color=stage.col("#ff9d2e", .60), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, px * .16)); c.drawPath(word, glow)
    lit = skia.GradientShader.MakeLinear([skia.Point(0, -px * .75), skia.Point(0, px * .1)], [stage.col("#fff3cf"), stage.col("#ffd263")]); c.drawPath(word, skia.Paint(AntiAlias=True, Shader=lit)); c.save(); c.clipPath(word, True); c.translate(px * .012, px * .022); inner = stage.line("#7a3a10", px * .035, .5); inner.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, px * .012)); c.drawPath(word, inner); c.restore(); c.restore()
    return X - w / 2, Y - h / 2, X + w / 2, Y + h / 2
def banner():
    W, HH = 2560, 1440; f = stage.Film(os.path.join(H, "../films/origins-of-the-bee"), (W, HH)); wall = cv2.resize(load("wall"), (W + 24, HH + 24), interpolation=cv2.INTER_AREA)[12:-12, 12:-12]
    y, x = np.mgrid[0:HH, 0:W].astype(np.float32); d = np.clip(1.12 - .62 * np.exp(-(((x - W / 2) / 800) ** 4 + ((y - HH / 2) / 215) ** 4)), 0, 1.12); wall = np.clip(cv2.GaussianBlur(wall, (0, 0), 1.6) * d[..., None], 0, 255).astype(np.uint8)
    s = skia.Surface(W, HH); c = s.getCanvas(); c.drawImage(pic(wall), 0, 0)
    trail = skia.Path(); trail.moveTo(812, 606); trail.cubicTo(900, 640, 985, 640, 1010, 590); trail.cubicTo(1028, 548, 966, 530, 962, 576); trail.cubicTo(958, 632, 1100, 640, 1196, 566); q = stage.line(CREAM, 5, .8); q.setStrokeCap(skia.Paint.kRound_Cap); q.setPathEffect(skia.DashPathEffect.Make([1, 17], 0)); c.drawPath(trail, q); bee(c, f, 730, 594, 150, -4)
    for t, y0, px, wide, face in (("Bizzing Hub", .5035, .118, .285, GOLD), ("For kids who want more", .5885, .050, .270, CREAM)): c.save(); f.d_title(c, dict(t=t, x=899 / W, y=y0, px=px, wide=wide, face=face, back=INK), 99, 99, (0,), CAM, 0); c.restore()
    art = hexagon(); h = 232; dx, dy = h * np.sqrt(3) / 2 + 6, h * .75 + 5; x0 = 2044 - 3 * dx + 3
    for i, (n, name) in enumerate(APPS):
        b = cell(c, f, art, n, name, x0 + (i % 3) * dx + (dx / 2 if i > 2 else 0), HH / 2 - dy / 2 + (i // 3) * dy, h); assert SAFE[0] < b[0] and b[2] < SAFE[2] and SAFE[1] < b[1] and b[3] < SAFE[3], f"{name} would be cut off on a phone: {b}"
    return s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
def picture():
    n = 1600; f = stage.Film(os.path.join(H, "../films/origins-of-the-bee"), (n, n)); a = load("cell"); k = round(a.shape[0] * .12); a = cv2.resize(a[k:-k, k:-k], (n, n), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); g = np.exp(-(((x - n / 2) ** 2 + (y - n / 2) ** 2) / (n * .24) ** 2))[..., None]; a = np.clip(a + g * (np.float32([255, 236, 190]) - a) * .62, 0, 255).astype(np.uint8)
    s = skia.Surface(n, n); c = s.getCanvas(); c.drawImage(pic(a), 0, 0); bee(c, f, n * .505, n * .485, round(n * .70), -5); return cv2.resize(s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3], (800, 800), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    b, p = banner(), picture(); cv2.imwrite(os.path.join(H, "youtube-banner.jpg"), cv2.cvtColor(b, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93]); cv2.imwrite(os.path.join(H, "youtube-picture.png"), cv2.cvtColor(p, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    for n in ("youtube-banner.jpg", "youtube-picture.png"): print(n, cv2.imread(os.path.join(H, n)).shape[1::-1], f"{os.path.getsize(os.path.join(H, n)) / 1e6:.2f} MB")
