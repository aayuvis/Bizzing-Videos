"""Short names for clay films: the same words as kit.py, in the clay look."""
import kit
from kit import cut, row, page, prop, shots
from clay import NAVY, CREAM, WHITE, TANG, RASP, SKY, BUTTER, MINT, BROWN, PEACH, SEA
BITS = [RASP, TANG, BUTTER, SKY, CREAM, MINT]
tag = lambda t, x=.5, y=.6, **k: dict(dict(k="tag", t=t, x=x, y=y, px=.056), **k)
title = lambda t, x=.5, y=.2, **k: dict(dict(k="title", t=t, x=x, y=y, px=.072, face=BUTTER, back=NAVY), **k)
drop = lambda w, **k: dict(dict(k="letters", w=w, face=CREAM, back=RASP), **k)
air = lambda of="confetti", **k: dict(dict(k="bits", of=of, colors=BITS), **k)
photo = lambda src, x=.5, y=.4, **k: dict(k="photo", src=src, x=x, y=y, **k)
badge = lambda t="A kid did that", x=.5, y=.09, **k: tag(t, x, y, **dict(dict(face=RASP, ink=CREAM, rot=-2.5, px=.05), **k))
def film(id, name, S, voice_end, music, length=None, last="What will|you do?", **k):
    """The last card is the same on every clay video, so no film can leave it out."""
    end = dict(cue=voice_end, set="comb", move="in", turn="curtain", quiet=True, items=[cut("bee", .5, .27, .13, enter="fly", at=.2, floor=False), title(last, .5, .39, px=.085, at=.3), tag("Like the video?", .5, .55, at=.9, px=.062), tag("Visit bizzinghive.com", .5, .62, at=1.3, px=.068, face=RASP, ink=CREAM)])
    n = length or round(voice_end + 4.4, 1); return dict(dict(id=id, title=name, theme="clay", size=(1080, 1920), fps=24, length=n, art=["../../art/clay"], captions={"y": .79}, shots=[*S, end], music=[dict(src=music, t0=0, t1=n)]), **k)
