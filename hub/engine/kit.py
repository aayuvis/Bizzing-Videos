"""Short names for the things most Hub Shorts use, so a film.py is only its shot list."""
GOLD, CREAM, CORAL, INK, PLUM = "#f0b13c", "#fbf1dc", "#e8674a", "#1d1a45", "#4a2350"
cut = lambda img, x, y, h, **k: dict(k="cut", img=img, x=x, y=y, h=h, **k)
row = lambda imgs, y, h, x0=.14, x1=.86, **k: dict(k="row", imgs=imgs, x0=x0, x1=x1, y=y, h=h, **k)
tag = lambda t, x=.5, y=.6, **k: dict(dict(k="tag", t=t, x=x, y=y, px=.05), **k)
title = lambda t, x=.5, y=.2, **k: dict(dict(k="title", t=t, x=x, y=y, px=.075, face=GOLD, back=INK), **k)
drop = lambda w, **k: dict(k="letters", w=w, **k)
air = lambda of="dust", **k: dict(k="bits", of=of, **k)
beam = lambda x=.5, y=.70, **k: dict(k="beam", x=x, y=y, **k)
page = lambda top, big, x=.5, y=.4, **k: dict(k="page", top=top, big=str(big), x=x, y=y, **k)
prop = lambda k, **a: dict(k=k, **a)
ART = ["../../art", "../origins-of-the-bee/art"]
# the picture inside the paper frame some sets were drawn with
CROP = dict(lane=(.12, .06, .90, .80), gudi=(.12, .11, .90, .74), puthandu=(.10, .12, 1, .82), bihu=(0, .12, 1, .78), jhoola=(.08, .08, .92, .76), fireworks=(.06, .07, .94, .78), party=(.14, .16, .88, .78), atoll=(.08, .27, .92, .88), fale=(0, .10, 1, .72), shop=(.10, .12, .82, .72), bedroom=(.18, .20, .84, .80), konna=(.12, .05, .88, .93), baisakhi=(0, .08, 1, 1), bengal=(0, .08, 1, .90))
def film(id, title, shots, voice_end, music, length=None, **k):
    """The last card is the same on every video, so no film can leave it out."""
    end = dict(cue=voice_end, set="comb", move="in", turn="curtain", quiet=True, items=[cut("bee", .5, .24, .13, enter="fly", at=.2, floor=False), globals()["title"](k.pop("last", "See you|tomorrow!"), .5, .37, px=.085, at=.3), tag("Like the video?", .5, .55, at=.9, px=.054), tag("Visit bizzinghive.com", .5, .62, at=1.3, px=.062)])
    n = length or round(voice_end + 4.6, 1); S = [dict(s, crop=s.get("crop") or CROP.get(s["set"])) for s in shots] + [end]
    return dict(dict(id=id, title=title, size=(1080, 1920), fps=24, length=n, art=ART, captions={"y": .79}, shots=S, music=[dict(src=music, t0=0, t1=n)]), **k)
def shots():
    S = []
    def shot(cue, set, move="in", items=(), **k): S.append(dict(cue=cue, set=set, move=move, items=list(items), **k))
    return S, shot
