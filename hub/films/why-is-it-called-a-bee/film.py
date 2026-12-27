"""Why a spelling bee is called a bee: neighbours getting together. A Short cut from the long film's narration."""
GOLD, CREAM, CORAL, INK, PLUM, NIGHT = "#f0b13c", "#fbf1dc", "#e8674a", "#1d1a45", "#4a2350", "#2b2a5c"
cut = lambda img, x, y, h, **k: dict(k="cut", img=img, x=x, y=y, h=h, **k)
tag = lambda t, x=.5, y=.6, **k: dict(dict(k="tag", t=t, x=x, y=y, px=.05), **k)
title = lambda t, x=.5, y=.2, **k: dict(dict(k="title", t=t, x=x, y=y, px=.075, face=GOLD, back=INK), **k)
drop = lambda w, **k: dict(k="letters", w=w, **k)
air = lambda of="dust", **k: dict(k="bits", of=of, **k)
beam = lambda x=.5, y=.70, **k: dict(k="beam", x=x, y=y, **k)
S = []
def shot(cue, set, move="in", items=(), **k): S.append(dict(cue=cue, set=set, move=move, items=list(items), **k))
def end(at, words): shot(at, "comb", "in", [cut("bee", .5, .24, .13, enter="fly", at=.2, floor=False), title(words, .5, .37, px=.10, at=.3), tag("Like the video?", .5, .55, at=1.1, px=.054), tag("Visit bizzinghive.com", .5, .62, at=1.5, px=.062)], turn="curtain", quiet=True)

shot(0, "hills", "right", [title("Why is it called|a spelling bee?", .5, .16, at=-1, px=.075), drop("BEE", at=-1, px=.20, y=.46, face=GOLD, back=INK), cut("bee", .5, .675, .14, enter="none", floor=False, sway=5, out="nothing to do with", exit="up")])
shot("In early America", "hills", "in", [dict(k="row", imgs=["girls#0", "boys#0", "girls#3"], x0=.2, x1=.8, y=.72, h=.27, at=.1, gap=.2), dict(k="row", imgs=["boys#1", "girls#2"], x0=.35, x1=.65, y=.745, h=.27, at="getting together", gap=.2), title("bee = neighbours|getting together", .5, .19, px=.062, at="neighbours")])
shot("a quilting bee", "quilt", "in", [air(n=30), tag("a quilting bee", .5, .17, at=0, face=GOLD, px=.062)])
shot("a husking bee", "husk", "in", [tag("a husking bee", .5, .17, at=0, face=GOLD, px=.062), air("petals", colors=[GOLD, "#d99a2b"], n=18)])
shot("A spelling bee was a night out", "schoolnight", "in", [air("snow"), cut("sleigh", 1.35, .74, .15, enter="none", to=(.45, .74), over=4, hop=1.8, sway=.5), tag("a spelling bee", .5, .17, at=0, px=.062, face=GOLD)])
shot("You packed the schoolhouse", "schoolbee", "in+", [air(n=30)], focus=(-.1, .1))
shot("until one was left", "stage", "in", [beam(.5, .71, r=.3, dark=.5), cut("girls#3", .5, .71, .32, enter="none"), dict(k="row", imgs=["girls#0", "boys#0"], x0=.2, x1=.8, y=.71, h=.30, gap=.0, enter="none", leave={0: .1, 1: .35})])
shot("There was betting", "bets", "in+", [cut("coin", .36, .60, .06, enter="drop", at=.1, floor=False), cut("coin", .58, .63, .06, enter="drop", at=.4, floor=False), cut("coin", .47, .66, .06, enter="drop", at=.7, floor=False)])
shot("So spelling in public", "schoolbee", "out", [air(n=30), title("100 years|of habit", .5, .18, px=.085, at="century-old")], focus=(.2, .1))
end(23.72, "Hold one|at home.")

FILM = dict(id="why-is-it-called-a-bee", title="Why is it called a spelling bee?", size=(1080, 1920), fps=24, length=28.6, art="../origins-of-the-bee/art", captions={"y": .79}, shots=S, spell=["BEE"],
    music=[dict(src="folk.mp3", t0=0, t1=28.6, skip=0)])
