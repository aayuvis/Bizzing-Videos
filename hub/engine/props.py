"""Moving things that must be true. Each one works its own facts out: a film can't hand it a wrong answer.

share   2,027 cookies are always 2,027 cookies, and the leftovers are the real remainder
globe   real coastlines, no borders; midnight sweeps in time-zone order; the real date line
isles   Samoa and American Samoa from real coastlines, with the date line between them
page    a calendar page, which can be torn off
jar     one coin is one dollar; what leaves the jar is what was spent
"""
import functools, json, math, os
import cv2, numpy as np, skia
from stage import INK, PLUM, GOLD, CREAM, CORAL, HERE, GRAIN, back, clamp, col, fill, font, io, line, out3, rgb, rng, shade
LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

# ---------------------------------------------------------------- sharing out
@functools.lru_cache(1)
def cookie(px=128):
    a = np.zeros((px, px, 4), np.uint8); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); h = px / 2; c.drawCircle(h, h, h * .97, fill("#a8662a")); c.drawCircle(h - px * .012, h - px * .02, h * .87, fill("#e9ae55"))
    for x, y in ((.36, .30), (.64, .34), (.50, .52), (.30, .60), (.70, .64), (.48, .77)): c.drawCircle(px * x, px * y, px * .062, fill("#4a2a1c"))
    return skia.Image.fromarray(a.copy(), skia.kRGBA_8888_ColorType)
@functools.lru_cache(64)
def layout(n, by, W, H, top=.20, foot=.57):
    """Where each of n things goes when shared between `by` people. "word": they spell n. "each": one apiece. Returns places, sizes, which are left over."""
    r = rng("share", n, by); left = np.zeros(n, bool)
    if by == "word":
        m = np.zeros((H, W, 4), np.uint8); c = skia.Surface(m, colorType=skia.kRGBA_8888_ColorType).getCanvas(); s = str(n); px = .33 * H; f = font("fraunces-800", px); px *= min(1, W * .86 / max(f.measureText(s[:2]), f.measureText(s[2:]))); f = font("fraunces-800", px)
        for i, w in enumerate((s[:2], s[2:])): c.drawString(w, W / 2 - f.measureText(w) / 2, H * .43 + (i * .84 - .16) * px, f, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True))
        ink = m[..., 3] > 128; lo, hi = 4.0, 60.0
        def spots(p): y, x = np.mgrid[0:H:p * .866, 0:W:p]; x = x + (np.arange(x.shape[0]) % 2)[:, None] * p / 2; q = np.stack([x.ravel(), y.ravel()], 1); q = q[(q[:, 0] < W) & (q[:, 1] < H)]; return q[ink[q[:, 1].astype(int), q[:, 0].astype(int)]]
        for _ in range(26): p = (lo + hi) / 2; lo, hi = (p, hi) if len(spots(p)) >= n else (lo, p)
        q = spots(lo); q = q[np.sort(r.permutation(len(q))[:n])]; return q, np.full(n, lo * 1.12), left
    if by == "each":
        cols = int(math.sqrt(n * .92 * W / (.62 * H))); q = np.array([((i % cols + .5) / cols * .92 + .04, i // cols) for i in range(n)]); q = q * [W, .62 * H / (n // cols + 1)] + [0, .13 * H]; return q, np.full(n, .92 * W / cols * .8), left
    k = n // by; w = W * (.86 if by > 1 else .5); cw = w / (by + (by - 1) * .22); high = (foot - top) * H; cols = max(1, math.ceil(cw / math.sqrt(high * cw / k))); p = cw / cols; q = np.zeros((n, 2)); size = np.full(n, p * 1.06)
    for g in range(by): i = np.arange(k); x0 = (W - w) / 2 + g * cw * 1.22; q[g * k:(g + 1) * k] = np.stack([x0 + (i % cols + .5) * p, foot * H - (i // cols + .5) * p], 1)
    e = n - by * k; left[by * k:] = True; d = min(.075 * H, W * .8 / max(1, e)); q[by * k:] = np.array([(W / 2 + (i - (e - 1) / 2) * d * 1.05, (top - .062) * H) for i in range(e)]).reshape(-1, 2); size[by * k:] = d
    assert by * k + e == n and 0 <= e < by or by == 1; return q, size, left
def d_share(f, c, x, t, T, key, cam, now):
    """n cookies move from one way of sharing to the next. steps=[(when, by), ...]; frm is how they start."""
    n, W, H = x["n"], f.W, f.H; st = [(-9, x.get("frm", "word"))] + [tuple(s) for s in x.get("steps", [])]; tt = t + x.get("at", 0); i = max(j for j, s in enumerate(st) if s[0] <= tt); im = cookie(); g = f.gone(x, t)
    kw = (x.get("top", .225), x.get("foot", .57)); b, sb, lb = layout(n, st[i][1], W, H, *kw); a, sa, _ = layout(n, st[max(0, i - 1)][1], W, H, *kw); over = x.get("over", 1.0); d = rng("lag", n).uniform(0, .35, n); q = np.clip((tt - st[i][0]) / over - d, 0, .65) / .65 if i else np.ones(n); q = q * q * (3 - 2 * q)
    arc = np.sin(math.pi * q) * H * .02; P = a + (b - a) * q[:, None]; Z = sa + (sb - sa) * q; paint = skia.Paint(AntiAlias=True); paint.setAlphaf(1 - g)
    if i == 0 and x.get("pop", False): Z = Z * np.array([back(clamp((t - v * 1.4) / .3), 2) for v in d])
    for j in range(n):
        s = Z[j]; X, Y = P[j, 0], P[j, 1] - arc[j]
        if lb[j]: Y += math.sin(now * 5 + j) * s * .06; k = q[j]; c.drawCircle(X, Y, s * .60, skia.Paint(AntiAlias=True, Color=col(CORAL, .95 * k * (1 - g)))); c.drawCircle(X, Y, s * .54, skia.Paint(AntiAlias=True, Color=col(CREAM, k * (1 - g))))
        c.drawImageRect(im, skia.Rect(X - s / 2, Y - s / 2, X + s / 2, Y + s / 2), LIN, paint)

# ---------------------------------------------------------------- the world
TW, TH = 3600, 1800
@functools.lru_cache(1)
def world():
    d = json.load(open(os.path.join(HERE, "world.json"))); land = np.zeros((TH, TW), np.uint8); xy = lambda r, o=0: np.round((np.array(r) * [1, -1] + [o, 90]) * 10 * 16).astype(np.int32)
    for r in d["land"]:
        for o in (0, 360): cv2.fillPoly(land, [xy(r, o)], 255, cv2.LINE_AA, 4)
    L = land.astype(np.float32)[..., None] / 255; gr = np.tile(GRAIN, (TH // 768 + 1, TW // 768 + 1))[:TH, :TW, None]; sh = cv2.GaussianBlur(np.roll(land, (7, 5), (0, 1)), (0, 0), 5).astype(np.float32)[..., None] / 255
    def tex(sea, earth): return np.clip((np.array(rgb(sea)) * (1 - .55 * sh) * (1 - L) + np.array(rgb(earth)) * L) * gr, 0, 255).astype(np.uint8)
    side = np.zeros((TH, TW), np.uint8); cv2.fillPoly(side, [xy([[150, 90]] + d["line"] + [[150, -90]])], 1, cv2.LINE_8, 4); lon = (np.arange(TW, dtype=np.float32) + .5) / 10; off = np.where(lon > 180, lon - 360, lon) / 15 * np.ones((TH, 1), np.float32); mid = (lon > 150) & (lon < 215); off = np.where(mid & (side == 1), lon / 15, np.where(mid, (lon - 360) / 15, off)).astype(np.float32)
    return dict(before=tex("#262a63", "#8a6aa6"), after=tex("#3a4a9c", GOLD), off=off, line=d["line"], samoa=d["samoa"])
def view(x, tt):
    """Where the globe is turned, and how far midnight has got, at one moment."""
    p = x["path"]; i = max([j for j, q in enumerate(p) if q[0] <= tt] or [0]); a, b = p[i], p[min(i + 1, len(p) - 1)]; q = io((tt - a[0]) / max(.01, b[0] - a[0])) if b is not a else 0; return [u + (v - u) * q for u, v in zip(a[1:], b[1:])]
def project(lon, lat, lon0, lat0):
    a, b, l = math.radians(lat), math.radians(lat0), math.radians(lon - lon0); return math.cos(a) * math.sin(l), math.cos(b) * math.sin(a) - math.sin(b) * math.cos(a) * math.cos(l), math.sin(b) * math.sin(a) + math.cos(b) * math.cos(a) * math.cos(l)
def d_globe(f, c, x, t, T, key, cam, now):
    """path=[(when, lon, lat, midnight, size)]: midnight is the time zone it has reached, 14 first and -12 last. pins=[(when, name, lon, lat)]. line: when the date line appears."""
    w, W, H, u, tt = world(), f.W, f.H, f.u, t + x.get("at", 0); lon0, lat0, mid, r = view(x, tt); r *= W; cx, cy = x.get("x", .5) * W, x.get("y", .42) * H; q = back(clamp(t / .7), 1.3) if x.get("enter", True) else 1; g = f.gone(x, t); r *= q * (1 - .2 * g)
    x0, x1, y0, y1 = (int(v) for v in (max(0, cx - r - 2), min(W, cx + r + 2), max(0, cy - r - 2), min(H, cy + r + 2)))
    gx, gy = np.meshgrid((np.arange(x0, x1, 2, np.float32) + .5 - cx) / r, -(np.arange(y0, y1, 2, np.float32) + .5 - cy) / r); rho = np.sqrt(gx ** 2 + gy ** 2); z = np.sqrt(np.clip(1 - rho ** 2, 0, 1)); s0, c0 = math.sin(math.radians(lat0)), math.cos(math.radians(lat0)); lat = np.degrees(np.arcsin(np.clip(z * s0 + gy * c0, -1, 1))); ln = np.radians(lon0) + np.arctan2(gx, z * c0 - gy * s0)
    size = (x1 - x0, y1 - y0); up = lambda m: cv2.resize(m.astype(np.float32), size, interpolation=cv2.INTER_LINEAR); sx, sy = up(np.cos(ln)), up(np.sin(ln)); mx = (np.degrees(np.arctan2(sy, sx)) % 360 * 10 - .5).astype(np.float32); my = up((90 - lat) * 10 - .5); R = up(rho); smp = lambda im, how=cv2.INTER_LINEAR: cv2.remap(im, mx, my, how, borderMode=cv2.BORDER_WRAP)
    o = smp(w["off"], cv2.INTER_NEAREST) - mid; m = cv2.GaussianBlur(np.clip(o / .3 + .5, 0, 1), (0, 0), 1.2)[..., None]; a = smp(w["before"]) * (1 - m) + smp(w["after"]) * m
    if x.get("front", True): a = a + (np.exp(-(o / .38) ** 2) * clamp((11.6 - abs(mid)) / 1.2))[..., None] * np.array([120, 84, 20], np.float32)
    a = a * (1.06 - .42 * np.clip(R, 0, 1) ** 5)[..., None]; al = np.clip((1 - R) * r, 0, 1)[..., None] * (1 - g); im = skia.Image.fromarray(np.dstack([np.clip(a, 0, 255) * al, al * 255]).astype(np.uint8).copy(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    if r < W: c.drawCircle(cx + 10 * u, cy + 22 * u, r + 12 * u, shade(.6 * (1 - g), 30 * u)); c.drawCircle(cx, cy, r + 11 * u, fill(CREAM, 1 - g))
    c.drawImage(im, x0, y0)
    if x.get("line") is not None and tt > x["line"]:
        k = clamp((tt - x["line"]) / x.get("line_over", 1.4)); n = max(2, int(len(w["line"]) * k)); p = skia.Path(); pen = False
        for a_, b_ in w["line"][:n]:
            X, Y, Z = project(a_, b_, lon0, lat0)
            if Z < .02: pen = False; continue
            (p.lineTo if pen else p.moveTo)(cx + X * r, cy - Y * r); pen = True
        c.drawPath(p, line(INK, 17 * u, .5)); c.drawPath(p, line(CORAL, 10 * u)); l = line(CREAM, 4 * u); l.setPathEffect(skia.DashPathEffect.Make([20 * u, 16 * u], -now * 26 * u)); c.drawPath(p, l)
    pins = x.get("pins", [])
    for i, (when, name, lo, la) in enumerate(pins):
        if tt < when: continue
        X, Y, Z = project(lo, la, lon0, lat0)
        if Z < .08: continue
        k = back(clamp((tt - when) / .4), 2.5); X, Y = cx + X * r, cy - Y * r; c.drawCircle(X, Y, 30 * u * (1 + .6 * ((now * .8) % 1)), skia.Paint(AntiAlias=True, Color=col(CORAL, .45 * (1 - (now * .8) % 1)))); c.save(); c.translate(X, Y); c.scale(k, k); c.drawCircle(3 * u, 6 * u, 16 * u, shade(.5, 6 * u)); c.drawCircle(0, 0, 16 * u, fill(CORAL)); c.drawCircle(0, 0, 7 * u, fill(CREAM)); c.restore()
        nxt = pins[i + 1][0] if i + 1 < len(pins) else 1e9
        if name and tt < nxt + .15 or x.get("keep"): c.save(); f.d_tag(c, dict(t=name, x=clamp(X / W, .27, .73), y=(Y - 122 * u) / H, px=x.get("px", .052)), tt - when, T, key, cam, now); c.restore()

@functools.lru_cache(1)
def islands():
    out = []
    for r in world()["samoa"]: p = skia.Path(); q = [((a + 171.72) * .97, -(b + 13.98)) for a, b in r]; p.moveTo(*q[0]); [p.lineTo(*v) for v in q[1:]]; p.close(); out.append((p, r[0][0] < -171.1))
    return out
def d_isles(f, c, x, t, T, key, cam, now):
    """Samoa, the date line and American Samoa. hop: when the line jumps from the west side of Samoa to the east, as it did in 2011."""
    W, H, u, tt = f.W, f.H, f.u, t + x.get("at", 0); s = W * .37; ox, oy = W * .5, x.get("y", .44) * H; c.drawRect(skia.Rect(0, 0, W, H), fill("#2b3478")); q = 1 if x.get("hop") is None else io((tt - x["hop"]) / .9)
    pts = [((a - 360 + 171.72) * .97, -(b + 13.98)) for a, b in world()["line"] if -20 < b < -8]; p = skia.Path(); [(p.lineTo if i else p.moveTo)(ox + (a * q + (-1.36) * (1 - q)) * s, oy + b * s - (math.sin(math.pi * q) * 60 * u if q < 1 else 0)) for i, (a, b) in enumerate(pts)]
    east = skia.Path(p); east.lineTo(W * 1.5, oy + 6 * s); east.lineTo(W * 1.5, oy - 6 * s); east.close(); c.drawPath(east, fill("#1f1c50"))
    for i in range(46): r = rng("wave", i); X, Y = (r.uniform(0, 1) + .006 * now) % 1 * W, r.uniform(0, 1) * H; v = skia.Path(); v.moveTo(X, Y); v.quadTo(X + 17 * u, Y - 11 * u, X + 34 * u, Y); v.quadTo(X + 51 * u, Y + 11 * u, X + 68 * u, Y); c.drawPath(v, line("#8fa0e8", 3 * u, .30))
    for i, (path, west) in enumerate(islands()):
        k = back(clamp((t - i * .06) / .6), 1.6); c.save(); c.translate(ox, oy); c.scale(s, s); b = path.getBounds(); c.translate(b.centerX(), b.centerY()); c.scale(k, k); c.translate(-b.centerX(), -b.centerY())
        for dx, h, wide in ((.030, INK, .055), (0, CREAM, .040), (0, GOLD if west else CORAL, 0)):
            c.save(); c.translate(dx * .6, dx); z = fill(h)
            if h != INK or dx == 0: z = skia.Paint(AntiAlias=True, Color=col(h))
            else: z = shade(.6, .02)
            if wide: z.setStyle(skia.Paint.kStrokeAndFill_Style); z.setStrokeWidth(wide); z.setStrokeJoin(skia.Paint.kRound_Join)
            c.drawPath(path, z); c.restore()
        c.restore()
    c.drawPath(p, line(INK, 20 * u, .5)); c.drawPath(p, line(CORAL, 12 * u)); l = line(CREAM, 5 * u); l.setPathEffect(skia.DashPathEffect.Make([24 * u, 18 * u], -now * 30 * u)); c.drawPath(p, l)

# ---------------------------------------------------------------- calendar, jar
def d_page(f, c, x, t, T, key, cam, now):
    """A page of a calendar: a small line above, big words below. out + exit="tear": it is torn off and falls."""
    W, H, u = f.W, f.H, f.u; w = x.get("w", .3) * W; h = w * 1.12; q = clamp(t / .5); r = rng("page", x["big"]).uniform(-1, 1); g = 0 if x.get("out") is None else max(0, t + x.get("at", 0) - x["out"]); c.translate(x.get("x", .5) * W, x.get("y", .4) * H - (1 - back(q, 1.4)) * H * .6)
    if g: c.translate(60 * u * g * r, 1500 * u * g * g - 40 * u * g); c.rotate(-75 * g)
    c.rotate(x.get("rot", 1.6 * r) + .5 * math.sin(now * 1.3 + r * 5)); R = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), w * .05, w * .05); c.save(); c.translate(8 * u, 15 * u); c.drawRRect(R, shade(.55, 16 * u)); c.restore(); faded = x.get("faded"); c.drawRRect(R, fill("#b9a9c4" if faded else CREAM)); c.save(); c.clipRRect(R, True); c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, -h / 2 + h * .27), fill(PLUM if faded else x.get("band", CORAL))); c.restore()
    for s, y, box, face, name in ((x.get("top", ""), -h * .5 + h * .135, h * .15, CREAM, "hanken-700"), (x["big"], h * .13, x.get("tall", .46) * h, x.get("ink", INK), "fraunces-800")):
        px = box; ft = font(name, px); m = ft.measureText(s); px *= min(1, w * .86 / max(1, m)); ft = font(name, px); c.drawString(s, -ft.measureText(s) / 2, y + px * .35, ft, skia.Paint(AntiAlias=True, Color=col(face)))
    for sx in (-.28, .28): c.drawCircle(sx * w, -h / 2 + h * .02, w * .028, fill(INK)); c.drawLine(sx * w, -h / 2 + h * .02, sx * w, -h / 2 - h * .07, line(GOLD, w * .024))
def d_jar(f, c, x, t, T, key, cam, now):
    """A glass jar where one coin is one dollar. leave=(how many, when): that many go, and the number under the jar follows the coins."""
    W, H, u, tt = f.W, f.H, f.u, t + x.get("at", 0); n = x["n"]; k, when = x.get("leave", (0, 1e9)); assert 0 <= k <= n; per = 5; d = x.get("coin", .078) * W; X0, Y0 = x.get("x", .5) * W, x.get("y", .62) * H; wide = per * d * 1.02 + d * .5; rows = math.ceil(x.get("room", 40) / per); tall = rows * d * .84 + d * .9; J = skia.RRect.MakeRectXY(skia.Rect(X0 - wide / 2, Y0 - tall, X0 + wide / 2, Y0 + d * .16), d * .55, d * .55); q = back(clamp(t / .55), 1.6); c.translate(X0, Y0); c.scale(1, max(.02, q)); c.translate(-X0, -Y0)
    c.save(); c.translate(0, d * .1); c.scale(1, 1); c.drawRRect(J, shade(.45, 20 * u)); c.restore(); c.drawRRect(J, skia.Paint(AntiAlias=True, Color=skia.Color(214, 222, 255, 46))); im = f.cut("coin", d)[0]; here = n
    for i in range(n):
        row, cl = divmod(i, per); r = rng("jar", i); X = X0 + (cl - (per - 1) / 2) * d * 1.02 + (d * .22 if row % 2 else -d * .22) * .5; Y = Y0 - d * .42 - row * d * .84; j = n - 1 - i; go = tt - when - j * .06 if j < k else -1
        if go > 0: here -= 1; X += (x.get("to", 1) * W * .75 + r.uniform(-40, 40) * u) * go * 1.1; Y += -H * .30 * go + H * .42 * go * go - H * .10 * math.sin(min(1, go * 3) * math.pi / 2)
        if go > 1.3: continue
        drop = clamp((t - .25 - i * .012) / .35) if x.get("fall", True) else 1
        if drop <= 0: continue
        c.save(); c.translate(X, Y - (1 - drop ** 2) * H * .2); c.rotate(r.uniform(0, 360) + (400 * go if go > 0 else 0)); c.drawCircle(d * .03, d * .06, d * .47, shade(.4, d * .05)); c.drawImageRect(im, skia.Rect(-d * .49, -d * .49, d * .49, d * .49), LIN); c.restore()
    c.drawRRect(J, line("#dfe6ff", 7 * u, .75)); c.drawLine(X0 - wide * .39, Y0 - tall * .84, X0 - wide * .39, Y0 - tall * .28, line("#ffffff", 13 * u, .38)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(X0 - wide * .44, Y0 - tall - d * .30, X0 + wide * .44, Y0 - tall + d * .06), d * .14, d * .14), fill(PLUM))
    if x.get("tell", True): c.save(); f.d_tag(c, dict(t=f"${here}", x=X0 / W, y=Y0 / H + .022, px=.085, rot=0, face=GOLD), t - .3, T, key, cam, now); c.restore()

def check(s, x, shot):
    """What a viewer would catch. Returns the problems in plain words."""
    bad = []
    if x["k"] == "globe":
        for when, name, lo, la in x.get("pins", []):
            z = project(lo, la, *view(x, when + .25)[:2])[2]
            if z < .3: bad.append(f"shot {s}: {name} is behind the globe or on its edge when it is named")
            if x.get("sweep"):
                w = world(); o = w["off"][int((90 - la) * 10), int(lo % 360 * 10)]; m = view(x, when + .5)[2]
                if o < m: bad.append(f"shot {s}: {name} is named before midnight has reached it ({o:.1f} against {m:.1f})")
        for a, b in zip(x["path"], x["path"][1:]):
            if b[3] > a[3] + 1e-6: bad.append(f"shot {s}: midnight goes backwards")
            if abs(b[1] - a[1]) > 120: bad.append(f"shot {s}: the globe spins the long way round, from {a[1]} to {b[1]}")
    if x["k"] == "share":
        for _, by in x.get("steps", []):
            if isinstance(by, int):
                q, z, left = layout(x["n"], by, 1080, 1920)
                if left.sum() != x["n"] % by: bad.append(f"shot {s}: {by} friends leaves the wrong number over")
    return bad
