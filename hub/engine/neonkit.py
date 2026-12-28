"""Short names for Neon films: the same words as kit.py, in the Neon look."""
from kit import cut as _cut, prop
from neon import MAG, CYA, YEL, NAVY, VIO, WHITE, INK, ORA
cut = lambda img, x=.5, y=.76, h=.44, **k: _cut(img, x, y, h, **dict(dict(enter="slam", floor=False), **k))
tag = lambda t, x=.5, y=.6, **k: dict(dict(k="tag", t=t, x=x, y=y, px=.06), **k)
title = lambda t, x=.5, y=.22, **k: dict(dict(k="title", t=t, x=x, y=y, px=.075, face=YEL), **k)
burst = lambda x=.5, y=.5, r=.62, **k: prop("burst", x=x, y=y, r=r, **k)
rush = lambda x=.5, y=.45, **k: prop("rush", x=x, y=y, **k)
flash = lambda img, x=.5, y=.76, h=.44, hue=YEL, **k: prop("flash", img=img, x=x, y=y, h=h, hue=hue, **k)
panels = lambda *steps: prop("panels", steps=list(steps), imgs=[q["img"] for _, q in steps])
call = lambda t, x, y, tx, ty, **k: dict(tag(t, x, y, **k), k="call", tx=tx, ty=ty)
heap = lambda img, total, each, **k: prop("heap", img=img, total=total, each=each, **k)
bounce = lambda *what, **k: prop("bounce", what=list(what), imgs=[w[0] for w in what if len(w[0]) > 1], **k)
hours = lambda n, **k: prop("hours", n=n, **k)
twirl = lambda img, x=.5, y=.76, h=.46, **k: prop("twirl", img=img, x=x, y=y, h=h, **k)
drop = lambda w, **k: dict(dict(k="letters", w=w, face=YEL), **k)
board = lambda *steps, **k: prop("board", steps=list(steps), **k)
braille = lambda *cells, **k: prop("braille", steps=list(cells), **k)
mill = lambda x=.5, y=.78, h=.52, **k: prop("mill", x=x, y=y, h=h, imgs=["wtower", "wblades", "bulb"], **k)
lit = lambda *steps, **k: prop("lit", steps=list(steps), imgs=["bulb"], **k)
dig = lambda img, x=.5, y=.5, h=.2, **k: prop("dig", img=img, x=x, y=y, h=h, **k)
scale = lambda *things, **k: prop("scale", steps=list(things), imgs=[q[1] for q in things], **k)
glow = lambda **k: prop("glow", **k)
patterns = lambda **k: prop("patterns", **k)
square = lambda n, **k: prop("square", n=n, **k)
profit = lambda cost, price, *steps, **k: prop("profit", cost=cost, price=price, steps=list(steps), imgs=["coin"], **k)
sew = lambda **k: prop("sew", **k)
trick = lambda n, *steps, **k: prop("trick", n=n, steps=list(steps), **k)
roots = lambda **k: prop("roots", **k)
globe = lambda path, pins, **k: prop("globe", path=path, pins=pins, **dict(dict(front=False), **k))
air = lambda of="snow", **k: dict(dict(k="bits", of=of, colors=[MAG, CYA, YEL, WHITE]), **k)
badge = lambda t="A kid did that", x=.5, y=.085, **k: tag(t, x, y, **dict(dict(face=MAG, ink=WHITE, slip=(CYA, YEL), px=.055), **k))
def shots():
    S = []
    def shot(cue, set, move="in", items=(), hue=MAG, **k): S.append(dict(cue=cue, set=set, move=move, items=[prop("print", hue=hue), *items], **dict(dict(turn="cut"), **k)))
    return S, shot
def ends(f):
    """When the narrator has finished: the length of this film's own recording."""
    import os, subprocess; return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(os.path.dirname(os.path.abspath(f)), "voice.mp3")], capture_output=True, text=True).stdout) + .1, 1)
def film(id, name, S, voice_end, music, length=None, last="What will|you do?", **k):
    """The last card is the same on every video, so no film can leave it out."""
    hit = [i for i, s in enumerate(S) if any(x["k"] == "flash" for x in s["items"])]; assert len(hit) <= 3 and all(b - a > 1 for a, b in zip(hit, hit[1:])) and all(sum(x["k"] == "flash" for x in s["items"]) <= 1 for s in S), "too many flashes, or two close together: that is not safe for every child"
    end = dict(cue=voice_end, set="comb", move="in", turn="curtain", quiet=True, items=[_cut("bee", .5, .26, .13, enter="fly", at=.2, floor=False), title(last, .5, .39, px=.080, at=.3), tag("Like the video?", .5, .55, at=.9, px=.064), tag("Visit bizzinghive.com", .5, .625, at=1.3, px=.072, face=YEL, side="right")])
    n = length or round(voice_end + 4.4, 1); return dict(dict(id=id, title=name, theme="neon", size=(1080, 1920), fps=24, length=n, art=["../../art/neon"], captions={"y": .79}, crf=25, shots=[*S, end], music=[dict(src=music, t0=0, t1=n)]), **k)
