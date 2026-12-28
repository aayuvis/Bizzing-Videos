"""The clay look: FILM["theme"] = "clay". Letters, signs and moving props are modelled in clay and lit from the top left, and
everything on the set moves twelve times a second, like stop-motion. The paper theatre in stage.py is untouched.

Props here work their own facts out: a film can't hand them a wrong answer.
"""
import math
import cv2, numpy as np, skia
import stage
from stage import back, clamp, col, io, out3, rng
NAVY, CREAM, WHITE, TANG, RASP, SKY, BUTTER, MINT, BROWN, PEACH, SEA = "#24325c", "#fff4dc", "#fffdf6", "#f58a3c", "#d93a68", "#6fc0e8", "#ffc93c", "#8fd6b4", "#7a4a34", "#f7b793", "#2f97c9"
LOOK = dict(step=12, glow=0, edge=.10, dim=(150, 205, 234), strings=False, curtain=(BUTTER, TANG, RASP, SKY), pill=CREAM, cap=NAVY, cap_now=RASP)
FACES = {"fraunces-800": "titan-one", "hanken-700": "baloo2-700", "hanken-500": "baloo2-700"}
LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

def _bumps(n=1024):
    """Thumb-soft lumps and a few fingerprints, so a flat bit of clay is never quite flat."""
    r = np.random.default_rng(3); z = np.zeros((n, n), np.float32)
    for s, a in ((4, .10), (15, .5), (46, 1.0)): x = cv2.GaussianBlur(np.pad(r.standard_normal((n, n)).astype(np.float32), 160, "wrap"), (0, 0), s)[160:-160, 160:-160]; z += a * x / x.std()
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(26): cx, cy, w = r.uniform(0, n), r.uniform(0, n), r.uniform(26, 48); d = np.hypot((x - cx) * r.uniform(.7, 1), y - cy - 20); z += .16 * np.sin(d * 1.05) * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / w ** 2)
    return z / z.std()
BUMP = _bumps()
def model(mask, h, bevel, seed=0, bump=1.0):
    """A mask becomes a rounded lump of clay in one colour. Returns straight-alpha RGBA floats."""
    H, W = mask.shape; d = cv2.distanceTransform((mask > .5).astype(np.uint8), cv2.DIST_L2, 5); q = np.clip(d / bevel, 0, 1); z = np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) * bevel; z = cv2.GaussianBlur(z, (0, 0), max(.8, bevel * .10))
    oy, ox = (seed * 131) % 1024, (seed * 377) % 1024; n = np.take(np.take(BUMP, np.arange(oy, oy + H) % 1024, 0), np.arange(ox, ox + W) % 1024, 1); z = z + n * bump * min(1.6, bevel * .055)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8; nz = 1 / np.sqrt(1 + gx * gx + gy * gy); nx, ny = -gx * nz, -gy * nz
    dif = np.clip(-.45 * nx - .62 * ny + .643 * nz, 0, 1); sp = np.clip(-.249 * nx - .342 * ny + .906 * nz, 0, 1) ** 30; lit = (.47 + .74 * dif)[..., None]; base = np.array(stage.rgb(h), np.float32)
    c = base * np.minimum(lit, 1) + (255 - base) * np.clip(lit - 1, 0, 1) * 1.2 + 255 * (.07 * sp)[..., None]; return np.dstack([c.clip(0, 255), mask * 255])
def over(a, b):
    """b laid on a, both straight alpha."""
    x, y = a[..., 3:] / 255, b[..., 3:] / 255; o = y + x * (1 - y); return np.dstack([(b[..., :3] * y + a[..., :3] * x * (1 - y)) / np.maximum(o, 1e-4), o * 255])
def image(a): p = a.copy(); p[..., :3] *= p[..., 3:] / 255; return skia.Image.fromarray(p.clip(0, 255).astype(np.uint8).copy(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
def ell(r): r = max(1, int(round(r))); return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
def lump(mask, layers, bevel, sh, seed=0, bump=1.0):
    """A soft shadow, then clay layers from the back: [(colour, how far it sticks out)]."""
    wide = cv2.dilate(mask, ell(layers[0][1])) if layers[0][1] >= 1 else mask; M = np.float32([[1, 0, sh * .45], [0, 1, sh]]); s = cv2.GaussianBlur(cv2.warpAffine(wide, M, mask.shape[::-1]), (0, 0), max(1, sh * .7)); a = np.dstack([np.full(mask.shape + (3,), (52, 40, 66), np.float32), s * 105])
    for i, (h, g) in enumerate(layers):
        m = cv2.dilate(mask, ell(g)) if g >= 1 else mask
        if i: k = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, bevel * .16], [0, 1, bevel * .28]]), m.shape[::-1]), (0, 0), max(.8, bevel * .22)); a = np.dstack([a[..., :3] * (1 - .42 * k[..., None]), a[..., 3]])
        a = over(a, model(m, h, bevel, seed + i, bump))
    return image(a)
def raster(w, h, paint):
    a = np.zeros((h, w, 4), np.uint8); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); paint(s.getCanvas()); s.flushAndSubmit() if hasattr(s, "flushAndSubmit") else None; return a[..., 3].astype(np.float32) / 255
_kept = {}
def keep(k, make):
    if k not in _kept:
        if len(_kept) > 500: _kept.pop(next(iter(_kept)))
        _kept[k] = make()
    return _kept[k]
def polygon(pts, h, bevel, sh=10, seed=0, bump=1.0, back_=None):
    """A clay tile from corner points in pixels. Returns the picture and where its corner goes."""
    p = np.array(pts, np.float32); m = int(bevel + sh * 2 + 6); x0, y0 = np.floor(p.min(0)) - m; w, hh = np.ceil(p.max(0) - (x0, y0) + m).astype(int)
    q = skia.Path(); q.moveTo(*(p[0] - (x0, y0)).tolist()); [q.lineTo(*(v - (x0, y0)).tolist()) for v in p[1:]]; q.close(); pt = skia.Paint(AntiAlias=True, Color=0xffffffff, PathEffect=skia.CornerPathEffect.Make(bevel * .9)); return lump(raster(int(w), int(hh), lambda c: c.drawPath(q, pt)), ([(back_, bevel * .5)] if back_ else []) + [(h, 0)], bevel, sh, seed, bump), x0, y0

# ------------------------------------------------------------------ how a clay film draws letters and signs
def letter(f, c, path, px, face, backing, a=1.0):
    if a <= .004: return
    b = path.getBounds(); k = (round(b.left(), 1), round(b.top(), 1), round(b.width(), 1), round(b.height(), 1), path.countPoints(), round(px, 1), face, backing)
    def make():
        m = int(px * .20) + 6; w, h = int(b.width()) + 2 * m, int(b.height()) + 2 * m; mask = raster(w, h, lambda q: (q.translate(m - b.left(), m - b.top()), q.drawPath(path, skia.Paint(AntiAlias=True, Color=0xffffffff)))); return lump(mask, ([(backing, px * .065)] if backing else []) + [(face, 0)], px * .085, px * .06, hash(k) % 97), b.left() - m, b.top() - m
    im, x, y = keep(k, make); p = skia.Paint(AntiAlias=True); p.setAlphaf(clamp(a)); c.drawImage(im, x, y, LIN, p)
def slab(w, h, face, r=None):
    w, h = int(round(w / 4) * 4), int(round(h / 2) * 2); m = 22; r = min(h / 2, r or h * .42)
    return keep(("slab", w, h, face, r), lambda: lump(raster(w + 2 * m, h + 2 * m, lambda c: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(m, m, m + w, m + h), r, r), skia.Paint(AntiAlias=True, Color=0xffffffff))), [(face, 0)], min(18, h * .2), 9, (w * 7 + h) % 91, .8)), m
def hang(f, c, path, adv, px, X, Y, t, seed, face, bk, now, g, i, wrong=None, w="", x=None, tt=0, _sub=False, fall=None):
    """A clay letter drops in, squashes as it lands and springs back."""
    if t < -.40 or g >= 1: return
    q = clamp((t + .40) / .40); up = (1 - q * q) * (Y + px); s = 1 - .38 * math.exp(-8 * t) * math.cos(19 * t) if t > 0 else 1.12; c.save(); c.translate(X, Y - up + g * g * f.H * 1.1); c.rotate(seed * 3 + (0 if t > 0 else seed * 14 * (1 - q))); c.scale(1 / math.sqrt(max(.3, s)), s); c.translate(-adv / 2, 0); f.letter(c, path, px, face, bk); c.restore()
def d_tag(f, c, x, t, T, key, cam, now):
    """A small clay sign with a few words on it."""
    W, H = f.W, f.H; px = x.get("px", .042) * W; ft = stage.font("hanken-700", px); s = x["t"]; w = ft.measureText(s); pad = px * .62; hh = px * 1.62; ww = w + 2 * pad; q = clamp(t / .38); g = f.gone(x, t)
    if q <= 0 or g >= 1: return
    al = x.get("align", "mid"); X = x.get("x", .5) * W + {"mid": 0, "left": ww / 2, "right": -ww / 2}[al]; Y = x.get("y", .85) * H + hh / 2; k = max(.02, back(q, 2.2)) * (1 - g); c.translate(X, Y); c.rotate(x.get("rot", -1.2)); c.scale(k, k); im, m = slab(ww, hh, x.get("face", CREAM)); c.drawImage(im, -ww / 2 - m, -hh / 2 - m, LIN); c.drawString(s, -w / 2, px * .335, ft, skia.Paint(AntiAlias=True, Color=col(x.get("ink", NAVY))))
def clean(a):
    """Takes the green light of the drawing's background off skin, cream and brown, and stops yellow going lime. Blues are left alone."""
    r, g, b = (a[..., i].astype(np.float32) for i in range(3)); hi, lo = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b); sat = (hi - lo) / np.maximum(hi, 1); k = np.clip((.66 - sat) / .14, 0, 1); cap = (.56 * r + .44 * b + 2) * k + .84 * r * (1 - k); o = a.copy(); o[..., 1] = np.where(r >= b, np.minimum(g, cap), g).astype(a.dtype); return o
def dress(f):
    f.look = {**LOOK, "clean": clean}; stage.FACES.clear(); stage.FACES.update(FACES); stage.GRAIN = np.clip(1 + .022 * BUMP[:768, :768], .85, 1.12); stage._paper.clear(); import functools
    for n, fn in (("letter", letter), ("hang", hang), ("d_tag", d_tag)): setattr(f, n, functools.partial(fn, f))
    f.props = [__import__("clay"), __import__("props")]

# ------------------------------------------------------------------ things that must be true
def ball(r, h): r = int(r); m = 10; return keep(("ball", r, h), lambda: lump(raster(2 * r + 2 * m, 2 * r + 2 * m, lambda c: c.drawCircle(r + m, r + m, r, skia.Paint(AntiAlias=True, Color=0xffffffff))), [(h, 0)], r * .95, max(2, r * .2), r, .5)), r + m
def d_cells(f, c, x, t, T, key, cam, now):
    """n honey cells that fill one at a time: a count nobody can get wrong. over: how long the filling takes."""
    n, per, W, H = x["n"], x.get("per", 8), f.W, f.H; r = W * .86 / (per + .5) / math.sqrt(3); dx, dy = r * math.sqrt(3), r * 1.5; rows = math.ceil(n / per); X0 = W / 2 - dx * (per - .5) / 2 + 0; Y0 = x.get("y", .3) * H; full = n * clamp(t / x.get("over", 3.0)) if x.get("fill", True) else 0
    hexa = lambda k: [(k * math.sin(math.pi / 3 * j), -k * math.cos(math.pi / 3 * j)) for j in range(6)]
    for on in (False, True):
        for i in range(n):
            if (i < full) != on: continue
            a, b = divmod(i, per); X, Y = X0 + dx * (b + (.5 if a % 2 else 0)), Y0 + dy * a; im, ox, oy = keep(("cell", round(r), on, i % 5), lambda: polygon(hexa(r * .93), (BUTTER if i % 5 else TANG) if on else CREAM, r * .24, 7, i % 5)); k = 1 + (.35 * math.exp(-7 * max(0, (full - i) * x.get("over", 3.0) / n)) if on else 0); k *= back(clamp(t / .4 + 1 - a * .1), 1.4) if not on else 1
            c.save(); c.translate(X, Y); c.scale(k, k); c.drawImage(im, ox, oy, LIN); c.restore()
def d_tiles(f, c, x, t, T, key, cam, now):
    """A 3-4-5 triangle with a square on each side. The tiles on the two short sides are the only tiles there are, and they move into the big square. small, mid, go: when each happens."""
    a, b = 3, 4; h = math.hypot(a, b); assert h == 5 and a * a + b * b == h * h; W, H = f.W, f.H; U = x.get("u", .088) * W; tt = t + x.get("at", 0); X0, Y0 = x.get("x", .5) * W - 2 * U, x.get("y", .42) * H + 1.5 * U
    P = lambda p: (X0 + p[0] * U, Y0 + p[1] * U); ang = math.atan2(a, b); ux, uy = math.cos(ang), math.sin(ang); nx, ny = math.sin(ang), -math.cos(ang); q = back(clamp(t / .5), 1.6)
    c.save(); c.translate(*P((1.4, -1))); c.scale(q, q); c.translate(*[-v for v in P((1.4, -1))])
    if tt > x["small"] - .5:
        tray = keep(("tray", round(U)), lambda: polygon([P((0, -a)), P((b, 0)), P((b + 5 * nx, 5 * ny)), P((5 * nx, -a + 5 * ny))], CREAM, U * .16, 12, 5)); k = clamp((tt - x["small"] + .5) / .4); p = skia.Paint(AntiAlias=True); p.setAlphaf(k); c.drawImage(tray[0], tray[1], tray[2], LIN, p)
    tri = keep(("tri", round(U)), lambda: polygon([P((.10, -a + .22)), P((b - .30, -.10)), P((.10, -.10))], BUTTER, U * .22, 14, 9)); c.drawImage(tri[0], tri[1], tri[2], LIN); s = .55 * U; c0 = P((.24, -.24)); pn = stage.line(NAVY, U * .07); c.drawLine(c0[0], c0[1] - s, c0[0] + s, c0[1] - s, pn); c.drawLine(c0[0] + s, c0[1] - s, c0[0] + s, c0[1], pn); c.restore()
    home = [((-a + i + .5, -a + j + .5), RASP, x["small"] + (i + j * a) * .05) for j in range(a) for i in range(a)] + [((i + .5, j + .5), TANG, x["mid"] + (i + j * b) * .035) for j in range(b) for i in range(b)]; spots = [(r_, s_) for r_ in range(5) for s_ in range(5)]
    for n, ((hx, hy), hue, when) in enumerate(home):
        k = clamp((tt - when) / .3)
        if k <= 0: continue
        r_, s_ = spots[n]; ex, ey = (s_ + .5) * ux + (r_ + .5) * nx, -a + (s_ + .5) * uy + (r_ + .5) * ny; m = io((tt - x["go"] - n * .055) / .75); gx, gy = hx + (ex - hx) * m, hy + (ey - hy) * m - 1.5 * math.sin(math.pi * m); X, Y = P((gx, gy)); im, ox, oy = keep(("tile", round(U), hue, n % 4), lambda: polygon([(-.45 * U, -.45 * U), (.45 * U, -.45 * U), (.45 * U, .45 * U), (-.45 * U, .45 * U)], hue, U * .17, 8, n % 4))
        c.save(); c.translate(X, Y); c.rotate(math.degrees(ang) * m); z = back(k, 2) * (1 + .18 * math.sin(math.pi * m)); c.scale(z, z); c.drawImage(im, ox, oy, LIN); c.restore()
def waffle(a, b, least=.006):
    """Every triangle in the waffle cone: the first, its mirror, then ever smaller ones between two lines. Each has a square corner and the first one's shape."""
    assert a < b; A, B, B2, C = (0, 0), (-a, -b), (a, -b), (0, -b); out = [(A, C, B), (A, C, B2)]; onBD = lambda x: -b - (x + a) * a / b; onAD = lambda y: -y * a / b; p, q = B, B2; up = True
    while math.dist(p, q) > least:
        r = (q[0], onBD(q[0])) if up else (onAD(q[1]), q[1]); out.append((p, q, r)); p, q, up = q, r, not up
    for u, v, w in out:
        s = sorted((math.dist(u, v), math.dist(v, w), math.dist(u, w))); assert abs(s[0] / s[1] - a / b) < 1e-6 and abs(s[0] ** 2 + s[1] ** 2 - s[2] ** 2) < 1e-9
    return out
def d_waffle(f, c, x, t, T, key, cam, now):
    """The waffle cone, piece by piece. gap: seconds between pieces, which get quicker as they get smaller."""
    L = waffle(.62, 1.0); W, H = f.W, f.H; pts = [p for tr in L for p in tr]; w = max(p[0] for p in pts) - min(p[0] for p in pts); hh = -min(p[1] for p in pts); S = min(x.get("w", .74) * W / w, x.get("h", .46) * H / hh); X0 = x.get("x", .5) * W - (max(p[0] for p in pts) + min(p[0] for p in pts)) / 2 * S; Y0 = x.get("y", .66) * H; hue = (BUTTER, TANG, RASP, PEACH, SKY); at = 0
    for i, tr in enumerate(L):
        g = x.get("gap", .42) * max(.22, .86 ** i); q = clamp((t - at) / .35); at += g; size = math.dist(tr[0], tr[2]) * S
        if q <= 0 or size < 5: continue
        cx, cy = sum(p[0] for p in tr) / 3, sum(p[1] for p in tr) / 3; k = 1 - min(.05, 5 / size); im, ox, oy = keep(("waf", i, round(S)), lambda: polygon([((cx + (p[0] - cx) * k) * S, (cy + (p[1] - cy) * k) * S) for p in tr], hue[i % 5], min(20, size * .07), min(10, size * .05), i)); c.save(); c.translate(X0 + cx * S, Y0 + cy * S - (1 - q * q) * H * .12); z = back(q, 1.8); c.scale(z, z); c.translate(-cx * S, -cy * S); c.drawImage(im, ox, oy, LIN); c.restore()
def deep(q): return .10 + .90 * clamp((.92 - q) / .50) ** .8          # how deep the sea is, 1 out at sea, shallow by the shore
def d_quake(f, c, x, t, T, key, cam, now):
    """The sea cut open. At `jump` a block of sea floor rises; the hump of water above it runs to the shore at the speed of a long wave (the square root of the depth) and grows as the water gets shallow."""
    tt = t + x.get("at", 0) - x["jump"]; w, h = f.W // 2, f.H // 2; xs = np.linspace(0, 1, w); D = np.array([deep(q) for q in xs]); top, sea = x.get("y", .34) * h, .27 * h; p = .18; k = 0
    if tt > 0:
        s = 0
        while s < tt * x.get("speed", .20): p += .004 * math.sqrt(deep(p)); s += .004
    up = back(clamp(tt / .35), 1.5) if tt > 0 else 0; amp = .030 * h * up * (deep(.18) / deep(min(p, .86))) ** .25 * 1.25; wid = .085 * math.sqrt(deep(min(p, .86))) + .035; hump = amp * np.exp(-((xs - min(p, .84)) / wid) ** 2); swell = .0022 * h * np.sin(xs * 40 + now * 2.4)
    surf = top - hump - swell; floor = top + sea * D - .045 * h * up * (1 / (1 + np.exp(-(xs - .08) * 160)) - 1 / (1 + np.exp(-(xs - .28) * 160))); floor = np.where(xs > .92, top + sea * .10 - (xs - .92) * h * .55, floor); yy = np.arange(h, dtype=np.float32)[:, None]
    water = np.clip(yy - surf[None] + .5, 0, 1) * (floor[None] > surf[None] - 2); ground = np.clip(yy - floor[None] + .5, 0, 1).astype(np.float32); water = water.astype(np.float32); a = model(water, SEA, 9, 4, .7); a = over(a, model(ground, "#d99a5b", 11, 8)); lift = ((xs > .08) & (xs < .28))[None] * ground
    if up: a = over(a, model(lift.astype(np.float32), TANG, 9, 2))          # the whole block of rock goes up, right down to the bottom of the picture
    c.save(); c.scale(2, 2); c.drawImage(image(a), 0, 0, LIN); c.restore(); f.crest = min(p, .84)
    if x.get("arrow") and tt > .9: X, Y = f.W * min(p, .84), 2 * (top - amp) - .045 * f.H; pn = stage.line(NAVY, 13); [c.drawLine(X - 90, Y, X + 70, Y, pn), c.drawLine(X + 70, Y, X + 34, Y - 32, pn), c.drawLine(X + 70, Y, X + 34, Y + 32, pn)]
def d_fizz(f, c, x, t, T, key, cam, now):
    """Foam: small bubbles that swell and pop all along a strip of sea."""
    W, H = f.W, f.H
    for i in range(x.get("n", 70)):
        r = rng("fizz", *key, i); life = r.uniform(.5, 1.2); q = ((now + r.uniform(0, 9)) / life) % 1; g = int((now + 9) / life); r2 = rng("fizz", *key, i, g); X, Y = x.get("x0", 0) + (x.get("x1", 1) - x.get("x0", 0)) * r2.uniform(0, 1), x.get("y0", .4) + (x.get("y1", .5) - x.get("y0", .4)) * r2.uniform(0, 1); s = r2.uniform(.006, .021) * (.5 + .8 * (Y - x.get("y0", .4)) / max(.01, x.get("y1", .5) - x.get("y0", .4))) * W * out3(q * 1.6) * (1 if q < .86 else 0) * clamp(t / .5)
        if s > 2: im, m = ball(24, WHITE); c.save(); c.translate(X * W, Y * H - q * .012 * H); c.scale(s / 24, s / 24); c.drawImage(im, -m, -m, LIN); c.restore()
def nested(depth=60):
    v = 1.0
    for k in range(depth, 1, -1): v = math.sqrt(1 + k * v)
    return v
def d_chalk(f, c, x, t, T, key, cam, now):
    """Chalk on a slate, written from left to right. sum="root" writes Ramanujan's own endless square root for 3. wipe: when it is rubbed out, leaving a faint ghost."""
    W, H = f.W, f.H; tt = t + x.get("at", 0); X0, Y0, wide = x.get("x0", .2) * W, x.get("y", .4) * H, x.get("wide", .6) * W; c.saveLayer(None, None); p = skia.Paint(AntiAlias=True, Color=skia.Color(250, 248, 238, 238)); ln = lambda w: skia.Paint(AntiAlias=True, Color=skia.Color(250, 248, 238, 238), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join); L = x["lines"] if "lines" in x else ["root"]; per = x.get("over", 1.6)
    for n, s in enumerate(L):
        q = clamp((t - n * per) / per); y = Y0 + n * x.get("gap", .075) * H
        if q <= 0: continue
        c.save(); c.clipRect(skia.Rect(0, 0, X0 + wide * 1.06 * q, H))
        if s == "root":
            assert abs(nested() - 3) < 1e-9; G = ["1+2", "1+3", "1+4", "…"]; f1 = stage.font("hanken-700", 100); px = wide / (sum(f1.measureText(q_) for q_ in ("3 = ", *G)) / 100 + .1 + .51 * len(G)); ft = stage.font("hanken-700", px); X = X0; c.drawString("3 =", X, y, ft, p); X += ft.measureText("3 = ") + px * .1; end = X0 + wide
            for k in range(1, 5): hgt = y - px * (.80 + .13 * (5 - k)); r = skia.Path(); r.moveTo(X, y - px * .28); r.lineTo(X + px * .10, y - px * .34); r.lineTo(X + px * .24, y + px * .08); r.lineTo(X + px * .40, hgt); r.lineTo(end, hgt); c.drawPath(r, ln(px * .055)); X += px * .46; g = G[k - 1]; c.drawString(g, X, y, ft, p); X += ft.measureText(g) + px * .05
        else: px = x.get("px", .06) * W; ft = stage.font("hanken-700", px); c.drawString(s, X0, y, ft, p)
        c.restore()
    if "wipe" in x and tt > x["wipe"]:
        q = clamp((tt - x["wipe"]) / x.get("rub", 1.0)); n = 80; pts = [(X0 + wide * (.5 + .56 * math.sin(math.pi * (3 * j / n - .5))), Y0 + (-.055 + (len(L) - 1) * x.get("gap", .075) * j / n + .05 * j / n) * H) for j in range(int(n * q) + 1)]; r = skia.Path(); r.moveTo(*pts[0]); [r.lineTo(*z) for z in pts[1:]]; e = ln(W * .17); e.setBlendMode(skia.BlendMode.kDstOut); e.setColor(skia.Color(0, 0, 0, 236)); c.drawPath(r, e); f.rub = pts[-1]
    c.restore()
    if x.get("by") and tt > x["wipe"] - .5:          # whatever does the rubbing: its lowest point is on the slate
        q = clamp((tt - x["wipe"] + .5) / .5); X, Y = f.rub if tt > x["wipe"] else (X0 + wide * -.06, Y0 - .055 * H); im, sh, m, w, h = f.cut(x["by"], x.get("h", .2) * H); c.save(); c.translate(X + (1 - q) * W, Y + .02 * H); c.translate(-w * x.get("tip", .34) - m, -h - m); c.drawImage(im, 0, 0, LIN); c.restore()

if __name__ == "__main__":
    # clay.py mat FILE: the plain sheet of blue clay, made here because a drawn one grows houses and people
    import sys; assert sys.argv[1] == "mat"; m = np.ones((1920, 1080), np.float32); b = np.tile(BUMP, (2, 2))[:1920, :1080]; gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3) / 8; y, x = np.mgrid[0:1920, 0:1080].astype(np.float32); lit = 1 + 1.5 * (.45 * gx + .62 * gy) - .10 * ((x / 1080 - .35) ** 2 + (y / 1920 - .3) ** 2); a = np.array(stage.rgb(SKY), np.float32) * lit[..., None]; cv2.imwrite(sys.argv[2], a.clip(0, 255).astype(np.uint8)[..., ::-1], [1, 92])
