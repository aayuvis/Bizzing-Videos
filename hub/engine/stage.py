#!/usr/bin/env python3
"""The paper theatre: turns a film.py shot list into frames.

Everything that moves is computed here, on this machine, from still pictures: nothing is
generated video. A set gets real camera depth from a depth map; characters are paper
puppets; letters come down on strings, each on the moment the narrator says it.

No randomness without a seed, so any frame can be drawn again and be identical.
"""
import json, math, os, re, sys
import cv2, numpy as np, skia
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__))
INK, PLUM, GOLD, CREAM, CORAL, CHERRY = "#1d1a45", "#4a2350", "#f0b13c", "#fbf1dc", "#e8674a", "#d42a55"
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
col = lambda h, a=1.0: skia.Color(*rgb(h), int(max(0, min(1, a)) * 255))
clamp = lambda x, a=0.0, b=1.0: a if x < a else b if x > b else x
out3 = lambda x: 1 - (1 - clamp(x)) ** 3
io = lambda x: (lambda x: x * x * (3 - 2 * x))(clamp(x))
def back(x, s=1.9): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def rng(*k): return np.random.default_rng(abs(hash(tuple(map(str, k)))) % 2 ** 32 if False else int.from_bytes(__import__("hashlib").md5("|".join(map(str, k)).encode()).digest()[:4], "little"))
toks = lambda s: [x for x in (re.sub(r"[^a-z0-9]", "", w.lower()) for w in str(s).split()) if x]

_face, FACES = {}, {}          # a theme can swap one typeface for another
def font(name, px):
    name = FACES.get(name, name)
    if name not in _face: _face[name] = skia.Typeface.MakeFromFile(os.path.join(HERE, "fonts", name + ".ttf"))
    f = skia.Font(_face[name], px); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f

def _grain(n=768):
    r = np.random.default_rng(7); g = np.zeros((n, n), np.float32)
    for s, a in ((1, .5), (2.2, .8), (9, .9), (40, .7)):
        x = cv2.GaussianBlur(np.pad(r.standard_normal((n, n)).astype(np.float32), 160, "wrap"), (0, 0), s)[160:-160, 160:-160]; g += a * x / x.std()
    e = cv2.GaussianBlur(g, (0, 0), 1); e = e - np.roll(e, (2, 2), (0, 1))
    return np.clip(1 + .020 * g + .035 * e / e.std(), .8, 1.18)
GRAIN = _grain()
_paper = {}
def paper(h):
    """A shader of real-looking paper in one colour."""
    if h not in _paper:
        a = np.dstack([np.clip(GRAIN * c, 0, 255) for c in rgb(h)] + [np.full(GRAIN.shape, 255.)]).astype(np.uint8).copy()
        _paper[h] = skia.Image.fromarray(a, skia.kRGBA_8888_ColorType).makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(skia.FilterMode.kLinear))
    return _paper[h]
def fill(h, a=1.0): p = skia.Paint(AntiAlias=True, Shader=paper(h)); p.setAlphaf(clamp(a)); return p
def shade(a=.5, blur=14): return skia.Paint(AntiAlias=True, Color=skia.Color(8, 5, 28, int(255 * clamp(a))), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(.1, blur)))
def line(h, w, a=1.0): return skia.Paint(AntiAlias=True, Color=col(h, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)

# ------------------------------------------------------------------ pictures
def find(d, n):
    for e in ([d] if isinstance(d, str) else d):
        for x in ("webp", "png", "jpg"):
            p = os.path.join(e, f"{n}.{x}")
            if os.path.exists(p): return p
    raise FileNotFoundError(f"no picture called {n} in {d}")

_ort = None
def depth_of(img, cache):
    """How near each part of a set is, 0 far to 1 near. Worked out once, then kept."""
    if os.path.exists(cache): return cv2.imread(cache, 0).astype(np.float32) / 255
    global _ort
    if _ort is None:
        import onnxruntime as o
        _ort = o.InferenceSession(os.environ.get("DEPTH_MODEL", os.path.expanduser("~/.cache/bizzing/depth.onnx")), providers=["CPUExecutionProvider"])
    x = cv2.resize(img, (924, 518), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = _ort.run(None, {_ort.get_inputs()[0].name: x})[0].squeeze()
    lo, hi = np.percentile(d, 2), np.percentile(d, 98); d = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1).astype(np.float32)
    d = cv2.GaussianBlur(cv2.dilate(d, np.ones((5, 5))), (0, 0), 1.6)
    os.makedirs(os.path.dirname(cache), exist_ok=True); cv2.imwrite(cache, (d * 255).astype(np.uint8)); return d

def cutout(path):
    """Lift a subject off its green sheet: soft edge, no green spill. Returns separate pieces, left to right."""
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB).astype(np.float32); h, w = im.shape[:2]
    e = np.concatenate([im[:12].reshape(-1, 3), im[:, :12].reshape(-1, 3), im[:, -12:].reshape(-1, 3)]); b = np.median(e, 0)
    k = (im[..., 1] - np.maximum(im[..., 0], im[..., 2])) / max(20, b[1] - max(b[0], b[2]))
    a = np.clip((.62 - k) / .42, 0, 1); im[..., 1] = np.minimum(im[..., 1], np.maximum(im[..., 0], im[..., 2]) * 1.0)
    a = cv2.erode(a, np.ones((3, 3))); a = cv2.GaussianBlur(a, (0, 0), .8)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8)); big = [i for i in range(1, n) if st[i, 4] > .004 * h * w]
    top = max(st[i, 4] for i in big); big = sorted([i for i in big if st[i, 4] > .12 * top], key=lambda i: st[i, 0]); res = []
    for i in big:
        x, y, ww, hh = st[i, :4]; m = cv2.dilate((lab == i).astype(np.uint8), np.ones((9, 9))); q = 6
        s = np.s_[max(0, y - q):y + hh + q, max(0, x - q):x + ww + q]
        res.append(np.dstack([im[s], (a * m)[s] * 255]).clip(0, 255).astype(np.uint8))
    return res

class Set:
    """A paper set seen by a camera that can move into it."""
    def __init__(self, film, name, crop=None):
        img = cv2.cvtColor(cv2.imread(find(film.art, name)), cv2.COLOR_BGR2RGB); d = depth_of(img, os.path.join(film.build, "depth", name + ".png")); W, H = film.W, film.H
        x0, y0, x1, y1 = crop or (0, 0, 1, 1); h, w = img.shape[:2]; img = img[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; h, w = img.shape[:2]
        dh, dw = d.shape; d = d[int(y0 * dh):int(y1 * dh), int(x0 * dw):int(x1 * dw)]
        self.b = min(w / W, h / H); k = 1.0
        if self.b > 1.5: k = 1.5 / self.b; img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); self.b = 1.5
        self.img, self.h, self.w = img, img.shape[0], img.shape[1]; self.d = cv2.resize(d, (self.w // 4, self.h // 4)); self.W, self.H = W, H
        gx, gy = np.meshgrid(np.arange(0, W, 2, np.float32) + .5, np.arange(0, H, 2, np.float32) + .5); self.gx, self.gy = gx - W / 2, gy - H / 2
    def frame(self, z, px, py, dolly, slide, rise=0.0, now=0.0, alive=0.0):
        """z zoom, px/py where the camera points (-1..1), dolly/slide/rise how far it has moved in, across and up."""
        W, H, b = self.W, self.H, self.b; room = lambda s, o: max(0, (s - o * b / z) / 2)
        cx, cy = self.w / 2 + px * room(self.w, W), self.h / 2 + py * room(self.h, H); ax, ay = self.gx * (b / z), self.gy * (b / z); sx, sy = cx + ax, cy + ay
        for _ in range(3):
            d = cv2.remap(self.d, (sx / 4).astype(np.float32), (sy / 4).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .45
            q = 1 / (1 + dolly * d); sx = cx + ax * q + slide * W * b * d; sy = cy + ay * q + rise * H * b * d
        if alive:                                     # a crowd is never still: each patch bobs in its own time
            if not hasattr(self, "_ph"): r = rng("crowd"); g = lambda: cv2.resize(r.uniform(-1, 1, (9, 16)).astype(np.float32), (self.gx.shape[1], self.gx.shape[0]), interpolation=cv2.INTER_CUBIC); self._ph = (g() * 6, g() * 6)
            sy = sy + alive * b * np.sin(now * 4.2 + self._ph[0]); sx = sx + alive * .6 * b * np.sin(now * 2.3 + self._ph[1])
        mx, my = (cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) for m in (sx, sy))
        return cv2.remap(self.img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

# camera moves: (zoom from,to) (across) (up) (dolly from,to) (slide from,to)
MOVES = {
    "in": dict(z=(1.05, 1.14), dolly=(-.08, .22), slide=(-.006, .010)), "in+": dict(z=(1.06, 1.30), dolly=(-.08, .34), slide=(.008, -.010)), "out": dict(z=(1.18, 1.05), dolly=(.26, -.08), slide=(.010, -.006)),
    "left": dict(z=(1.12, 1.12), x=(.7, -.7), slide=(.034, -.034)), "right": dict(z=(1.12, 1.12), x=(-.7, .7), slide=(-.034, .034)),
    "up": dict(z=(1.14, 1.12), y=(.8, -.8), rise=(.04, -.04)), "down": dict(z=(1.14, 1.12), y=(-.8, .8), rise=(-.04, .04)),
    "hold": dict(z=(1.06, 1.08), dolly=(0, .05)), "orbit": dict(z=(1.1, 1.14), x=(-.5, .5), slide=(.03, -.03), dolly=(0, .08)),
}

class Film:
    def __init__(self, folder, size=None, build=None):
        import importlib.util as iu
        self.dir = os.path.abspath(folder); s = iu.spec_from_file_location("film_spec", os.path.join(self.dir, "film.py")); m = iu.module_from_spec(s); s.loader.exec_module(m)
        self.spec = m.FILM; self.W, self.H = size or self.spec.get("size", (1920, 1080)); self.fps = self.spec.get("fps", 24); self.u = min(self.W, self.H) / 1080
        self.look, self.props = dict(step=0, glow=.8, edge=.5, dim=(22, 16, 56), strings=True, curtain=(GOLD, CORAL, PLUM, INK), pill=None, cap=CREAM, cap_now=GOLD), [__import__("props")]
        if self.spec.get("theme"): __import__(self.spec["theme"]).dress(self)
        self.tall = self.H > self.W; a = self.spec.get("art", "art"); self.art = [os.path.join(self.dir, q) for q in ([a] if isinstance(a, str) else a)]; self.build = build or os.path.join(self.dir, "build")
        self.words = json.load(open(os.path.join(self.dir, "words.json"))); self._w = ["".join(toks(w["w"])) for w in self.words]
        self.shots = [dict(s) for s in self.spec["shots"]]; self.end = self.spec["length"]; self.sets, self.cuts = {}, {}; at = 0
        for i, s in enumerate(self.shots):
            s["n"] = i; s["t0"] = self.cue(s["cue"], at) if isinstance(s["cue"], str) else float(s["cue"]); at = s["t0"] + .01
            s["items"] = [dict(x) for x in s.get("items", [])]
        if self.shots[0]["t0"] > .5: raise SystemExit("the first shot starts late")
        self.shots[0]["t0"] = 0.0
        for i, s in enumerate(self.shots):
            s["t1"] = self.shots[i + 1]["t0"] if i + 1 < len(self.shots) else self.end
            for x in s["items"]:
                say = lambda v, late=0: self.cue(v, s["t0"] - .05) - s["t0"] + late if isinstance(v, str) else v
                for k in ("path", "pins", "steps"):       # lists whose entries each begin with a moment
                    if k in x and x["k"] != "map": x[k] = [(say(q[0]), *q[1:]) for q in x[k]]
                if x.get("leave") and x["k"] == "jar": x["leave"] = (x["leave"][0], say(x["leave"][1]))
                for k in ("line", "hop", "small", "mid", "go", "jump", "wipe"):
                    if k in x: x[k] = say(x[k])
                for k in ("at", "out", "wrong_at", "right_at", "hot_at", "turn"):
                    if isinstance(x.get(k), str): x[k] = self.cue(x[k], s["t0"] - .05) - s["t0"] + (x.get("late", 0) if k == "at" else 0)
                if x.get("sync"):
                    w = x["w"]; i0 = next(j for j, q in enumerate(self.words) if q["t"] >= s["t0"] - .1); hit = []
                    for j in range(i0, len(self.words)):
                        if len(self._w[j]) == 1 and len(hit) < len(w) and self._w[j] == w[len(hit)].lower(): hit.append(self.words[j]["t"] - s["t0"])
                        if len(hit) == len(w): break
                    if len(hit) != len(w): raise SystemExit(f"shot {s['n']}: heard only {len(hit)} letters of {w}")
                    x["each"] = hit
    def cue(self, phrase, after=0.0):
        p = toks(phrase)
        for i in range(len(self._w) - len(p) + 1):
            if self.words[i]["t"] >= after - .05 and self._w[i:i + len(p)] == p: return self.words[i]["t"]
        raise SystemExit(f'the narrator never says "{phrase}" after {after:.1f}s')
    def set(self, n, crop=None):
        k = (n, crop)
        if k not in self.sets:
            if len(self.sets) > 6: self.sets.pop(next(iter(self.sets)))
            self.sets[k] = Set(self, n, crop)
        return self.sets[k]
    def cut(self, name, px):
        """A cut-out at the height it is used at, with its shadow, both kept."""
        n, _, part = name.partition("#"); px = max(8, int(round(px / 4) * 4)); k = (name, px)
        if k not in self.cuts:
            f = os.path.join(self.build, "cut", f"{n}.{part or 0}.png")
            if not os.path.exists(f):
                os.makedirs(os.path.dirname(f), exist_ok=True)
                for i, a in enumerate(cutout(find(self.art, "s-" + n))): a = self.look["clean"](a) if "clean" in self.look else a; t = f"{f}.{os.getpid()}.png"; cv2.imwrite(t, cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA)); os.replace(t, os.path.join(self.build, "cut", f"{n}.{i}.png"))
            a = cv2.cvtColor(cv2.imread(f, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32); w = max(4, int(a.shape[1] * px / a.shape[0])); a[..., :3] *= a[..., 3:] / 255
            a = cv2.resize(a, (w, px), interpolation=cv2.INTER_AREA if px < a.shape[0] else cv2.INTER_CUBIC).clip(0, 255); a[..., :3] = np.minimum(a[..., :3], a[..., 3:]); m = int(px * .12) + 8; s = np.zeros((px + 2 * m, w + 2 * m, 4), np.float32)
            s[m:m + px, m:m + w, 3] = a[..., 3] * .55; s[..., 3] = cv2.GaussianBlur(s[..., 3], (0, 0), max(2, px * .018)); s[..., 2] = s[..., 3] * .1
            im = lambda q: skia.Image.fromarray(q.astype(np.uint8).copy(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
            self.cuts[k] = (im(a), im(s), m, w, px)
        return self.cuts[k]

    # ---------------------------------------------------------------- one frame
    def shot_at(self, t):
        for s in reversed(self.shots):
            if t >= s["t0"] - 1e-6: return s
        return self.shots[0]
    def draw(self, t):
        s = self.shot_at(t); a = self.scene(s, t); turn = s.get("turn", "fade"); n = s["n"]; dt = t - s["t0"]
        if n and turn == "fade" and dt < .42: a = cv2.addWeighted(a, io(dt / .42), self.scene(self.shots[n - 1], t), 1 - io(dt / .42), 0)
        nxt = self.shots[n + 1] if n + 1 < len(self.shots) else None
        if n and turn == "curtain" and dt < .55: a = self.curtain(a, dt + .55)
        elif nxt and nxt.get("turn") == "curtain" and nxt["t0"] - t < .55: a = self.curtain(a, .55 - (nxt["t0"] - t))
        if t < .8 and not self.tall: a = (a * io(t / .8)).astype(np.uint8)
        if self.end - t < 1.0: a = (a * io((self.end - t) / 1.0)).astype(np.uint8)
        return a
    def curtain(self, a, x):
        """Sheets of coloured paper sweep across: how one act gives way to the next. x runs 0 to 1.1, covered at .55."""
        c = self.canvas(a); W, H = self.W, self.H
        for i, h in enumerate(self.look["curtain"]):
            p = (x - i * .055) / .55; q = ((x - .55) - (3 - i) * .055) / .5; L = W * (1.12 - 1.3 * io(p)) if x < .56 else -W * .2; R = W * 1.2 if x < .56 else W * (1.15 - 1.4 * io(q))
            if x >= .56: L, R = -W * .3, R
            if L > W * 1.1 or R < -W * .1: continue
            path = skia.Path(); n = 9; w = W * .035; path.moveTo(L, -10)
            for j in range(n): y0, y1 = H * j / n, H * (j + 1) / n; path.quadTo(L - w, (y0 + y1) / 2, L, y1 + 10 * (j == n - 1))
            path.lineTo(R, H + 10)
            for j in reversed(range(n)): y0, y1 = H * j / n, H * (j + 1) / n; path.quadTo(R + w, (y0 + y1) / 2, R, y0 - 10 * (j == 0))
            path.close(); c.drawPath(path, shade(.6, 26 * self.u)); c.drawPath(path, fill(h))
        return self.done(c)
    def canvas(self, a):
        if a.shape[2] == 3: a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
        self._a = np.ascontiguousarray(a).copy(); self._s = skia.Surface(self._a, colorType=skia.kRGBA_8888_ColorType); return self._s.getCanvas()
    def done(self, c): self._s.flushAndSubmit() if hasattr(self._s, "flushAndSubmit") else None; return self._a[..., :3].copy()

    def scene(self, s, t):
        T = max(.5, s["t1"] - s["t0"]); lt = t - s["t0"]; p = clamp(lt / T, -.1, 1.15); W, H = self.W, self.H
        mv = s.get("move", "in"); mv = dict(MOVES[mv]) if isinstance(mv, str) else dict(mv); k = s.get("amount", 1.0); e = p + .06 * math.sin(math.pi * clamp(p)) * 0
        g = lambda n, d=(0, 0): (lambda v: v[0] + (v[1] - v[0]) * e)(mv.get(n, d))
        z0 = g("z", (1.06, 1.06)) * s.get("zoom", 1.0); fx, fy = s.get("focus", (0, 0))
        a = self.set(s["set"], s.get("crop")).frame(max(1.03, z0), clamp(g("x") * k + fx, -1, 1), clamp(g("y") * k + fy, -1, 1), g("dolly") * k, g("slide") * k, g("rise") * k, now=t, alive=s.get("alive", 0) * self.u)
        # lamps breathe: bright paper blooms, and the bloom flickers a little
        sm = cv2.resize(a, (W // 6, H // 6), interpolation=cv2.INTER_AREA).astype(np.float32); warm = np.clip(sm - [172, 160, 120], 0, 255) * (sm[..., :1] > sm[..., 2:] + 12)
        fl = 1 + .16 * math.sin(t * 7.1 + s["n"]) * math.sin(t * 3.3) + .08 * math.sin(t * 13.7); calm = clamp(1.35 - float(sm.mean()) / 105, .12, 1); gl = cv2.resize(cv2.GaussianBlur(warm, (0, 0), 7) * (s.get("glow", self.look["glow"]) * calm * fl), (W, H)); a = cv2.add(a, gl.clip(0, 255).astype(np.uint8))
        d = s.get("dim", 0)
        if d: d *= io(lt / .8 + .3) if s["n"] else 1; a = cv2.addWeighted(a, 1 - d, np.full_like(a, self.look["dim"]), d, 0)
        c = self.canvas(a); self.k = s; cam = (z0 / (mv.get("z", (1, 1))[0] * s.get("zoom", 1.0)), g("x") * k)
        if self.look["step"]: k = self.look["step"]; lt, t = math.floor(lt * k + 1e-6) / k, math.floor(t * k + 1e-6) / k     # stop-motion: the camera glides, the clay is moved by hand
        for i, x in enumerate(s["items"]):
            if lt < x.get("at", 0) - .02 and x["k"] not in ("letters", "row"): continue
            if x.get("out") is not None and lt > x["out"] + .6: continue
            c.save(); self.item(x["k"])(c, x, lt - x.get("at", 0), T - x.get("at", 0), (s["n"], i), cam, t); c.restore()
        v = skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H / 2), math.hypot(W, H) * .56, [skia.Color(10, 6, 34, 0), skia.Color(10, 6, 34, 0), skia.Color(10, 6, 34, int(255 * s.get("edge", self.look["edge"])))], [0, .55, 1])); c.drawRect(skia.Rect(0, 0, W, H), v)
        return self.done(c)

    def item(self, k):
        if hasattr(self, "d_" + k): return getattr(self, "d_" + k)
        import functools; return functools.partial(getattr(next(m for m in self.props if hasattr(m, "d_" + k)), "d_" + k), self)

    # ---------------------------------------------------------------- things on the stage
    def gone(self, x, t): o = x.get("out"); return 0 if o is None else clamp((t + x.get("at", 0) - o) / .5)
    def d_cut(self, c, x, t, T, key, cam, now):
        """A paper puppet or prop. enter: pop (a pop-up book figure standing up), walk (hops in), drop (on a string), fly, none."""
        W, H, u = self.W, self.H, self.u; px = x.get("h", .5) * H; im, sh, m, w, h = self.cut(x["img"], px); X, Y = x.get("x", .5) * W, x.get("y", .95) * H; r = rng("cut", *key); ph = r.uniform(0, 6.28); en = x.get("enter", "pop"); g = self.gone(x, t)
        near = x.get("near", .5); s = cam[0] ** (1 + near); X = W / 2 + (X - W / 2) * s - cam[1] * W * .016 * near; Y = H * .6 + (Y - H * .6) * s; rot = x.get("rot", 0) + x.get("sway", .7) * math.sin(now * 1.5 + ph); sx = sy = 1.0; dy = dx = 0; al = 1.0
        if x.get("to"):
            q = io(clamp(t / x.get("over", T))); X += (x["to"][0] - x.get("x", .5)) * W * q; Y += (x["to"][1] - x.get("y", .95)) * H * q
        if en == "pop": q = clamp(t / .55); sy = max(.02, back(q, 2.4)); al = clamp(t / .08); rot += 5 * (1 - q) * math.sin(q * 9)
        elif en == "walk":
            d = x.get("over", 1.6); q = clamp(t / d); f = -1 if x.get("side", "left") == "left" else 1; dx = f * (1 - (1 - (1 - q) ** 1.6)) * W * x.get("from", .45); st = q * d * 3.1
            if q < 1: dy = -abs(math.sin(st * math.pi / 1)) * .028 * h; rot += 4.5 * math.sin(st * math.pi)
        elif en == "drop": q = clamp(t / .9); dy = -(1 - back(q, 1.2)) * (Y + h * .2); rot += 9 * math.exp(-1.5 * t) * math.sin(3.6 * t + ph)
        elif en == "fly": q = t; dx = W * .1 * math.sin(q * .9 + ph) ; dy = H * .04 * math.sin(q * 2.3); rot += 6 * math.cos(q * .9 + ph)
        elif en == "fade": al = io(t / .6)
        if x.get("hop"): dy -= abs(math.sin((now + ph) * x["hop"] * math.pi)) * .035 * h
        if g:
            if x.get("exit") == "fall": sy *= max(.02, 1 - g ** 2); al *= 1 - g ** 6
            elif x.get("exit") == "up": dy -= g ** 2 * H * 1.1
            elif x.get("exit") == "walk": dx += (1 if x.get("side") == "right" else -1) * g * W * .5
            else: al *= 1 - g
        if self.look["step"]: j = rng("jog", *key, int(now * self.look["step"] + .5)); rot += j.uniform(-.4, .4); X += j.uniform(-1.3, 1.3) * u; Y += j.uniform(-1, 1) * u
        hang = (x.get("hang") or en == "drop") and self.look["strings"]; c.translate(X + dx, Y + dy)
        if hang: c.translate(0, -h); c.rotate(rot); c.drawLine(0, -H * 1.5, 0, h * .03, line(CREAM, 2.2 * u, .75 * al)); c.translate(0, h)
        else:
            if x.get("floor", True): c.save(); c.scale(1, .16); c.drawCircle(0, 0, w * .46, shade(.5 * al, w * .09)); c.restore()
            c.rotate(rot)
        c.scale((-1 if x.get("flip") else 1) * sx, sy); P = skia.Paint(AntiAlias=True); P.setAlphaf(clamp(al)); so = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        dark = int(255 * clamp(x.get("dark", 0) * (io(t / 1.2) if x.get("fade_dark") else 1)))
        if dark: P.setColorFilter(skia.ColorFilters.Blend(skia.Color(24, 18, 58, dark), skia.BlendMode.kSrcATop))
        c.drawImage(sh, -w / 2 - m + h * .025 * (-1 if x.get("flip") else 1), -h - m + h * .03, so, P); c.drawImage(im, -w / 2, -h, so, P)
    def d_row(self, c, x, t, T, key, cam, now):
        """Several puppets in a line. `leave` says when each sits down."""
        im = x["imgs"]; n = len(im)
        for i, q in enumerate(im):
            y = dict(k="cut", img=q, h=x.get("h", .4), x=x.get("x0", .15) + (x.get("x1", .85) - x.get("x0", .15)) * (i / max(1, n - 1)), y=x.get("y", .9), at=0, enter=x.get("enter", "pop"), sway=1.0)
            lv = x.get("leave", {}).get(i); tt = t - i * x.get("gap", .07)
            if tt < 0: continue
            if lv is not None:
                if t > lv + .6: continue
                y["out"], y["exit"] = lv - i * x.get("gap", .07), "fall"
            c.save(); self.d_cut(c, y, tt, T, key + (i,), cam, now); c.restore()
    def glyphs(self, w, f): p = f.getPath; W = f.getWidths(f.textToGlyphs(w)); return [((q := f.getPath(g)) and skia.Simplify(q) or q, a) for g, a in zip(f.textToGlyphs(w), W)]      # one outline a letter: the font draws some in overlapping parts
    def letter(self, c, path, px, face, backing, a=1.0):
        """One letter cut from two sheets of paper: a shadow, the sheet behind, the sheet in front, a lit edge."""
        c.save(); c.translate(px * .045, px * .075); c.drawPath(path, shade(.55 * a, px * .055)); c.restore()
        if backing:
            q = fill(backing, a); q.setStyle(skia.Paint.kStrokeAndFill_Style); q.setStrokeWidth(px * .085); q.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(path, q)
            c.save(); c.translate(px * .010, px * .018); c.drawPath(path, shade(.45 * a, px * .014)); c.restore()
        c.drawPath(path, fill(face, a)); c.save(); c.clipPath(path, True); c.translate(px * .006, px * .009); c.drawPath(path, line("#ffffff", px * .012, .30 * a)); c.restore()
    def d_letters(self, c, x, t, T, key, cam, now):
        """A word lowered letter by letter on strings. each: when each letter lands. wrong=(index, letter): it lands, its string snaps, it falls. hot=(6, 7), hot_at="T I": those letters turn gold when the words are said."""
        W, H, u = self.W, self.H, self.u; w = x["w"]; px = x.get("px", .2) * H; f = font("fraunces-800", px); gs = self.glyphs(w, f); gap = px * .07; tot = sum(a for _, a in gs) + gap * (len(w) - 1); mx = W * .9
        if tot > mx: px *= mx / tot; f = font("fraunces-800", px); gs = self.glyphs(w, f); gap = px * .07; tot = sum(a for _, a in gs) + gap * (len(w) - 1)
        X = x.get("x", .5) * W - tot / 2; Y = x.get("y", .5) * H; each = x.get("each"); g = self.gone(x, t); t += x.get("at", 0) if each else 0
        for i, (path, adv) in enumerate(gs):
            t0 = each[i] if each else i * x.get("gap", .09); face, bk = x.get("face", CREAM), x.get("back", PLUM); r = rng("L", *key, i); self.hang(c, path, adv, px, X + adv / 2, Y, t - t0, r.uniform(-1, 1), x.get("gold") and t > x["gold"] and GOLD or i in x.get("hot", ()) and t + (0 if each else x.get("at", 0)) > x["hot_at"] and GOLD or face, bk, now, g, i, wrong=x.get("wrong"), w=w, x=x, tt=t if each else t + x.get("at", 0), fall=x.get("exit") == "fall" and x.get("out") is not None and (t if each else t + x.get("at", 0)) - x["out"] - i * .06); X += adv + gap
    def hang(self, c, path, adv, px, X, Y, t, seed, face, bk, now, g, i, wrong=None, w="", x=None, tt=0, _sub=False, fall=None):
        if t < -.42: return
        L = Y + px * 1.2; idle = min(1.1, math.degrees(.010 * px / L) / (.8 * (px / 260) ** .3)) if self.tall else 1.1    # long strings, small letters: a word must still read as one word
        H, u = self.H, self.u; q = clamp((t + .42) / .5); dy = -(1 - back(q, 1.1)) * (Y + px); sw = 7 * idle / 1.1 * seed * math.exp(-1.6 * max(0, t)) * math.cos(5.2 * max(0, t)) + idle * math.sin(now * 1.25 + seed * 3); pull = -g ** 2 * H * 1.2
        if wrong and i == wrong[0] and not _sub:
            wa, ra = x["wrong_at"], x.get("right_at")
            ff = font("fraunces-800", px); p2, a2 = self.glyphs(wrong[1], ff)[0]
            if tt > wa - .5:
                k = tt - x.get("snap", wa + 1.5)
                if k < 0: self.hang(c, p2, a2, px, X, Y, tt - wa, .9, CORAL if tt > wa + .35 else face, bk, now, 0, i, _sub=True)
                elif k < 1.6: c.save(); c.translate(X + 40 * u * k, Y + px * .2 + .5 * 2300 * u * k * k); c.rotate(160 * k); c.translate(-a2 / 2, px * .15); self.letter(c, p2, px, CORAL, bk); c.restore(); c.drawLine(X, -5, X + 26 * u * math.sin(k * 11) * math.exp(-2 * k), (Y - px * .75) * (1 - .55 * clamp(k)), line(CREAM, 2.2 * u, .75 * (1 - clamp(k / 1.5))))
            if ra is not None: self.hang(c, path, adv, px, X, Y, tt - ra, seed, GOLD, bk, now, g, i, _sub=True)
            return
        if fall is not None and fall is not False and fall > 0:       # its string snaps
            k = fall; c.drawLine(X, -5, X + 26 * u * math.sin(k * 11) * math.exp(-2 * k), (Y - px * .75) * (1 - .6 * clamp(k)), line(CREAM, 2.2 * u, .75 * (1 - clamp(k / 1.2))))
            c.save(); c.translate(X + 60 * u * k * seed, Y + 2600 * u * k * k); c.rotate(120 * k * seed); c.translate(-adv / 2, 0); self.letter(c, path, px, face, bk); c.restore(); return
        c.save(); c.translate(X, Y + dy + pull - L); c.rotate(sw * (px / 260) ** .3 * .8); c.drawLine(0, -H, 0, L - px * .70, line(CREAM, 2.2 * u, .75)); c.translate(-adv / 2, L); self.letter(c, path, px, face, bk); c.restore()
    def d_morph(self, c, x, t, T, key, cam, now):
        """One spelling turns into another: a letter with nowhere to go drops off its string, the rest slide or swap."""
        H, px, u = self.H, x.get("px", .2) * self.H, self.u; f = font("fraunces-800", px); a, b = x["w"], x["to"]; ga = self.glyphs(a, f); gap = px * .07; adv = {ch: g for ch, g in zip(a, ga)}
        def spots(w): W = [adv[ch][1] for ch in w]; X = x.get("x", .5) * self.W - (sum(W) + gap * (len(w) - 1)) / 2; o = []; [o.append(X + sum(W[:i]) + gap * i + W[i] / 2) for i in range(len(w))]; return o
        A, B = spots(a), spots(b); left = list(range(len(b))); to = []
        for i, ch in enumerate(a):
            j = next((j for j in left if b[j] == ch and (ch != "R" or True)), None); to.append(j); left.remove(j) if j is not None else None
        tt, go = t + x.get("at", 0), x["turn"]; q = io((tt - go) / .7); g = self.gone(x, t)
        for i, (path, ad) in enumerate(ga):
            r = rng("M", *key, i).uniform(-1, 1); j = to[i]; X = A[i] if j is None else A[i] + (B[j] - A[i]) * q; moved = j is not None and abs(j - i) == 1 and a[i + 1 if j > i else i - 1:][:1] != "" and sorted(a) == sorted(b) and j != i
            self.hang(c, path, ad, px, X, x["y"] * H - (math.sin(math.pi * q) * px * (.55 if j is not None and j < i else -.35) if moved else 0), t - i * .08, r, (GOLD if moved and q > .5 else CORAL if j is None and tt > go - .1 else x.get("face", CREAM)), x.get("back", PLUM), now, g, i, fall=(tt - go) if j is None else None)
    def d_title(self, c, x, t, T, key, cam, now):
        """Big paper words: each letter pops up in turn. Lines split on |."""
        W, H = self.W, self.H; ls = x["t"].split("|"); px0 = x.get("px", .13) * H; Y = x.get("y", .5) * H - (len(ls) - 1) * px0 * .56; n = 0; g = self.gone(x, t)
        for l in ls:
            px = px0; f = font("fraunces-800", px); gs = self.glyphs(l, f); tot = sum(a for _, a in gs)
            if tot > W * x.get("wide", .88): px *= W * x.get("wide", .88) / tot; f = font("fraunces-800", px); gs = self.glyphs(l, f); tot = sum(a for _, a in gs)
            al = x.get("align", "mid"); X = x.get("x", .5) * W - (tot / 2 if al == "mid" else tot if al == "right" else 0)
            for ch, (path, adv) in zip(l, gs):
                q = clamp((t - n * x.get("gap", .028)) / .42)
                if q > 0 and ch != " ": c.save(); c.translate(X + adv / 2, Y + px * .34 - (1 - out3(q)) * -px * .25); c.scale(1, max(.02, back(q, 2.6))); c.rotate((1 - q) * 14 * (1 if n % 2 else -1)); c.translate(-adv / 2, 0); self.letter(c, path, px, x.get("face", CREAM), x.get("back", PLUM), clamp(q * 5) * (1 - g)); c.restore()
                X += adv; n += 1
            Y += px0 * 1.12
    def d_tag(self, c, x, t, T, key, cam, now):
        """A strip of paper with a few words on it that unrolls: places, dates, names, credits."""
        W, H, u = self.W, self.H, self.u; px = x.get("px", .042) * min(H, W * 1.0 if self.tall else H); f = font(x.get("font", "hanken-700"), px); s = x["t"]; w = f.measureText(s); pad = px * .75; q = io(t / .5) * (1 - self.gone(x, t)); al = x.get("align", "mid"); hh = px * 1.85
        if q <= .01: return
        X = x.get("x", .5) * W - {"mid": (w + 2 * pad) / 2, "left": 0, "right": w + 2 * pad}[al]; Y = x.get("y", .85) * H; ww = (w + 2 * pad); c.translate(X, Y); c.rotate(x.get("rot", -.6)); vis = ww * q; r = rng("tag", s); p = skia.Path(); p.moveTo(0, 0); p.lineTo(vis, r.uniform(-1, 1) * 2 * u); p.lineTo(vis - px * .28, hh / 2); p.lineTo(vis, hh); p.lineTo(0, hh); p.lineTo(px * .28 if x.get("notch", True) else 0, hh / 2); p.close()
        c.save(); c.translate(5 * u, 9 * u); c.drawPath(p, shade(.5, 10 * u)); c.restore(); c.drawPath(p, fill(x.get("face", CREAM))); c.clipPath(p, True); c.drawString(s, pad, hh / 2 + px * .34, f, skia.Paint(AntiAlias=True, Color=col(x.get("ink", INK))))
    def d_count(self, c, x, t, T, key, cam, now):
        d = x.get("over", 1.6); q = out3(t / d); v = x.get("from", 0) + (x["to"] - x.get("from", 0)) * q; v = int(round(v)) if q < 1 else x["to"]; s = x.get("pre", "") + f"{v:,}" + x.get("post", ""); y = dict(x, t=s); px = x.get("px", .24) * self.H; f = font("fraunces-800", px); full = x.get("pre", "") + f"{x['to']:,}" + x.get("post", ""); mw = f.measureText(full)
        if mw > self.W * .88: px *= self.W * .88 / mw; f = font("fraunces-800", px)
        gs = self.glyphs(s, f); tot = sum(a for _, a in gs); X = x.get("x", .5) * self.W - tot / 2; Y = x.get("y", .5) * self.H + px * .34; b = 1 + .05 * math.exp(-6 * max(0, t - d)) * (t > d); a = clamp(t / .15) * (1 - self.gone(x, t)); c.translate(x.get("x", .5) * self.W, Y); c.scale(b, b); c.translate(-x.get("x", .5) * self.W, -Y)
        for p, adv in gs: c.save(); c.translate(X, Y); self.letter(c, p, px, x.get("face", GOLD), x.get("back", INK), a); c.restore(); X += adv
    def d_photo(self, c, x, t, T, key, cam, now):
        """A real archive photograph, unaltered, on a paper mount: the camera drifts, the picture is never changed."""
        W, H, u = self.W, self.H, self.u; k = ("photo", x["src"])
        if k not in self.cuts:
            a = cv2.cvtColor(cv2.imread(os.path.join(self.dir, "photos", x["src"])), cv2.COLOR_BGR2RGB); q = min(1, 2200 / max(a.shape[:2])); a = cv2.resize(a, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); self.cuts[k] = skia.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(), skia.kRGBA_8888_ColorType)
        im = self.cuts[k]; l, tp, r_, b = x.get("crop", (0, 0, 1, 1)); iw, ih = im.width(), im.height(); src = skia.Rect(l * iw, tp * ih, r_ * iw, b * ih); ar = src.width() / src.height(); w = x.get("w", .6) * W; h = w / ar
        if h > H * x.get("maxh", .78): h = H * x.get("maxh", .78); w = h * ar
        q = clamp(t / .7); g = self.gone(x, t); c.translate(x.get("x", .5) * W, x.get("y", .47) * H - (1 - back(q, 1.1)) * H * 1.0 - g ** 2 * H * 1.2); c.rotate(x.get("rot", -1.4) + 4 * (1 - q) + .35 * math.sin(now * .9)); s = 1 + .035 * clamp(t / T); c.scale(s, s); m = 20 * u; R = skia.Rect(-w / 2 - m, -h / 2 - m, w / 2 + m, h / 2 + m)
        c.save(); c.translate(12 * u, 20 * u); c.drawRect(R, shade(.6, 24 * u)); c.restore(); c.drawRect(R, fill(CREAM)); c.drawImageRect(im, src, skia.Rect(-w / 2, -h / 2, w / 2, h / 2), skia.SamplingOptions(skia.CubicResampler.Mitchell())); c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), line(INK, 1.4 * u, .35))
        if self.look["strings"]: [c.drawLine(sx * w * .36, -h / 2 - m, sx * w * .36, -H * 1.6, line(CREAM, 2.2 * u, .75)) for sx in (-1, 1)]
        else: [(c.drawCircle(sx * w * .42 + 4 * u, -h / 2 - m * .2 + 7 * u, 19 * u, shade(.35, 6 * u)), c.drawCircle(sx * w * .42, -h / 2 - m * .2, 19 * u, fill(self.look["curtain"][2])), c.drawCircle(sx * w * .42 - 6 * u, -h / 2 - m * .2 - 6 * u, 5 * u, fill("#ffffff", .5))) for sx in (-1, 1)]
    def d_bits(self, c, x, t, T, key, cam, now):
        """Small things in the air: dust, snow, confetti, sheets (blank newspaper), coins, petals, sparks."""
        W, H, u = self.W, self.H, self.u; kind = x.get("of", "dust"); n = x.get("n", {"dust": 46, "snow": 110, "confetti": 120, "sheets": 16, "petals": 26, "sparks": 40, "steam": 14}.get(kind, 40)); g = 1 - self.gone(x, t); f = clamp(t / .6) * g; pal = x.get("colors", [GOLD, CORAL, CREAM, PLUM, "#7d6bd6"])
        for i in range(n):
            r = rng("bit", kind, *key, i); a, b, z, v, o = r.uniform(0, 1), r.uniform(0, 1), r.uniform(.35, 1), r.uniform(.6, 1.4), r.uniform(0, 6.28)
            if kind == "dust": X = (a + .012 * now * v + .01 * math.sin(now * .7 + o)) % 1; Y = (b - .010 * now * v) % 1; c.drawCircle(X * W, Y * H, (1.2 + 2.6 * z) * u, skia.Paint(AntiAlias=True, Color=skia.Color(255, 226, 160, int(130 * f * (.45 + .55 * math.sin(now * 1.3 * v + o) ** 2))), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.4 * u))); continue
            if kind == "steam": q = ((now * .22 * v + a) % 1); X = x["x"] * W + (q * .22 * W) * v + 14 * u * math.sin(q * 7 + o); Y = x["y"] * H - q * .2 * H; c.drawCircle(X, Y, (12 + 60 * q) * u * z, skia.Paint(AntiAlias=True, Color=skia.Color(255, 246, 226, int(105 * f * math.sin(math.pi * q))), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9 * u))); continue
            if kind == "sparks": q = t * v; X = x.get("x", .5) * W + math.cos(o) * 520 * u * z * out3(q / 1.2); Y = x.get("y", .5) * H + math.sin(o) * 420 * u * z * out3(q / 1.2) + 140 * u * q * q; al = clamp(1.4 - q); s = (6 + 9 * z) * u
            elif kind == "snow": X = (a + .03 * math.sin(now * .8 * v + o)) % 1 * W; Y = ((b + .055 * now * v * z) % 1.08 - .04) * H; al = .9; s = (3 + 7 * z) * u
            else: sp = {"confetti": .16, "sheets": .10, "petals": .07}.get(kind, .1); q = b + sp * now * v; X = (a + .05 * math.sin(now * 1.1 * v + o) + (.05 * now * v if kind == "sheets" else 0)) % 1.1 * W - .05 * W; Y = (q % 1.15 - .08) * H; al = 1; s = {"confetti": 7 + 9 * z, "sheets": 34 + 62 * z, "petals": 9 + 12 * z}.get(kind, 10) * u
            c.save(); c.translate(X, Y); c.rotate(math.degrees(now * v + o)); c.scale(1, .25 + .75 * abs(math.cos(now * 2.1 * v + o)))
            if kind == "snow": c.drawCircle(0, 0, s, skia.Paint(AntiAlias=True, Color=skia.Color(255, 250, 238, int(225 * f * al))))
            elif kind == "sheets": R = skia.Rect(-s, -s * .7, s, s * .7); c.save(); c.translate(5 * u, 8 * u); c.drawRect(R, shade(.4 * f, 7 * u)); c.restore(); c.drawRect(R, fill(CREAM, f)); c.drawLine(0, -s * .7, 0, s * .7, line(INK, 1.2 * u, .22 * f))
            elif kind == "petals": c.drawOval(skia.Rect(-s, -s * .55, s, s * .55), fill(pal[i % len(pal)], f * al))
            else: c.drawRect(skia.Rect(-s, -s * .55, s, s * .55), fill(pal[i % len(pal)], f * al))
            c.restore()
    def d_coins(self, c, x, t, T, key, cam, now):
        W, H = self.W, self.H; n = x.get("n", 60)
        for i in range(n):
            r = rng("coin", *key, i); t0 = i * x.get("gap", .045); q = t - t0
            if q < 0: continue
            hgt = x.get("h", .085); row = int((i / n) ** .75 * 6); X = x.get("x", .5) + r.normal(0, .105 * (1 - row * .13)); Y1 = x.get("y", .95) - row * hgt * .33 - r.uniform(0, .01); fall = .55 * 2.6 * q * q; Y = min(Y1, -.1 + fall); im, sh, m, w, h = self.cut("coin", hgt * H); land = Y >= Y1; c.save(); c.translate(X * W, Y * H); c.scale(1, .42 if land else max(.12, abs(math.cos(q * 9 + i)))); c.rotate(r.uniform(0, 360)); so = skia.SamplingOptions(skia.FilterMode.kLinear); c.drawImage(sh, -w / 2 - m, -h / 2 - m + h * .1, so); c.drawImage(im, -w / 2, -h / 2, so); c.restore()
    def d_beam(self, c, x, t, T, key, cam, now):
        """A shaft of warm light from above, swinging a little, with the rest of the stage falling dark."""
        W, H = self.W, self.H; q = io(t / x.get("over", .9)) * (1 - self.gone(x, t)); X, Y = (x.get("x", .5) + .004 * math.sin(now * .8)) * W, x.get("y", .92) * H; r = x.get("r", .17) * H * 1.7
        if x.get("dark", .55): c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial((X, Y - H * .3), H * .95, [skia.Color(14, 9, 42, 0), skia.Color(14, 9, 42, int(255 * x.get("dark", .55) * q))], [.28, 1])))
        p = skia.Path(); tx = x.get("fx", .5) * W; p.moveTo(tx - 16, -30); p.lineTo(tx + 16, -30); p.lineTo(X + r, Y); p.lineTo(X - r, Y); p.close(); c.drawPath(p, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18 * self.u), Shader=skia.GradientShader.MakeLinear([(tx, 0), (X, Y)], [skia.Color(255, 214, 130, int(120 * q)), skia.Color(255, 205, 120, int(46 * q))])))
        c.save(); c.translate(X, Y); c.scale(1, .2); c.drawCircle(0, 0, r, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, Color=skia.Color(255, 208, 120, int(105 * q)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20))); c.restore()
    def d_wash(self, c, x, t, T, key, cam, now): c.drawRect(skia.Rect(0, 0, self.W, self.H), skia.Paint(Color=col(x["color"], x.get("a", .6) * io(t / x.get("over", .8)) * (1 - self.gone(x, t))), BlendMode=getattr(skia.BlendMode, "k" + x.get("mode", "SrcOver"))))
    def d_ghost(self, c, x, t, T, key, cam, now):
        """Where the medal should be: only its outline."""
        W, H, u = self.W, self.H, self.u; r = x.get("r", .16) * H; X, Y = x.get("x", .5) * W, x.get("y", .5) * H; q = io(t / 1.6); p = line(GOLD, 5 * u, .9 * q); p.setPathEffect(skia.DashPathEffect.Make([22 * u, 15 * u], now * 9 * u)); c.translate(X, -40); c.rotate(1.6 * math.sin(now * 1.1)); c.translate(-X, 40); c.drawCircle(X, Y, r, p); c.drawCircle(X, Y, r * .74, p)
        for s in (-1, 1): c.drawLine(X + s * r * .16, Y - r, X + s * r * .5, -60, p)
    def d_map(self, c, x, t, T, key, cam, now):
        """The United States in cut paper. pins=[(name, lon, lat, when)]; lit: that many children's lights."""
        W, H, u = self.W, self.H, self.u; s = (W * .80) / 975; ox, oy = W * .10, H * .5 - 305 * s + x.get("dy", 0) * H
        if not hasattr(self, "_usa"):
            d = json.load(open(os.path.join(HERE, "usa.json"))); self._usa = [self.poly(r) for r in d["states"]]; self._land = skia.Path()
            for r in d["nation"]: self._land.addPath(self.poly(r))
        q = back(clamp(t / .8), 1.2); c.save(); c.translate(ox, oy); c.translate(487 * s, 305 * s); c.scale(s * (.9 + .1 * q), s * (.9 + .1 * q)); c.translate(-487, -305)
        for i, (dx, h) in enumerate(((9, INK), (5, PLUM), (0, x.get("face", CREAM)))): c.save(); c.translate(dx * .8, dx * 1.3); c.drawPath(self._land, shade(.5 if i == 0 else .25, 7)); c.drawPath(self._land, fill(h, clamp(t / .4))); c.restore()
        for p in self._usa: c.drawPath(p, line(PLUM, .9, .35 * clamp(t / .6)))
        r = rng("lights")
        for i in range(x.get("lights", 0)):
            a, b, w0 = r.uniform(20, 955), r.uniform(20, 590), r.uniform(0, x.get("over", 3))
            if t > w0 and self._land.contains(a, b): z = back(clamp((t - w0) / .4), 3) * (1 + .22 * math.sin(now * 3 + i)); c.drawCircle(a, b, 8.5 * z, skia.Paint(AntiAlias=True, Color=skia.Color(255, 190, 70, 80), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3.2))); c.drawCircle(a, b, 2.7 * z, skia.Paint(AntiAlias=True, Color=skia.Color(255, 224, 140)))
        c.restore()
        for name, px, py, w0 in x.get("pins", []):
            if t < w0: continue
            k = back(clamp((t - w0) / .45), 2.5); X, Y = ox + px * s, oy + py * s; c.drawCircle(X, Y, 34 * u * (1 + .5 * ((now * .8) % 1)), skia.Paint(AntiAlias=True, Color=skia.Color(232, 103, 74, int(120 * (1 - (now * .8) % 1))))); c.save(); c.translate(X, Y); c.scale(k, k); c.drawCircle(3 * u, 6 * u, 17 * u, shade(.5, 6 * u)); c.drawCircle(0, 0, 17 * u, fill(CORAL)); c.drawCircle(0, 0, 7 * u, fill(CREAM)); c.restore()
            if name: c.save(); self.d_tag(c, dict(t=name, x=X / W + .022, y=(Y - 34 * u) / H, align="left", px=.036), t - w0, T, key, cam, now); c.restore()
    def poly(self, r):
        p = skia.Path(); p.moveTo(*r[0]); [p.lineTo(*q) for q in r[1:]]; p.close(); return p
    def d_logo(self, c, x, t, T, key, cam, now):
        f = font("fraunces-800", x.get("px", .15) * self.H); y = dict(x, t=x["t"], gap=.03); self.d_title(c, y, t, T, key, cam, now)

if __name__ == "__main__":     # stage.py FOLDER t1,t2,... OUT.png  draws stills on one sheet
    f = Film(sys.argv[1]); ts = [float(x) for x in sys.argv[2].split(",")]; w = 960; ims = [cv2.resize(f.draw(t), (w, int(w * f.H / f.W)), interpolation=cv2.INTER_AREA) for t in ts]; n = 2 if len(ims) > 1 else 1
    while len(ims) % n: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(sys.argv[3], cv2.cvtColor(np.vstack([np.hstack(ims[i:i + n]) for i in range(0, len(ims), n)]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
