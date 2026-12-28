"""Words on the picture for people watching with the sound off: a few at a time, the spoken one in gold.
A film asks for them with FILM["captions"] = {"y": .775}. A shot that already shows its words says quiet=True."""
import skia
import stage
def chunks(words, most=20):
    out, cur = [], []
    for w in words:
        if cur and (len(" ".join(x["w"] for x in cur + [w])) > most or cur[-1]["w"].rstrip("”’\"")[-1] in ".,?!;:—"): out.append(cur); cur = []
        cur.append(w)
    return out + ([cur] if cur else [])
def draw(f, a, t, spec):
    if not hasattr(f, "_caps"): f._caps = chunks(f.words)
    s = f.shot_at(t)
    if s.get("quiet"): return a
    i = next((i for i in reversed(range(len(f._caps))) if f._caps[i][0]["t"] - .06 <= t), None)
    if i is None: return a
    line = f._caps[i]; end = min(f._caps[i + 1][0]["t"] - .06 if i + 1 < len(f._caps) else 1e9, line[-1]["t"] + 1.1)
    if t > end or line[0]["t"] < s["t0"] - .12: return a
    c = f.canvas(a); W, H = f.W, f.H; px = spec.get("px", .078) * W; ws = [w["w"].strip("—").rstrip(".,;:") for w in line]; ws = [w for w in ws if w]
    font = stage.font("hanken-700", px); sp = font.measureText(" ") * 1.15; tot = sum(font.measureText(w) for w in ws) + sp * (len(ws) - 1)
    if tot > W * .86: px *= W * .86 / tot; font = stage.font("hanken-700", px); sp = font.measureText(" ") * 1.15; tot = sum(font.measureText(w) for w in ws) + sp * (len(ws) - 1)
    x, y = W / 2 - tot / 2, spec.get("y", .775) * H; now = max((k for k, w in enumerate(line) if w["t"] - .05 <= t), default=0); q = stage.out3(stage.clamp((t - line[0]["t"] + .06) / .16)); c.translate(W / 2, y); c.scale(.92 + .08 * q, .92 + .08 * q); c.translate(-W / 2, -y)
    r = skia.RRect.MakeRectXY(skia.Rect(x - px * .5, y - px * 1.02, x + tot + px * .5, y + px * .42), px * .28, px * .28)
    if f.look["pill"]: import clay; im, m = clay.slab(tot + px, px * 1.44, f.look["pill"]); c.drawImage(im, x - px * .5 - m, y - px * 1.02 - m)
    else: c.drawRRect(r, stage.shade(.5, px * .22)); c.drawRRect(r, skia.Paint(AntiAlias=True, Color=skia.Color(30, 24, 72, 235)))
    for k, w in enumerate(ws): c.drawString(w, x, y, font, skia.Paint(AntiAlias=True, Color=stage.col(f.look["cap_now"] if k == now else f.look["cap"]))); x += font.measureText(w) + sp
    return f.done(c)
