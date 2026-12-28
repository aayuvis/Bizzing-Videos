"""The Neon look: FILM["theme"] = "neon". Inked 3D figures, printed dots, colours that slip out of register, bursts and comic panels.
The camera moves on every frame, the figures on every second one. Bursts and letters kick with the narrator's words.

Flashes are rationed on purpose: d_flash is one flat colour, held, never two colours in turn, and neonkit.film() refuses two close together.
"""
import bisect, functools, math, os
import cv2, numpy as np, skia
import stage
from stage import back, clamp, col, io, out3, rng, line
MAG, CYA, YEL, NAVY, VIO, WHITE, INK, ORA = "#ff2fa8", "#22e6ff", "#fff04a", "#0b1040", "#6a35ff", "#ffffff", "#08061c", "#ff8a1f"
LOOK = dict(step=12, glow=.30, edge=.20, dim=(14, 12, 60), strings=False, curtain=(MAG, YEL, CYA, NAVY), pill=None, cap=WHITE, cap_now=YEL)
FACES = {"fraunces-800": "bungee"}
DEEP = {YEL: ORA, WHITE: "#8fd8ff", MAG: "#8f1490", CYA: "#1782e6", ORA: "#d93a2a"}          # the tone printed in dots on the lower half of a letter
LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
ink = lambda h, a=1.0: skia.Paint(AntiAlias=True, Color=col(h, a))
only = lambda h, a=1.0: skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, int(255 * clamp(a))), ColorFilter=skia.ColorFilters.Blend(col(h), skia.BlendMode.kSrcIn))
_kept = {}
def keep(k, make):
    if k not in _kept:
        if len(_kept) > 60: _kept.pop(next(iter(_kept)))
        _kept[k] = make()
    return _kept[k]
def picture(w, h, paint): s = skia.Surface(int(w), int(h)); paint(s.getCanvas()); return s.makeImageSnapshot()
def dots(W, H, light, h, cell=19, turn=18):
    """Printed dots, each as big as the light says at that spot (0 to 1)."""
    n = int(math.hypot(W, H) / cell) + 4; k = np.indices((n, n)).transpose(1, 2, 0).reshape(-1, 2) - n / 2; r = math.radians(turn); k = k @ np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]) * cell + [W / 2, H / 2]
    k = k[(k[:, 0] > -cell) & (k[:, 0] < W + cell) & (k[:, 1] > -cell) & (k[:, 1] < H + cell)]; z = np.clip(light(k[:, 0] / W, k[:, 1] / H), 0, 1) * cell * .60; p = skia.Path(); [p.addCircle(float(x), float(y), float(q)) for (x, y), q in zip(k, z) if q > 1.1]; return picture(W, H, lambda c: c.drawPath(p, ink(h)))

# ------------------------------------------------------------------ letters, signs, figures
def letter(f, c, path, px, face, backing, a=1.0):
    e = px * (.030 + .022 * f.beat); w = line(INK, px * .10, a)
    for dx, h in ((-e, CYA), (e, MAG)): q = skia.Path(path); q.offset(dx, dx * .45); c.drawPath(q, line(h, px * .075, a)); c.drawPath(q, ink(h, a))
    c.drawPath(path, w); c.drawPath(path, ink(face, a)); b = path.getBounds(); g = max(5, px * .062); p = skia.Path()
    for j in range(int(b.height() / g) + 2):
        r = (j * g / max(1, b.height()) - .38) * g * .80
        if r > .5: [p.addCircle(b.left() + (i + .5 * (j % 2)) * g, b.top() + j * g, min(r, g * .62)) for i in range(int(b.width() / g) + 2)]
    c.save(); c.clipPath(path, True); c.drawPath(p, ink(DEEP.get(face, VIO), a)); c.restore()
def slam(f, c, path, adv, px, X, Y, t, i, face, bk, g):
    """A letter arrives far too big and hits its place."""
    if t <= 0 or g >= 1: return
    z = (1 + 1.7 * (1 - out3(t / .17))) * (1 + .5 * g); c.save(); c.translate(X, Y - px * .36 + px * .02 * math.sin(f.now * 5 + i * 1.3)); c.rotate((-4, 3, -2, 4)[i % 4]); c.scale(z, z); c.translate(-adv / 2, px * .36); f.letter(c, path, px, face, bk, clamp(t / .06) * (1 - g)); c.restore()
def hang(f, c, path, adv, px, X, Y, t, seed, face, bk, now, g, i, wrong=None, w="", x=None, tt=0, _sub=False, fall=None): slam(f, c, path, adv, px, X, Y, t, i, face, bk, g)
def d_title(f, c, x, t, T, key, cam, now):
    """Big words that slam in one letter after another. Lines split on |."""
    W, H = f.W, f.H; ls = x["t"].split("|"); px0 = x.get("px", .07) * H; Y = x.get("y", .3) * H - (len(ls) - 1) * px0 * .52; n = 0; g = f.gone(x, t); c.save(); c.translate(x.get("x", .5) * W, x.get("y", .3) * H); c.rotate(x.get("rot", -4)); c.translate(-x.get("x", .5) * W, -x.get("y", .3) * H)
    for l in ls:
        px = px0; ft = stage.font("fraunces-800", px); tot = sum(a for _, a in f.glyphs(l, ft)); wide = W * x.get("wide", .84)
        if tot > wide: px *= wide / tot; ft = stage.font("fraunces-800", px)
        gs = f.glyphs(l, ft); X = x.get("x", .5) * W - sum(a for _, a in gs) / 2
        for ch, (path, adv) in zip(l, gs):
            if ch != " ": slam(f, c, path, adv, px, X + adv / 2, Y + px * .36, t - n * x.get("gap", .035), n, x.get("face", YEL), None, g)
            X += adv; n += 1
        Y += px0 * 1.04
    c.restore()
def slant(w, h, k): p = skia.Path(); p.addPoly([skia.Point(*q) for q in ((-w / 2 + k, -h / 2), (w / 2 + k, -h / 2), (w / 2 - k, h / 2), (-w / 2 - k, h / 2))], True); return p
def d_tag(f, c, x, t, T, key, cam, now):
    """A slanted sign with a few words on it."""
    W, H = f.W, f.H; px = x.get("px", .06) * W; s = x["t"]; w = stage.font("hanken-700", px).measureText(s); px *= min(1, W * .80 / w); ft = stage.font("hanken-700", px); w = ft.measureText(s); hh, ww = px * 1.62, w + 1.5 * px; g = f.gone(x, t)
    if t <= 0 or g >= 1: return
    q = out3(t / .20); side = -1 if x.get("side", "left") == "left" else 1; al = x.get("align", "mid"); X = x.get("x", .5) * W + {"mid": 0, "left": ww / 2, "right": -ww / 2}[al]; c.translate(X + side * W * (1 - q) + side * W * g * g * 1.2, x.get("y", .85) * H + hh / 2); c.rotate(x.get("rot", -3)); p = slant(ww, hh, hh * .13); e = px * (.09 + .05 * f.beat)
    for dx, h in ((-e, x.get("slip", (CYA, MAG))[0]), (e, x.get("slip", (CYA, MAG))[1])): r = skia.Path(p); r.offset(dx, abs(dx)); c.drawPath(r, ink(h)); c.drawPath(r, line(INK, px * .05))
    c.drawPath(p, line(INK, px * .13)); c.drawPath(p, ink(x.get("face", WHITE))); c.drawString(s, -w / 2, px * .35, ft, ink(x.get("ink", INK)))
def cut(f, base, name, px):
    """The same cut-out, but its shadow is a flat violet copy a little out of register, like a cheap comic."""
    im, sh, m, w, h = base(name, px); return im, keep(("sh", name, h), lambda: picture(w + 2 * m, h + 2 * m, lambda c: c.drawImage(im, m, m, LIN, only("#2a1370", .80)))), m, w, h
ENTER = {   # how far a figure still has to go: across, up (in picture widths and heights), size
    "leap": lambda q, s: (-.10 * s * (1 - q), .62 * (1 - q), 1), "skate": lambda q, s: (-1.05 * s * (1 - q), 0, 1), "slam": lambda q, s: (0, 0, 1 + 1.5 * (1 - q))}
def d_cut(f, base, c, x, t, T, key, cam, now):
    """Three more ways in: leap (from below), skate (from the side) and slam (from the camera), with coloured trails behind."""
    en = x.get("enter", "slam")
    if en not in ENTER: return base(c, x, t, T, key, cam, now)
    if t < 0: return
    s = 1 if x.get("side", "left") == "left" else -1; d = x.get("quick", .24 if en == "slam" else .42); W, H = f.W, f.H; im, _, _, w, h = f.cut(x["img"], x.get("h", .5) * H); X, Y = x.get("x", .5) * W, x.get("y", .95) * H
    def at(k): dx, dy, z = ENTER[en](out3(clamp((t - k) / d)), s); c.translate(X + dx * W, Y + dy * H - h / 2); c.scale(z, z); c.translate(-X, -Y + h / 2)
    if t < d + .10 and en != "slam":
        for k, hue in ((.13, MAG), (.07, CYA)):
            if t > k: c.save(); at(k); c.translate(X, Y); c.scale(-1 if x.get("flip") else 1, 1); c.drawImage(im, -w / 2, -h, LIN, only(hue)); c.restore()
    at(0); base(c, dict(x, enter="none"), t, T, key, cam, now)

# ------------------------------------------------------------------ the stage itself
def scene(f, base, s, t):
    """The frame, then the slip: red and blue drift apart towards the edges, and jump apart when something hits."""
    i = bisect.bisect(f._times, t) - 1; f.beat = max(0, 1 - (t - f._times[i]) / .22) if i >= 0 else 0; f.now = math.floor(t * 12 + 1e-6) / 12; a = base(s, t); lt = t - s["t0"]; W, H = f.W, f.H
    hit = 7 * max(0, 1 - lt / .32); hit = max([hit] + [6 * max(0, 1 - (lt - x.get("at", 0)) / .25) for x in s["items"] if x["k"] in ("title", "cut", "panels") and lt >= x.get("at", 0) > .2]); d = int(round((3 + hit + 1.5 * f.beat) * f.u)); a = a.copy()
    if not hasattr(f, "_rim"): f._rim = np.hypot(*np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))).astype(np.float32)
    w = np.clip((f._rim - .30) * 1.1 + hit * .07, 0, 1); r, b = a[..., 0].astype(np.float32), a[..., 2].astype(np.float32); R, B = r.copy(), b.copy(); R[:, d:] = r[:, :-d]; B[:, :-d] = b[:, d:]; a[..., 0] = (r * (1 - w) + R * w).astype(np.uint8); a[..., 2] = (b * (1 - w) + B * w).astype(np.uint8); return a
def curtain(f, a, x):
    """Slanted bars of colour race across. x runs 0 to 1.1 and the picture is covered at .55."""
    c = f.canvas(a); W, H = f.W, f.H; K = W * .16; hs = f.look["curtain"]; n = len(hs)
    for i, h in enumerate(hs):
        L = -W * .35 if x >= .55 else W * (1.25 - 1.7 * io((x - i * .05) / .40)); R = W * 1.35 if x < .55 else W * (1.35 - 1.75 * io((x - .55 - (n - 1 - i) * .05) / .40))
        if R <= L + 2: continue
        p = skia.Path(); p.addPoly([skia.Point(*q) for q in ((L + K, -9), (R + K, -9), (R - K, H + 9), (L - K, H + 9))], True); c.drawPath(p, ink(h)); c.drawPath(p, line(INK, 10 * f.u))
    return f.done(c)
def dress(f):
    f.look = dict(LOOK); stage.FACES.clear(); stage.FACES.update(FACES); f.beat = f.now = 0.0; W = lambda n, *a: setattr(f, n, functools.partial(*a))
    for n, fn in (("letter", letter), ("hang", hang), ("d_title", d_title), ("d_tag", d_tag), ("curtain", curtain)): W(n, fn, f)
    for n, fn in (("cut", cut), ("d_cut", d_cut)): W(n, fn, f, getattr(f, n))
    show = f.scene
    def first(s, t): f._times = [w["t"] for w in f.words if len(w["w"]) > 3]; W("scene", scene, f, show); return f.scene(s, t)
    f.scene = first; f.props = [__import__("neon"), __import__("props")]

# ------------------------------------------------------------------ things on the stage
def d_print(f, c, x, t, T, key, cam, now):
    """Printed dots over the whole set: a glow in the middle and a dark floor for the captions."""
    W, H, y = f.W, f.H, x.get("y", .45); a = keep(("glow", x["hue"], y), lambda: dots(W, H, lambda X, Y: .80 - np.hypot(X - .5, (Y - y) * 1.35) / .62, x["hue"])); p = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen); p.setAlphaf(x.get("a", .42)); c.drawImage(a, 0, 0, LIN, p)
    b = keep("floor", lambda: dots(W, H, lambda X, Y: (Y - .66) * 1.9, INK)); p = skia.Paint(AntiAlias=True); p.setAlphaf(.55); c.drawImage(b, 0, 0, LIN, p)
def star(c, x, y, r1, r2, n, seed, h, edge, rot=0.0):
    g = np.random.default_rng(seed); p = skia.Path(); p.addPoly([skia.Point(x + math.cos(a) * r, y + math.sin(a) * r) for a, r in ((math.pi * i / n + rot + g.uniform(-.06, .06), (r1 if i % 2 else r2) * g.uniform(.80, 1.16)) for i in range(2 * n))], True); c.drawPath(p, ink(h)); c.drawPath(p, line(INK, edge))
def d_burst(f, c, x, t, T, key, cam, now):
    """A burst of cut colour behind a figure. It is redrawn a little differently six times a second and kicks with the words."""
    r = x.get("r", .62) * f.W * back(t / .3) * (1 + .06 * f.beat) * (1 - f.gone(x, t))
    if r < 3: return
    X, Y, k, u = x.get("x", .5) * f.W, x.get("y", .5) * f.H, int(now * 6), f.u
    for i, (h, q, n) in enumerate(zip(x.get("hues", (MAG, CYA, YEL)), (1, .73, .48), (15, 12, 10))): star(c, X + (0, 14, -8)[i] * u, Y, r * q * .48, r * q, n, k + 50 * i + key[0] * 7, h, (10, 8, 6)[i] * u, .2)
def d_rush(f, c, x, t, T, key, cam, now):
    """Speed lines that rush out of one spot and are gone in half a second."""
    a = x.get("a", .75) * (1 - t / x.get("over", .55)); g = np.random.default_rng(int(now * 12) + 7); X, Y, u = x.get("x", .5) * f.W, x.get("y", .45) * f.H, f.u
    if a <= 0: return
    for i in range(46): q, r, w = g.uniform(0, 6.283), g.uniform(520, 900) * u, g.uniform(.004, .016); p = skia.Path(); p.addPoly([skia.Point(X + math.cos(q) * r, Y + math.sin(q) * r), skia.Point(X + math.cos(q - w) * 1800 * u, Y + math.sin(q - w) * 1800 * u), skia.Point(X + math.cos(q + w) * 1800 * u, Y + math.sin(q + w) * 1800 * u)], True); c.drawPath(p, ink((WHITE, CYA, MAG)[i % 3], a))
def d_flash(f, c, x, t, T, key, cam, now):
    """The hit: one flat colour and one dark shape, held for an eighth of a second."""
    if not 0 <= t < .125: return
    c.drawPaint(ink(x.get("hue", YEL))); im, _, _, w, h = f.cut(x["img"], x.get("h", .5) * f.H); d_rush(f, c, dict(a=1, over=9, y=x.get("y", .8) - x.get("h", .5) / 2), 0, T, key, cam, now); c.drawImage(im, x.get("x", .5) * f.W - w / 2, x.get("y", .8) * f.H - h, LIN, only(INK))
def d_panels(f, c, x, t, T, key, cam, now):
    """Slanted comic panels that slam in from the sides, each on its own words. steps=[(when, dict(img, h, x, y, bg, dot, rot))]; y is where the picture's middle sits in its panel, h is a part of the panel's height."""
    W, H, L = f.W, f.H, x["steps"]; n = len(L); tilt = .045 * H; c.drawPaint(ink(INK)); top = [-.05 * H] + [H * i / n for i in range(1, n)] + [1.05 * H]; gap = 9 * f.u
    for i, (when, q) in enumerate(L):
        k = 1 - back((t - when) / .22, 1.2)
        if t < when: continue
        s = 1 if i % 2 else -1; y0, y1 = top[i], top[i + 1]; a = tilt if i else 0; b = tilt if i < n - 1 else 0; pts = [(-.05 * W, y0 + a + gap), (1.05 * W, y0 - a + gap), (1.05 * W, y1 - b - gap), (-.05 * W, y1 + b - gap)]; p = skia.Path(); p.addPoly([skia.Point(*v) for v in pts], True); hh = (min(y1, H) - max(y0, 0)); my = (max(y0, 0) + min(y1, H)) / 2; bg, dot = q.get("bg", (VIO, MAG, NAVY)[i % 3]), q.get("dot", (MAG, YEL, CYA)[i % 3])
        c.save(); c.translate(s * W * 1.15 * k, 0); c.save(); c.clipPath(p, True); c.drawPaint(ink(bg)); d = keep(("panel", dot), lambda: dots(W, W, lambda X, Y: 1.0 - np.hypot(X - .5, Y - .5) / .52, dot)); c.drawImage(d, 0, my - W / 2, LIN)
        z = 1 + .05 * (t - when); im, _, _, w, h = f.cut(q["img"], q.get("h", 1.0) * hh); c.translate(q.get("x", .5) * W, my + q.get("y", 0) * hh); c.scale(z, z); c.rotate(q.get("rot", 0) + .8 * math.sin(now * 2 + i)); c.drawImage(im, -w / 2 + 12, -h / 2 + 14, LIN, only("#2a1370", .8)); c.drawImage(im, -w / 2, -h / 2, LIN); c.restore()
        c.drawPath(p, line(WHITE, 16 * f.u)); c.drawPath(p, line(INK, 5 * f.u)); c.restore()
def d_call(f, c, x, t, T, key, cam, now):
    """A sign tied to a spot on a picture. x, y: the sign; px_, py_: the spot."""
    q = out3(t / .25); X, Y, A, B = x["tx"] * f.W, x["ty"] * f.H, x["x"] * f.W, x["y"] * f.H + 40 * f.u
    if t <= 0: return
    e = (A + (X - A) * q, B + (Y - B) * q); c.drawLine(A, B, *e, line(INK, 17 * f.u)); c.drawLine(A, B, *e, line(x.get("hue", YEL), 9 * f.u))
    if q > .9: r = 26 * f.u * (1 + .25 * math.sin(now * 6)); c.drawCircle(X, Y, r, line(INK, 17 * f.u)); c.drawCircle(X, Y, r, line(x.get("hue", YEL), 9 * f.u))
    c.save(); d_tag(f, c, dict(x, k="tag"), t, T, key, cam, now); c.restore()
def d_heap(f, c, x, t, T, key, cam, now):
    """total things, drawn as total / each small pictures that fill the space, with a number that counts up to it. The number and the pictures can't disagree."""
    total, each = x["total"], x["each"]; n = total // each; assert n * each == total, "the pictures would not add up to the number"
    per, W, H = x.get("per", 8), f.W, f.H; rows = math.ceil(n / per); q = clamp(t / x.get("over", 3.0)); y0, y1 = x.get("y0", .34), x.get("y1", .74); dx, dy = W * .90 / per, (y1 - y0) * H / rows; im, sh, m, w, h = f.cut(x["img"], min(dy * .95, dx * x.get("tall", 1.35)))
    for i in range(n):
        k = q * n - i
        if k <= 0: continue
        z = 1 + 1.2 * math.exp(-k * 1.2); X, Y = W * .05 + dx * (i % per + .5), y0 * H + dy * (i // per + .5); c.save(); c.translate(X, Y); c.rotate(((i * 37) % 17 - 8) + 4 * math.sin(now * 3 + i)); c.scale(z, z); c.drawImage(im, -w / 2, -h / 2, LIN); c.restore()
    d_title(f, c, dict(t=f"{int(q * n) * each:,}" + ("+" if x.get("more") and q >= 1 else ""), y=x.get("y", .22), px=.085, gap=0, wide=.9), 9, T, key, cam, now)

def d_bounce(f, c, x, t, T, key, cam, now):
    """Things that bounce like balls: what=[(img or a letter, x, when it joins, height of the bounce, seconds a bounce)]. They squash on the floor and leave a ring there."""
    W, H, u = f.W, f.H, f.u; Y = x.get("y", .76) * H; px = x.get("px", .10) * H; now = t
    for i, (w, X, when, up, per) in enumerate(x["what"]):
        k = t - when
        if k < 0: continue
        q = (k / per + .5) % 1; h = 4 * q * (1 - q) * up * H; X = X * W; near = clamp(1 - h / (.16 * H)); hit = q * per
        c.save(); c.translate(X, Y + 6 * u); c.scale(1, .22); c.drawCircle(0, 0, px * (.30 + .16 * near), ink(NAVY, .30 + .35 * near))
        if hit < .22: c.drawCircle(0, 0, px * (.45 + 3.2 * hit), line((CYA, MAG, YEL)[i % 3], 13 * u, 1 - hit / .22))
        c.restore(); sq = .20 * clamp(1 - h / (.035 * H)); c.save(); c.translate(X, Y - h); c.scale(1 + sq, 1 - sq)
        if len(w) == 1: ft = stage.font("fraunces-800", px * .95); (path, adv), = f.glyphs(w, ft); c.rotate(8 * math.sin(k * 3 + i)); c.translate(-adv / 2, 0); f.letter(c, path, px * .95, x.get("face", YEL), None)
        else: im, _, _, iw, ih = f.cut(w, px); c.translate(0, -ih / 2); c.rotate((k * 150 * (-1) ** i) % 360); c.drawImage(im, -iw / 2, -ih / 2, LIN)
        c.restore()
def d_hours(f, c, x, t, T, key, cam, now):
    """A clock face whose coloured slice is exactly n of its twelve hours, with a hand that sweeps it open."""
    n = x["n"]; W, H, u = f.W, f.H, f.u; R = x.get("r", .32) * W; q = io(clamp(t / x.get("over", 1.6))); a = 30 * n * q; z = back(clamp(t / .25)) if t > 0 else 0
    if z <= 0: return
    c.save(); c.translate(x.get("x", .5) * W, x.get("y", .46) * H); c.scale(z, z); [c.drawCircle(dx, dx * .5, R * 1.06, ink(h)) for dx, h in ((-13 * u, CYA), (13 * u, MAG))]; c.drawCircle(0, 0, R * 1.06, ink(INK)); c.drawCircle(0, 0, R, ink(WHITE)); o = skia.Rect.MakeLTRB(-R, -R, R, R); c.drawArc(o, -90, a, True, ink(x.get("face", YEL)))
    for i in range(12): g = math.radians(30 * i); L = .80 if i % 3 else .70; c.drawLine(R * L * math.sin(g), -R * L * math.cos(g), R * .92 * math.sin(g), -R * .92 * math.cos(g), line(INK, (15 if i % 3 else 24) * u))
    c.drawLine(0, 0, 0, -R * .62, line(INK, 26 * u)); g = math.radians(a); c.drawLine(0, 0, R * .62 * math.sin(g), -R * .62 * math.cos(g), line(MAG, 30 * u)); c.drawCircle(0, 0, 32 * u, ink(INK)); c.restore()
def d_twirl(f, c, x, t, T, key, cam, now):
    """A figure that spins on the spot like a paper cut-out, then stops facing the way it started."""
    if t < 0: return
    im, _, _, w, h = f.cut(x["img"], x.get("h", .46) * f.H); q = clamp(t / x.get("over", 1.1)); k = math.cos(2 * math.pi * x.get("turns", 2) * out3(q)); k = math.copysign(max(abs(k), .14), k); c.save(); c.translate(x.get("x", .5) * f.W, x.get("y", .76) * f.H - .05 * f.H * math.sin(math.pi * q))
    for dx, hue in ((-20 * f.u, CYA), (20 * f.u, MAG)): c.save(); c.translate(dx * (1 - q * .6), 0); c.scale(k, 1); c.drawImage(im, -w / 2, -h, LIN, only(hue)); c.restore()
    c.scale(k, 1); c.drawImage(im, -w / 2, -h, LIN); c.restore()

def plate(f, c, w, h, face, edge=(CYA, MAG)):
    """A printed panel with its two colours out of register, centred where the canvas is."""
    u = f.u; [c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + d, -h / 2 + d * .6, w, h), 26 * u, 26 * u, ink(q)) for d, q in ((-14 * u, edge[0]), (14 * u, edge[1]))]; r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); c.drawRoundRect(r, 26 * u, 26 * u, ink(face)); c.drawRoundRect(r, 26 * u, 26 * u, line(INK, 13 * u))
def glyph(f, c, w, px, face, a=1.0):
    """One line of big letters, centred."""
    ft = stage.font("fraunces-800", px); n = sum(q for _, q in f.glyphs(w, ft)); px *= min(1, f.W * .88 / max(n, 1)); ft = stage.font("fraunces-800", px); g = f.glyphs(w, ft); X = -sum(q for _, q in g) / 2
    for path, adv in g: c.save(); c.translate(X, px * .36); f.letter(c, path, px, face, None, a); c.restore(); X += adv
def d_board(f, c, x, t, T, key, cam, now):
    """A scoreboard with room for so many digits and no more. steps=[(when, score)]: it shows the score's first digits, with its point fixed after the first box, so a ten on a three-digit board can only come out as 1.00. go: when the point hops one box to the right."""
    n = x.get("digits", 3); L = [q for q in x["steps"] if t >= q[0]]; W, H, u = f.W, f.H, f.u; b = x.get("box", .235) * W; w = n * b + .10 * W; h = b * 1.52
    if t < 0: return
    c.save(); c.translate(x.get("x", .5) * W, x.get("y", .36) * H); z = back(clamp(t / .28), 1.4); c.scale(z, z); plate(f, c, w, h + .06 * W, "#131a4a"); lead = n - 2
    for i in range(n):
        X = (i - (n - 1) / 2) * b; r = skia.Rect.MakeXYWH(X - b * .44, -h / 2, b * .88, h); c.drawRoundRect(r, 14 * u, 14 * u, ink(INK)); c.drawRoundRect(r, 14 * u, 14 * u, line(VIO, 6 * u))
        if L:
            k = t - L[-1][0]; d = f"{L[-1][1]:.2f}".replace(".", "")[:n]; q = d[i] if k > .10 + .13 * i else str(int(now * 24 + i * 3) % 10); c.save(); c.translate(X, 0); glyph(f, c, q, b * .98, x.get("face", YEL)); c.restore()
    q = out3(clamp((t - x["go"]) / .5)) if "go" in x else 0; c.drawCircle((lead - n / 2 + q) * b, h * .36 - 90 * u * math.sin(math.pi * q), (17 + 9 * q) * u, ink(MAG if q else YEL)); c.restore()
BRAILLE = dict(zip("abcdefghijklmnopqrstuvwxyz", "\u2801\u2803\u2809\u2819\u2811\u280b\u281b\u2813\u280a\u281a\u2805\u2807\u280d\u281d\u2815\u280f\u281f\u2817\u280e\u281e\u2825\u2827\u283a\u282d\u283d\u2835"))
def d_braille(f, c, x, t, T, key, cam, now):
    """Braille cells. steps=[(when, letter)]: the dots come from the alphabet's own table. A number instead of a letter draws a bare cell with that many places (12 for the old night code, 6 for Louis's)."""
    L = x["steps"]; W, H, u = f.W, f.H, f.u; g = x.get("gap", .30) * W; r = x.get("r", .042) * W; X0 = x.get("x", .5) * W - g * (len(L) - 1) / 2; Y0 = x.get("y", .42) * H
    for i, (when, q) in enumerate(L):
        k = t - when
        if k < 0: continue
        rows = q // 2 if isinstance(q, int) else 3; on = set(range(6)) & {b for b in range(6) if not isinstance(q, int) and ord(BRAILLE[q]) >> b & 1}; d = r * 2.55; c.save(); c.translate(X0 + i * g, Y0); z = back(clamp(k / .25), 1.5); c.scale(z, z); plate(f, c, d * 2.15, d * (rows + .25), x.get("card", WHITE))
        for b in range(rows * 2):
            col_, row_ = (b // 3, b % 3) if rows == 3 else (b % 2, b // 2); X, Y = (col_ - .5) * d, (row_ - (rows - 1) / 2) * d; e = back(clamp((k - .12 - .05 * b) / .16), 2.2)
            if isinstance(q, int) or b in on:
                if e > 0: c.drawCircle(X + 6 * u, Y + 9 * u, r * e, ink(VIO)); c.drawCircle(X, Y, r * e, ink(x.get("face", MAG))); c.drawCircle(X, Y, r * e, line(INK, 8 * u)); c.drawCircle(X - r * .3, Y - r * .3, r * .22 * e, ink(WHITE))
            else: c.drawCircle(X, Y, r * .30, ink("#c9c3e6"))
        c.restore()
        if not isinstance(q, int) and x.get("names", True): c.save(); c.translate(X0 + i * g, Y0 + d * 2.55); c.scale(z, z); glyph(f, c, q.upper(), r * 3.1, YEL); c.restore()
def spin(t, go):
    """How fast the windmill turns, 0 to 1, and how far it has turned, in degrees."""
    k = max(0.0, t - go); v = 1 - math.exp(-k / 1.1); return v, 330 * (k - 1.1 * v)
def d_mill(f, c, x, t, T, key, cam, now):
    """The windmill. The wind starts at go; the bulb is as bright as the blades are fast, so it can't be lit by a windmill that stands still."""
    if t < 0: return
    W, H, u = f.W, f.H, f.u; v, a = spin(t, x.get("go", 0)); X, Y, h = x.get("x", .5) * W, x.get("y", .78) * H, x.get("h", .52) * H
    if x.get("tower", True): im, _, _, w, hh = f.cut("wtower", h); c.drawImage(im, X - w / 2, Y - hh, LIN); X, Y = X + x.get("hub", 0) * w, Y - hh * x.get("top", .97)
    im, _, _, w, hh = f.cut("wblades", x.get("blades", .62) * h)
    for q, al in ((-9 * v, .16), (-5 * v, .25), (0, 1)): c.save(); c.translate(X, Y); c.rotate(a + x.get("turn0", 12) + q); p = skia.Paint(AntiAlias=True); p.setAlphaf(al); c.drawImage(im, -w / 2, -hh / 2, LIN, p); c.restore()
    if x.get("bulb"): bulb(f, c, *x["bulb"], v, now)
def bulb(f, c, x, y, h, v, now):
    W, H = f.W, f.H; im, _, _, w, hh = f.cut("bulb", h * H); X, Y = x * W, y * H; R = h * H * 1.5
    if v > .02:
        g = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, Shader=skia.GradientShader.MakeRadial((X, Y + hh * .18), R, [skia.Color(255, 240, 120, int(235 * v)), skia.Color(255, 170, 40, int(110 * v)), skia.Color(255, 120, 40, 0)], [0, .35, 1])); c.drawCircle(X, Y + hh * .18, R, g)
    c.drawImage(im, X - w / 2, Y - hh / 2, LIN)
    if v > .02: q = only(YEL, .62 * v); q.setBlendMode(skia.BlendMode.kPlus); c.drawImage(im, X - w / 2, Y - hh / 2, LIN, q)
def d_lit(f, c, x, t, T, key, cam, now):
    """Bulbs that come on one after another: at=[(when, x, y, h)]."""
    for when, X, Y, h in x["steps"]: bulb(f, c, X, Y, h, clamp((t - when) / .35) if t > when else 0, now)
def d_dig(f, c, x, t, T, key, cam, now):
    """A fossil under slabs of rock. The slabs break off and fall, and what is left showing is always the same fossil."""
    if t < 0: return
    W, H, u = f.W, f.H, f.u; im, sh, m, w, h = f.cut(x["img"], x.get("h", .2) * H); X, Y = x.get("x", .5) * W, x.get("y", .5) * H; c.drawImage(im, X - w / 2, Y - h / 2, LIN); nx, ny = x.get("grid", (7, 3)); over = x.get("over", 3.0); g = rng("dig", *key); dx, dy = (w + 60 * u) / nx, (h + 60 * u) / ny; pts = {(i, j): ((i / nx - .5) * (w + 60 * u) + (g.uniform(-.24, .24) * dx if 0 < i < nx else 0), (j / ny - .5) * (h + 60 * u) + (g.uniform(-.24, .24) * dy if 0 < j < ny else 0)) for i in range(nx + 1) for j in range(ny + 1)}
    order = g.permutation(nx * ny) if not x.get("sweep") else np.argsort([(i if x["sweep"] > 0 else nx - i) + g.uniform(0, 1.6) for j in range(ny) for i in range(nx)]); rank = {int(q): n for n, q in enumerate(order)}
    for j in range(ny):
        for i in range(nx):
            n = j * nx + i; k = t - x.get("go", 0) - over * rank[n] / (nx * ny); fall = max(0.0, k)
            if fall > .9 or rank[n] >= nx * ny * x.get("until", 1.0) and k > 0: 
                if fall > .9 and rank[n] < nx * ny * x.get("until", 1.0): continue
                fall = 0
            q = skia.Path(); q.addPoly([skia.Point(*pts[a]) for a in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], True); b = q.getBounds(); c.save(); c.translate(X + (b.centerX() - 0) * fall * .6, Y + 1500 * u * fall * fall); c.translate(b.centerX(), b.centerY()); c.rotate(fall * (90 if (n * 7) % 2 else -90)); c.translate(-b.centerX(), -b.centerY()); c.drawPath(q, ink(("#4a4668", "#5a5580", "#3d3a5c", "#666090")[(n * 5) % 4])); c.drawPath(q, line(INK, 11 * u)); c.save(); c.clipPath(q, True); [c.drawLine(b.left(), b.top() + b.height() * r, b.right(), b.top() + b.height() * (r + .12), line((VIO, MAG, CYA)[(n + int(r * 10)) % 3], 5 * u, .55)) for r in (.25, .55, .8)]; c.restore(); c.restore()
def d_scale(f, c, x, t, T, key, cam, now):
    """Things side by side at one true scale: steps=[(when, img, metres, y)]. Each is drawn as long as its own metres, over the same ruler."""
    W, H, u = f.W, f.H, f.u; L = x["steps"]; far = x.get("metres", math.ceil(max(q[2] for q in L))); m = .90 * W / far; x0 = .05 * W
    for when, img, n, y in L:
        k = t - when
        if k < 0: continue
        im, _, _, w, h = f.cut(img, .2 * H); z = n * m / w; e = out3(clamp(k / .4)); im, _, _, w, h = f.cut(img, .2 * H * z); z = n * m / w; c.save(); c.translate(x0 - 1.1 * W * (1 - e), y * H - h * z); c.scale(z, z); c.drawImage(im, 0, 0, LIN); c.restore()
    Y = x.get("y", .66) * H; e = out3(clamp(t / .5)); c.drawLine(x0, Y, x0 + far * m * e, Y, line(WHITE, 12 * u))
    for i in range(far + 1):
        if i <= far * e: c.drawLine(x0 + i * m, Y - 26 * u, x0 + i * m, Y + 26 * u, line(WHITE, 10 * u)); c.save(); c.translate(x0 + i * m + (0 if 0 < i < far else 14 * u if i == 0 else -14 * u), Y + 74 * u); glyph(f, c, str(i), 62 * u, YEL); c.restore()
def d_glow(f, c, x, t, T, key, cam, now):
    """The glowing board. mid: when the light goes out. go: when somebody starts to write. shine=False: plain paper on a plain board, which nobody can read in the dark. The board only shows its glow in the dark; paper lies on it, and somebody writes on the paper."""
    if t < 0: return
    W, H, u = f.W, f.H, f.u; off = x.get("mid", 0); d = clamp((t - off) / .12) if t > off else 0; X, Y = x.get("x", .5) * W, x.get("y", .46) * H; w, h = x.get("w", .62) * W, x.get("w", .62) * W * 1.22; k = d * (.93 + .07 * math.sin(now * 2.2)) * (x.get("shine", True) is True)
    if d: c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial((X, Y), H * .62, [skia.Color(8, 6, 28, int(110 * d)), skia.Color(8, 6, 28, int(238 * d))], [.20, .75])))
    c.save(); c.translate(X, Y); c.rotate(x.get("rot", -4)); r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    if k: q = ink("#d8ff3e", .85 * k); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 75 * u)); c.drawRoundRect(r.makeOutset(26 * u, 26 * u), 40 * u, 40 * u, q)
    c.drawRoundRect(r, 24 * u, 24 * u, ink("#cfcaa4")); c.drawRoundRect(r, 24 * u, 24 * u, ink("#e4ff52", k)); c.drawRoundRect(r, 24 * u, 24 * u, line(INK, 14 * u)); s = r.makeInset(42 * u, 42 * u)
    if x.get("paper", True):
        c.drawRect(s, ink("#fbf6e4", 1 - .80 * d)); c.drawRect(s, line(INK, 5 * u, .55)); g = rng("glow"); n = 8; [c.drawLine(s.left() + 26 * u, s.top() + (i + 1) * s.height() / (n + 1), s.right() - 26 * u, s.top() + (i + 1) * s.height() / (n + 1), line("#6a63a8", 5 * u, .8)) for i in range(n)]; done = clamp((t - x.get("go", 1e9)) / x.get("over", 3.0)) * n
        for i in range(n):
            q = clamp(done - i); y = s.top() + (i + 1) * s.height() / (n + 1) - 12 * u; L = (s.width() - 70 * u) * (1 if i < n - 1 else .55); p = skia.Path(); p.moveTo(s.left() + 34 * u, y); N = 64
            if q <= 0: continue
            for j in range(1, int(N * q) + 1): e = g.random(); p.lineTo(s.left() + 34 * u + L * j / N, y - (0 if (j + i) % 9 == 0 else e * 34 * u * (1 if j % 2 else .25)))
            l = line(INK, 8 * u); l.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(p, l)
    c.restore()

def d_patterns(f, c, x, t, T, key, cam, now):
    """Every pattern six dots can make, worked out and not typed: 1 to 63, one for each way of raising at least one dot. go: when the letters light up; jump: when the comma and the question mark do."""
    if t < 0: return
    W, H, u = f.W, f.H, f.u; per, n = 9, 63; rows = n // per; q = clamp(t / x.get("over", 2.4)) * n; y0, y1 = x.get("y0", .27) * H, x.get("y1", .74) * H; dx, dy = .92 * W / per, (y1 - y0) / rows; az = {ord(v) - 0x2800 for v in BRAILLE.values()}; marks = {0b10, 0b100110}; assert len(az) == 26 and not az & marks
    for i in range(n):
        k = q - i
        if k <= 0: continue
        m = i + 1; lit = "az" if m in az and t > x.get("go", 1e9) else "mk" if m in marks and t > x.get("jump", 1e9) else ""; X, Y = .04 * W + dx * (i % per + .5), y0 + dy * (i // per + .5); z = 1 + .8 * math.exp(-k * .9); w, h = dx * .84, dy * .88; c.save(); c.translate(X, Y); c.scale(z, z); r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); c.drawRoundRect(r, 12 * u, 12 * u, ink({"az": YEL, "mk": CYA}.get(lit, WHITE))); c.drawRoundRect(r, 12 * u, 12 * u, line(INK, 6 * u))
        for b in range(6): a, v = (b // 3 - .5) * w * .46, (b % 3 - 1) * h * .29; c.drawCircle(a, v, (10.5 if m >> b & 1 else 3.2) * u, ink(MAG if m >> b & 1 else "#b9b2dc"))
        c.restore()
    d_title(f, c, dict(t=f"{int(q)} patterns", y=x.get("y", .19), px=.075, gap=0, wide=.86), 9, T, key, cam, now)
def d_square(f, c, x, t, T, key, cam, now):
    """n rows of n dots, counted as they land. go: when one side lights up and is named, which is the square root."""
    if t < 0: return
    n = x["n"]; W, H, u = f.W, f.H, f.u; w = x.get("w", .62) * W; d = w / n; X, Y = x.get("x", .5) * W - w / 2, x.get("y", .47) * H - w / 2; q = clamp(t / x.get("over", 1.8)) * n * n; g = t > x.get("go", 1e9)
    for i in range(n * n):
        k = q - i
        if k > 0: a, b = i % n, i // n; z = back(clamp(k / 2), 1.8) * (1.12 if g and b == 0 else 1); c.drawCircle(X + (a + .5) * d + 7 * u, Y + (b + .5) * d + 9 * u, d * .40 * z, ink(INK)); c.drawCircle(X + (a + .5) * d, Y + (b + .5) * d, d * .40 * z, ink(YEL if g and b == 0 else x.get("face", CYA))); c.drawCircle(X + (a + .5) * d, Y + (b + .5) * d, d * .40 * z, line(INK, max(4, 60 / n) * u))
    if x.get("label", True): c.save(); c.translate(W / 2, x.get("ly", .19) * H); glyph(f, c, x["label"] if isinstance(x.get("label"), str) else f"{n} × {n} = {n * n}", .085 * H, YEL); c.restore()
    if g: z = back(clamp((t - x["go"]) / .25), 1.6); c.save(); c.translate(W / 2, Y - .035 * H); c.scale(z, z); glyph(f, c, str(n), .075 * H, WHITE); c.restore()
def d_profit(f, c, x, t, T, key, cam, now):
    """What a thing sells for, one coin a dollar. steps=[(when, 'cost'), (when, 'price'), (when, 'left')]. The coins left over are the price take away the cost, so the sum can't come out wrong."""
    if t < 0: return
    W, H, u = f.W, f.H, f.u; cost, price = x["cost"], x["price"]; assert 0 < cost < price; on = {k: t - w for w, k in x["steps"]}; per = 5; d = .150 * W; pay = out3(clamp(on.get("left", -1) / .6)); im, _, _, w, h = f.cut("coin", d * 1.02); y0 = x.get("y", .30) * H; n = price if on.get("price", -1) >= 0 else cost
    for i in range(n):
        late = on["cost"] - .06 * i if i < cost else on["price"] - .05 * (i - cost)
        if late < 0: continue
        z = back(clamp(late / .2), 1.7); mine = i >= cost; X = W / 2 + (i % per - (per - 1) / 2) * d; Y = y0 + (i // per) * d * .98 + (pay * .035 * H if mine else 0); c.save(); c.translate(X, Y); c.scale(z, z); c.drawImage(im, -w / 2, -h / 2, LIN)
        if not mine: c.drawImage(im, -w / 2, -h / 2, LIN, only(MAG, .62 * (1 if on.get("price", -1) < 0 else .5 + .5 * pay)))
        else: c.drawImage(im, -w / 2, -h / 2, LIN, only(YEL, .45))
        c.restore()
    say = [(k, v) for k, v in (("cost", f"${cost} to make"), ("price", f"${price} to buy"), ("left", f"${price - cost} left over")) if on.get(k, -1) >= 0]
    if say: d_title(f, c, dict(t=say[-1][1], y=x.get("ty", .18), px=.075, face=MAG if say[-1][0] == "cost" else YEL), on[say[-1][0]], T, key, cam, now)
def d_sew(f, c, x, t, T, key, cam, now):
    """How a bow tie is sewn. Two strips lie inside out, stitches run round the edge and stop at a gap; then the strip is pulled through the gap, so its pattern comes out and its stitches go in. at 0: stitching. mid: the gap is named. go: the pulling through."""
    if t < 0: return
    W, H, u = f.W, f.H, f.u; w, h = .80 * W, .20 * H; X, Y = W / 2, x.get("y", .46) * H; q = clamp((t - x["go"]) / x.get("over", 1.6)) if "go" in x else 0; sew = clamp(t / x.get("sew", 2.2)) if not x.get("sewn") else 1; r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); gap = .17; c.save(); c.translate(X, Y); c.rotate(-4)
    def strip(a, b, right):
        if b - a < 1e-3: return
        c.save(); c.clipRect(skia.Rect(-w / 2 + w * a - 30 * u, -h, -w / 2 + w * b + (30 * u if b > .999 else 0), h), True); c.drawRoundRect(r.makeOffset(16 * u, 20 * u), 30 * u, 30 * u, ink(INK)); c.drawRoundRect(r, 30 * u, 30 * u, ink(MAG if right else "#d9b7d6")); c.save(); p = skia.Path(); p.addRoundRect(r, 30 * u, 30 * u); c.clipPath(p, True)
        for i in range(12):
            for j in range(4): c.drawCircle(-w / 2 + (i + .5 + .5 * (j % 2)) * w / 11.5, -h / 2 + (j + .5) * h / 4, (17 if right else 11) * u, ink(WHITE if right else "#cba4c8", 1 if right else .7))
        c.restore(); c.drawRoundRect(r, 30 * u, 30 * u, line(INK, 13 * u)); c.restore()
    strip(q, 1, False); strip(0, q, True); s = r.makeInset(34 * u, 34 * u)
    if q < 1:
        p = skia.Path(); g0 = s.centerX() + gap * w / 2; g1 = s.centerX() - gap * w / 2; p.moveTo(g0, s.bottom()); [p.lineTo(*v) for v in ((s.right(), s.bottom()), (s.right(), s.top()), (s.left(), s.top()), (s.left(), s.bottom()), (g1, s.bottom()))]; m = skia.PathMeasure(p, False); o = skia.Path(); m.getSegment(0, m.getLength() * sew, o, True); l = line(INK, 13 * u); l.setPathEffect(skia.DashPathEffect.Make([34 * u, 24 * u], 0)); c.save(); c.clipRect(skia.Rect(-w / 2 + w * q, -h, w, h), True); c.drawPath(o, l); c.restore()
        if 0 < sew < 1: e = m.getPosTan(m.getLength() * sew)[0]; c.save(); c.translate(e.x(), e.y()); c.rotate(-40 + 14 * math.sin(now * 16)); c.drawLine(0, 0, 0, -170 * u, line(INK, 20 * u)); c.drawLine(0, 0, 0, -170 * u, line(WHITE, 11 * u)); c.restore()
        if q == 0 and t > x.get("mid", 1e9): z = 1 + .2 * math.sin(now * 7); c.drawOval(skia.Rect.MakeXYWH(-gap * w * .62 * z, s.bottom() - 46 * u * z, gap * w * 1.24 * z, 92 * u * z), line(YEL, 13 * u))
    c.restore()
def d_trick(f, c, x, t, T, key, cam, now):
    """Squaring a number that ends in five, worked out line by line. steps=[(when, 'ask'), (when, 'next'), (when, 'times'), (when, 'end'), (when, 'sum')]"""
    n = x["n"]; a = n // 10; assert n % 10 == 5 and a * (a + 1) * 100 + 25 == n * n; W, H = f.W, f.H; on = {k: t - w for w, k in x["steps"]}; row = lambda s, y, px, face, k: d_title(f, c, dict(t=s, y=y, px=px, face=face, gap=.02, rot=-2, wide=.9), on.get(k, -1), T, key, cam, now); row(f"{n} × {n}", .17, .10, YEL, "ask"); row(f"{a} × {a + 1}", .33, .09, CYA, "next"); done = on.get("sum", -1) >= 0
    if on.get("times", -1) >= 0 and not done: glue = on.get("end", -1) >= 0; d_title(f, c, dict(t=f"{a * (a + 1)}", y=.52, x=.32 if glue else .5, px=.14, face=CYA, gap=.02, rot=-2), on["times"], T, key, cam, now); d_title(f, c, dict(t="25", y=.52, x=.68, px=.14, face=MAG, gap=.02, rot=-2), on.get("end", -1), T, key, cam, now)
    if done: row(f"{n * n:,}", .52, .16, YEL, "sum")
def d_roots(f, c, x, t, T, key, cam, now):
    """Ten six-digit numbers and their square roots, worked out here. They are examples and not the ones in the contest. go: when the answers start."""
    if t < 0: return
    W, H, u = f.W, f.H, f.u; g = rng("roots"); L = [int(v) for v in g.integers(100000, 999999, 10)]; y0, dy = x.get("y0", .23) * H, x.get("dy", .053) * H
    for i, n in enumerate(L):
        k = t - .09 * i
        if k < 0: continue
        e = 1 - out3(clamp(k / .25)); Y = y0 + dy * i; k2 = t - x.get("go", 1e9) - x.get("over", 2.4) * i / 10; w, h = .84 * W, dy * .84; c.save(); c.translate(W / 2 - e * W, Y); r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); c.drawRect(r.makeOffset(10 * u, 10 * u), ink(MAG)); c.drawRect(r, ink(WHITE)); c.drawRect(r, line(INK, 7 * u)); ft = stage.font("fraunces-800", dy * .62)
        for s, X, al, col_ in ((f"{n:,}", -.38 * W, 1, INK), (f"{math.sqrt(n):.3f}", .10 * W, clamp(k2 / .1) if k2 > 0 else 0, VIO)):
            if al: c.drawString(s, X, dy * .22, ft, ink(col_, al))
        c.restore()

if __name__ == "__main__":
    # neon.py mat|comb FILE: two plain backdrops made here, because drawn ones grow things nobody asked for
    import sys; W, H = 1080, 1920; y, x = np.mgrid[0:H, 0:W].astype(np.float32); x, y = x / W - .5, y / H - .5; c3 = lambda h: np.array(stage.rgb(h), np.float32); r = np.hypot(x, y * 1.25); k = np.clip(1.05 - r / .62, 0, 1)[..., None]; a = c3(NAVY) * (1 - k) + (c3("#4a22c4") * (1 - k ** 2) + c3("#d02ab0") * k ** 2) * k; a = np.dstack([a.clip(0, 255), np.full((H, W), 255.)]).astype(np.uint8).copy(); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    if sys.argv[1] == "comb":
        R = 118; g = rng("comb")
        for i in range(-1, 12):
            for j in range(-1, 8):
                X, Y = (j + .5 * (i % 2)) * R * 1.76, i * R * 1.52; p = skia.Path(); p.addPoly([skia.Point(X + R * .93 * math.sin(math.pi / 3 * q), Y - R * .93 * math.cos(math.pi / 3 * q)) for q in range(6)], True); h = (MAG, CYA, VIO)[int(g.integers(0, 3))]; e = min(1, math.hypot((X - W / 2) / W, (Y - H * .45) / H) / .5) ** 1.5
                if g.random() < .30: c.drawPath(p, ink(h, .55 * e))
                gl = line(h, 22, .55 * e); gl.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)); c.drawPath(p, gl); c.drawPath(p, line(h, 7, .25 + .75 * e))
    d = dots(W, H, lambda X, Y: np.abs(X - .5) + np.abs(Y - .5) - .30, NAVY, 24); p = skia.Paint(); p.setAlphaf(.6); c.drawImage(d, 0, 0, LIN, p); g = rng("strokes")
    if sys.argv[1] == "mat":
        for i in range(26): X, Y, L = g.uniform(-.1, 1) * W, g.uniform(0, 1) * H, g.uniform(120, 460); c.drawLine(X, Y, X + L, Y - L * .42, line((MAG, CYA, VIO)[i % 3], g.uniform(3, 15), .34))
    s.flushAndSubmit() if hasattr(s, "flushAndSubmit") else None; cv2.imwrite(sys.argv[2], cv2.cvtColor(a, cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_WEBP_QUALITY, 92])
