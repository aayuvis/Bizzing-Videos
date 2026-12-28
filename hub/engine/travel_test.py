"""A moving test of two looks: Travel Camera (a fast 50 mm lens and a rangefinder) and Postcard (painted cards you fly into)."""
import sys, math, os, subprocess as sp, numpy as np, cv2, skia, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stage
from stage import clamp, io, out3, back
cv2.setNumThreads(1)
O = os.environ.get("TEST_DIR", "/tmp") + "/"; HUB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART = [HUB + "/art/travel", HUB + "/art/postcard"]; W, H, FPS = 1080, 1920, 24
LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
class F: pass
def film(): f = F(); f.art = ART; f.build = O; f.W, f.H = W, H; return f
_k = {}
def lens(name):
    """The sharp picture, how near everything is, and the same picture blurred five ways by a round lens opening (in light, so bright spots stay bright)."""
    if name not in _k:
        s = stage.Set(film(), name); lin = (s.img.astype(np.float32) / 255) ** 2.2; hot = lin * (1 + 5 * np.clip(lin.mean(2, keepdims=True) - .62, 0, 1)); L = [s.img.astype(np.float32)]
        for r in (6, 13, 26, 44):
            q = 4 if r > 20 else 2; sm = cv2.resize(hot, None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA); n = max(1, r // q); d = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1)).astype(np.float32); L.append(cv2.resize(cv2.filter2D(sm, -1, d / d.sum(), borderType=cv2.BORDER_REFLECT), (s.w, s.h), interpolation=cv2.INTER_CUBIC).clip(0, 1) ** (1 / 2.2) * 255)
        _k[name] = (s, L, cv2.resize(s.d, (s.w, s.h)))
    return _k[name]
def shoot(name, focus, open_=1.0, **cam):
    """One frame: focus is how near the sharp spot is, 0 far to 1 near."""
    s, L, d = lens(name); at = (6, 13, 26, 44); c = np.clip(np.abs(d - focus) - .055, 0, 1) * 105 * open_; c = cv2.GaussianBlur(cv2.max(c, cv2.GaussianBlur(c, (0, 0), 7) * (d > focus)), (0, 0), 3); out = L[0].copy(); lo = 0.0
    for r, b in zip(at, L[1:]): k = np.clip((c - lo) / (r - lo), 0, 1)[..., None]; out += (b - out) * k; lo = r
    keep = s.img; s.img = out.clip(0, 255).astype(np.uint8); a = s.frame(**cam); s.img = keep; return a
def canvas(a): a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(); return a, skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas()
line = stage.line
def finder(a, off, x, y, seen=1.0):
    """Looking through a rangefinder: bright frame lines, and a small patch where two pictures slide together until they are one."""
    m, n = 150, 105; X, Y = int(x * W), int(y * H); y0, y1, x0, x1 = Y - n, Y + n, X - m, X + m; p = a[y0:y1, x0:x1].astype(np.float32); o = int(off); q = np.roll(a, o, 1)[y0:y1, x0:x1].astype(np.float32); a = a.copy(); a[y0:y1, x0:x1] = (p * (1 - .5 * seen) + q * .5 * seen + np.float32([20, 16, 0]) * seen).clip(0, 255)
    a, c = canvas(a); k = .9 * seen; M, T, B, l = 74, 210, 1500, 150; pt = line("#ffffff", 7, k); [c.drawPath(z, pt) for z in [skia.Path().moveTo(u, v + s2 * l).lineTo(u, v).lineTo(u + s1 * l, v) for u, v, s1, s2 in ((M, T, 1, 1), (W - M, T, -1, 1), (M, B, 1, -1), (W - M, B, -1, -1))]]; c.drawRect(skia.Rect(x0, y0, x1, y1), line("#fff3b0", 3, .55 * k)); return a[..., :3].copy()
RAD = (0, 5, 10, 18, 30, 46)
def layer(name, h, part=0):
    """A cut-out at one height, blurred six ways by a round lens opening. Edges blur with it, so nothing is torn."""
    k = ("L", name, h)
    if k not in _k:
        a = stage.cutout(stage.find(ART, "s-" + name))[part].astype(np.float32); w = int(a.shape[1] * h / a.shape[0]); a = cv2.resize(np.dstack([a[..., :3] * a[..., 3:] / 255, a[..., 3]]), (w, h), interpolation=cv2.INTER_AREA); m = 60; a = cv2.copyMakeBorder(a, m, m, m, m, cv2.BORDER_CONSTANT); 
        if name == "tpost": a[-m:] = a[-m - 1:-m]                       # it runs on out of the picture
        al = a[..., 3:] / 255; lin = np.dstack([(a[..., :3] / 255 / np.maximum(al, 1e-3)).clip(0, 1) ** 2 * al, al]); out = []
        for r in RAD:
            if r: d = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * (r // 2) + 1,) * 2).astype(np.float32); z = cv2.resize(lin, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); z = cv2.resize(cv2.filter2D(z, -1, d / d.sum(), borderType=cv2.BORDER_CONSTANT), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
            else: z = lin
            z = np.dstack([np.sqrt((z[..., :3] / np.maximum(z[..., 3:], 1e-3)).clip(0, 1)) * z[..., 3:] * 255, z[..., 3] * 255]); z[..., :3] = np.minimum(z[..., :3], z[..., 3:]); out.append(skia.Image.fromarray(z.clip(0, 255).astype(np.uint8).copy(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
        _k[k] = (out, w, m)
    return _k[k]
def put(c, name, h, x, y, blur, z=1.0, rot=0.0, mid=False, flip=False, a=1.0):
    """Feet at x, y (or its middle there), out of focus by blur pixels: two neighbouring blurs are mixed."""
    im, w, m = layer(name, h); i = max(0, min(len(RAD) - 2, next((j for j, r in enumerate(RAD) if r > blur), len(RAD) - 1) - 1)); q = clamp((blur - RAD[i]) / (RAD[i + 1] - RAD[i])); c.save(); c.translate(x, y); c.rotate(rot); c.scale(z * (-1 if flip else 1), z); X, Y = -w / 2 - m, (-h / 2 if mid else -h) - m
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    c.drawImage(im[i], X, Y, LIN); 
    if q > .01: P = skia.Paint(AntiAlias=True); P.setAlphaf(q); c.drawImage(im[i + 1], X, Y, LIN, P)
    if a < 1: c.restore()
    c.restore()
TT = [("hero-plate", 0.0, 3.0), ("road-deep", 3.0, 5.8), ("boat-plate", 5.8, 8.8)]; END = 11.4; SNAP = .62
def scene(name, u, p):
    """u: seconds in, p: 0 to 1. The focus is pulled from one thing to another."""
    q = io((u - .55) / 1.05)
    if name == "hero-plate":                                   # far to near: the valley first, then the girl
        a = shoot(name, .10 + .80 * q, 1.0, z=1.08 + .06 * p, px=.1 - .1 * p, py=-.1, dolly=-.02 + .05 * p, slide=.012 - .024 * p); a, c = canvas(a); b = 32 * (1 - q); z = 1 + .13 * p; X = W * (.58 - .03 * p); Y = H * (.905 + .045 * p); sway = .6 * math.sin(u * 1.6); fx, fy = X - 139 * z, Y - 985 * z
        c.save(); c.translate(X, Y); c.scale(1, .13); c.drawCircle(60 * z, 0, 210 * z, stage.shade(.55, 40 + b)); c.restore(); tip = (fx - 26 * z, fy - 260 * z); c.save()
        if b > 1: c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(b * .45, b * .45)))
        c.drawLine(fx - 8 * z, fy + 70 * z, *tip, line("#6b4a2c", 17 * z)); c.drawLine(fx - 11 * z, fy + 60 * z, tip[0] - 3 * z, tip[1], line("#c79a63", 7 * z)); b > 1 and c.restore(); c.restore()
        put(c, "tgirl", 1010, X, Y, b, z, sway * .3)
        for d, al in ((-9, .35), (0, 1)): put(c, "twheel", 330, *tip, b, z, u * 250 + d, mid=True, a=al)
        return a[..., :3].copy(), 1 - q, (.55, .47)
    if name == "road-deep":
        _, _, d = lens(name); far = float(np.median(d[int(.47 * d.shape[0]):int(.50 * d.shape[0]), int(.55 * d.shape[1]):int(.68 * d.shape[1])]))          # where the train is, measured
        return shoot(name, .95 + (far - .95) * q, .9, z=1.10 + .02 * p, px=.2 - .3 * p, py=0, dolly=.02, slide=-.020 + .040 * p), 1 - q, (.60, .49)
    a = shoot(name, .50 - .30 * q, .75, z=1.06 + .05 * p, px=0, py=-.1, dolly=.03 * p, slide=.010 - .020 * p); a, c = canvas(a); b = 26 * (1 - q); X, Y = W * (.30 + .06 * p), H * .475 + 5 * math.sin(u * 1.9); rk = .7 * math.sin(u * 1.5); h = 250   # near to far: the post first, then the boat
    c.save(); c.clipRect(skia.Rect(0, Y - 26, W, H)); c.translate(0, 2 * Y - 52); c.scale(1, -1); put(c, "tboat", h, X, Y + 34, max(b, 7), 1, 5 + rk, a=.45); c.restore(); c.save(); c.translate(X, Y - 24); c.scale(1, .07); c.drawCircle(0, 0, 270, stage.shade(.5, 26)); c.restore(); c.save(); c.clipRect(skia.Rect(0, 0, W, Y - 24)); put(c, "tboat", h, X, Y + 34, b, 1, 5 + rk); c.restore()
    for i in range(3): r = 60 + 75 * ((u * .5 + i / 3) % 1); c.drawOval(skia.Rect(X - 300 - r, Y - 24 - r * .10, X + 300 + r, Y - 14 + r * .13), line("#ffffff", 3, .20 * (1 - (u * .5 + i / 3) % 1)))
    put(c, "tpost", 1220, W * (.86 + .16 * p), H * (1.02 + .05 * p), 38 * q, 1.02 + .10 * p); return a[..., :3].copy(), 1 - q, (.30 + .06 * p, .425)
def snap(name, t0, t1): return scene(name, t1 - t0 - SNAP, 1)[0]
def face(c, s, x, y, px, h, a=1.0, f=None): ft = skia.Font(skia.Typeface.MakeFromFile(f), px) if f else stage.font("fraunces-800", px); c.drawString(s, x - ft.measureText(s) / 2, y, ft, skia.Paint(AntiAlias=True, Color=stage.col(h, a)))
_p = {}
def photo(n):
    if n not in _p: a = snap(*TT[n]); _p[n] = skia.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(), skia.kRGBA_8888_ColorType)
    return _p[n]
def print_(c, im, x, y, w, rot, up=1.0):
    """A photo print with a white edge, lying on a table. up: how high it still is."""
    h = w * 1.32; c.save(); c.translate(x, y); c.rotate(rot); z = 1 + .5 * up; c.scale(z, z); R = skia.Rect(-w / 2, -h / 2, w / 2, h / 2); c.save(); c.translate(8 + 40 * up, 14 + 70 * up); c.drawRect(R, stage.shade(.55 - .25 * up, 14 + 30 * up)); c.restore(); c.drawRect(R, skia.Paint(AntiAlias=True, Color=0xfffbf8f0)); e = w * .055; I = skia.Rect(-w / 2 + e, -h / 2 + e, w / 2 - e, h / 2 - e * 2.6); k = I.width() / I.height(); iw, ih = im.width(), im.height(); sh = min(ih, iw / k); c.drawImageRect(im, skia.Rect.MakeXYWH(0, (ih - sh) * .35, iw, sh), I, LIN); c.restore()
def travel(t):
    for i, (n, a0, a1) in enumerate(TT):
        if t < a1:
            u = t - a0; L = a1 - a0; s = L - SNAP; a, off, (x, y) = scene(n, min(u, s), min(u, s) / s)
            if u < s: a = finder(a, 46 * off, x, y, clamp(u / .25) * clamp((s - u) / .12))
            else:                                  # the shutter: two dark curtains cross once, then the picture is kept as a print
                k = (u - s) / .20; a, c = canvas(a)
                if k < 1: h_ = H * .5 * math.sin(math.pi * k); c.drawRect(skia.Rect(0, 0, W, h_), skia.Paint(Color=0xff0d0c10)); c.drawRect(skia.Rect(0, H - h_, W, H), skia.Paint(Color=0xff0d0c10))
                else: e = 46 * out3((k - 1) / .5); c.drawRect(skia.Rect(e / 2, e / 2, W - e / 2, H - e / 2), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=e, Color=0xfffbf8f0))
                a = a[..., :3].copy()
            return a
    u = t - TT[-1][2]
    if "table" not in _k: im = cv2.cvtColor(cv2.imread(stage.find(ART, "travel-flat")), cv2.COLOR_BGR2RGB); h, w = im.shape[:2]; im = im[int(h * .34):, int(w * .16):]; h, w = im.shape[:2]; k = H / h; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); _k["table"] = cv2.GaussianBlur(im, (0, 0), 9)[:, 120:120 + W]
    a, c = canvas((_k["table"] * .72).astype(np.uint8))
    for i, (x, y, r) in enumerate(((.33, .33, -9), (.68, .47, 7), (.36, .66, -4))):
        q = clamp((u - i * .28) / .30)
        if q > 0: print_(c, photo(i), W * x + (1 - out3(q)) * 260 * (1 if i % 2 else -1), H * y, 600, r + 10 * (1 - q), 1 - out3(q))
    q = out3((u - 1.0) / .4)
    if q > 0: c.save(); c.translate(W / 2, H * .885); c.scale(.9 + .1 * q, .9 + .1 * q); r = skia.RRect.MakeRectXY(skia.Rect(-430, -88, 430, 62), 14, 14); c.drawRRect(r, skia.Paint(AntiAlias=True, Color=skia.Color(18, 16, 20, int(225 * q)))); face(c, "Travel Camera", 0, 36, 142, "#ffe0a0", q, os.path.join(stage.HERE, "fonts", "staatliches.ttf")); c.restore()
    return a[..., :3].copy()

# ------------------------------------------------------------------ postcard
CARDS = [(.10, .17, .33, .73), ]
def cards():
    if "cards" not in _p:
        im = cv2.cvtColor(cv2.imread(stage.find(ART, "post-flat")), cv2.COLOR_BGR2RGB); h, w = im.shape[:2]; g = lambda x, y: (x / 803 * w, y / 600 * h); out = []          # corners as they lie in the picture, laid flat
        for q in (((64, 146), (294, 72), (347, 236), (118, 308)), ((320, 43), (559, 56), (549, 224), (317, 213)), ((523, 92), (750, 150), (711, 318), (476, 262)), ((47, 318), (282, 253), (331, 418), (95, 489)), ((301, 297), (453, 288), (463, 538), (290, 550)), ((499, 296), (668, 330), (622, 572), (450, 541))):
            p = np.float32([g(*v) for v in q]); a, b = math.dist(p[0], p[1]), math.dist(p[1], p[2]); k = 2.0; M = cv2.getPerspectiveTransform(p, np.float32([(0, 0), (a * k, 0), (a * k, b * k), (0, b * k)])); z = cv2.warpPerspective(im, M, (int(a * k), int(b * k)), flags=cv2.INTER_CUBIC); out.append(z)
        _p["cards"] = [skia.Image.fromarray(np.dstack([z, np.full(z.shape[:2], 255, np.uint8)]).copy(), skia.kRGBA_8888_ColorType) for z in out]
    return _p["cards"]
def card(c, im, x, y, w, rot, up=0.0, edge=.035):
    h = w * im.height() / im.width(); e = w * edge; R = skia.Rect(-w / 2 - e, -h / 2 - e, w / 2 + e, h / 2 + e); c.save(); c.translate(x, y); c.rotate(rot); c.save(); c.translate(6 + 50 * up, 12 + 90 * up); c.drawRect(R, stage.shade(.6 - .2 * up, 12 + 40 * up)); c.restore(); edge and c.drawRect(R, skia.Paint(AntiAlias=True, Color=0xfffbf0d8)); c.drawImageRect(im, skia.Rect(-w / 2, -h / 2, w / 2, h / 2), LIN); c.restore()
def wood():
    if "wood" not in _k: y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.random.default_rng(5); g = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), sigmaX=60, sigmaY=1.3); g /= g.std(); lit = 1.15 - .55 * np.hypot(x / W - .3, y / H - .25); b = np.float32([14, 92, 98]); _k["wood"] = (b * (lit * (1 + .10 * g))[..., None]).clip(0, 255).astype(np.uint8)
    return _k["wood"]
def stamp(c, x, y, s, rot, k):
    """A stamp thumps down, then the postmark. Both are drawn here: a bee and a ring with waves, no country and no words."""
    if k <= 0: return
    z = 1 + 1.4 * (1 - out3(k / .16)); c.save(); c.translate(x, y); c.rotate(rot); c.scale(z, z); p = skia.Path(); p.addRect(skia.Rect(-s * .40, -s * .5, s * .40, s * .5)); c.save(); c.translate(3, 6); c.drawPath(p, stage.shade(.5, 7)); c.restore(); paint = skia.Paint(AntiAlias=True, Color=0xfffffaf0); c.drawPath(p, paint)
    for i in range(9): [c.drawCircle(sx * s * .40, -s * .5 + s * i / 8, s * .034, paint) for sx in (-1, 1)]
    c.drawRect(skia.Rect(-s * .33, -s * .43, s * .33, s * .43), skia.Paint(AntiAlias=True, Color=stage.col("#f5b52e"))); b = skia.Path(); b.addOval(skia.Rect(-s * .20, -s * .11, s * .20, s * .15)); w = skia.Paint(AntiAlias=True, Color=stage.col("#fff6df")); [(c.save(), c.rotate(a), c.drawOval(skia.Rect(-s * .07, -s * .34, s * .07, -s * .06), w), c.restore()) for a in (-22, 18)]
    c.drawPath(b, skia.Paint(AntiAlias=True, Color=stage.col("#2a1d18"))); c.save(); c.clipPath(b, True); [c.drawRect(skia.Rect(a * s, -s, (a + .07) * s, s), skia.Paint(AntiAlias=True, Color=stage.col("#f7c64f"))) for a in (-.16, -.02, .12)]; c.restore(); c.restore()
    if k > .5: q = 1 + .8 * (1 - out3((k - .5) / .12)); c.save(); c.translate(x - s * .75, y + s * .25); c.rotate(-12); c.scale(q, q); pt = line("#1f2a52", s * .035, .78); c.drawCircle(0, 0, s * .36, pt); c.drawCircle(0, 0, s * .25, pt); [c.drawPath((lambda v: (v.moveTo(s * .40, j * s * .13), [v.quadTo(s * (.47 + .15 * i), j * s * .13 + (-1) ** i * s * .06, s * (.55 + .15 * i), j * s * .13) for i in range(5)], v)[-1])(skia.Path()), pt) for j in (-1.5, -.5, .5, 1.5)]; c.restore()
PEND = 9.4
def world(p, t=0.0):
    """The painted world: the land, then the bee and birds, then the girl on her rock, which comes nearer faster."""
    e = io(p) * .6 + p * .4; a = _set("post-plate").frame(1.06 + .20 * e, .04 * e, -.20 * e, .10 * e, .010 * math.sin(p * 3)); a, c = canvas(a); g = np.random.default_rng(4)
    for i in range(6): y = H * (.30 + .05 * (i % 3) - .04 * e); x = (g.uniform(0, 1.2) + .09 * t * (1 + .3 * (i % 2))) % 1.3 * W - 150; w = g.uniform(9, 16) * (1 + .5 * p); f = math.sin(t * 9 + i * 2) * w * .7; q = skia.Path(); q.moveTo(x - w * 1.6, y - f); q.quadTo(x - w * .6, y - w * .5, x, y); q.quadTo(x + w * .6, y - w * .5, x + w * 1.6, y - f); c.drawPath(q, line("#16233f", 4.5))
    put(c, "pbee", 150, W * (.84 - .64 * e) + 16 * math.sin(t * 2.2), H * (.13 + .05 * e) + 18 * math.sin(t * 3.1), 0, 1 + .5 * e, 5 * math.sin(t * 2), mid=True); z = 1 + .34 * e; put(c, "pgirl", GH, W * (.50 + .01 * math.sin(t)), H * (1.29 + .13 * e), 0, z); return a[..., :3].copy()
GH = 1750
def pic(a): return skia.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(), skia.kRGBA_8888_ColorType)
def table(t, dive, im, k_in, st=None, z=1.0):
    a, c = canvas(wood()); L = cards(); pos = [(.30, .20, -9, 520), (.72, .29, 6, 520), (.27, .42, 5, 540), (.74, .53, -7, 540), (.28, .69, -4, 400), (.72, .80, 5, 400)]; c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    for i, (x, y, r, w) in enumerate(pos):
        q = out3(clamp((t - i * .15) / .32))
        if q > 0: card(c, L[i], W * x + (1 - q) * 420 * (1 if i % 2 else -1), H * y - (1 - q) * 260, w, r + 24 * (1 - q), 1 - q, 0)
    if k_in > 0:
        q = out3(k_in); w = 620 + (W / z - 620 + 90) * dive; card(c, im, W / 2, H * .5 - (1 - q) * 900, w, -5 * (1 - dive) + 20 * (1 - q), (1 - q) + .5 * math.sin(math.pi * dive))
        if st is not None and st > 0: c.save(); c.translate(W / 2, H / 2); c.rotate(-5); stamp(c, 205, -415, 150, 4, st); c.restore()
    c.restore(); return a, c
def postcard(t):
    if "world" not in _p: _p["world"] = pic(world(0))
    if t < 2.7: return table(t, io((t - 1.75) / .95), _p["world"], clamp((t - 1.15) / .35), None, 1 + .06 * t)[0][..., :3].copy()          # the cards land, and the camera falls into the last one
    if t < 6.2: return world((t - 2.7) / 3.5, t)
    u = t - 6.2
    if "last" not in _p: _p["last"] = pic(world(1, 6.2))
    a, c = table(9, 1 - io(u / .8), _p["last"], 1, u - 1.0, 1.0); k = out3((u - 1.75) / .3)                                          # and back out again: stamp, postmark, name
    if k > 0: c.save(); c.translate(W / 2, H * .885); c.scale(.8 + .2 * k, .8 + .2 * k); r = skia.RRect.MakeRectXY(skia.Rect(-400, -112, 400, 78), 16, 16); c.drawRRect(r, stage.shade(.5 * k, 16)); c.drawRRect(r, skia.Paint(AntiAlias=True, Color=stage.col("#fbf0d8", k))); face(c, "Postcard", 0, 34, 140, "#c9501f", k); c.restore()
    return a[..., :3].copy()
def _set(n):
    if n not in _k: _k[n] = stage.Set(film(), n)
    return _k[n]
stage.FACES["fraunces-800"] = "titan-one"
WHICH = {"travel": (travel, END), "postcard": (postcard, PEND)}
def still(a): return cv2.resize(cv2.cvtColor(WHICH[a[0]][0](a[1]), cv2.COLOR_RGB2BGR), (324, 576), interpolation=3)
def enc(a):
    w, k, n = a; p = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-threads", "1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", f"{O}{w}{k}.mp4"], stdin=sp.PIPE)
    for i in n: p.stdin.write(WHICH[w][0](i / 24).tobytes())
    p.stdin.close(); return p.wait()
if __name__ == "__main__":
    w = sys.argv[1]
    if sys.argv[2] == "still":
        T = [float(x) for x in sys.argv[3].split(",")]
        with cf.ProcessPoolExecutor(3) as ex: I = list(ex.map(still, [(w, t) for t in T], chunksize=max(1, len(T) // 3)))
        n = 7; I += [I[0] * 0] * ((-len(I)) % n); cv2.imwrite(O + w + ".jpg", np.vstack([np.hstack(I[k:k + n]) for k in range(0, len(I), n)]), [1, 86])
    else:
        N = int(WHICH[w][1] * 24); m = 6
        with cf.ProcessPoolExecutor(3) as ex: assert not any(ex.map(enc, [(w, k, range(N * k // m, N * (k + 1) // m)) for k in range(m)]))
        open(O + w + ".txt", "w").write("".join(f"file '{w}{k}.mp4'\n" for k in range(m))); print("ok")
