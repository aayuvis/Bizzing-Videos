"""Marie Bolden, Cleveland, June 1908: the first champion, and a medal nobody can find. A Short cut from the long film's narration."""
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

shot("Everybody will tell you", "curtain", "in", [title("The first national|spelling bee?", .5, .15, at=-1, px=.070), drop("1925", at="nineteen twenty-five", px=.20, y=.47, gap=.10, out="It wasn't", exit="fall"), drop("1908", at="wasn't", late=.1, px=.20, y=.47, gap=.06, face=GOLD, back=INK), dict(k="row", imgs=["girls#2", "boys#0", "girls#3"], x0=.2, x1=.8, y=.735, h=.22, gap=.0, enter="none")], dim=.2)
shot("Cleveland, Ohio", "cleveland", "in+", [cut("carriage", 1.25, .74, .15, enter="none", to=(.55, .74), over=5, hop=2.2, sway=.4), tag("Cleveland, Ohio", .5, .15, px=.062, at=.3), tag("June 1908", .5, .205, face=GOLD, px=.05, at=1.3)])
shot("A thirteen-year-old girl", "stage", "in", [beam(.5, .71, r=.28, dark=.4), cut("marie", .5, .71, .36, enter="walk", side="left", over=2.0, near=.2), air()])
shot("in front of thousands", "behind", "out", [air(n=70)])
shot("Her name is Marie", "curtain", "in", [cut("marie", .5, 1.13, .86, floor=False, sway=.5), title("Marie|Bolden", .5, .13, px=.085, at=.15)], dim=.25)
shot("Her father is a mail", "mail", "right", [air("petals", colors=[CORAL, GOLD], n=16)])
shot("She is Black", "apart", "in", [air(n=26)], focus=(.6, .1), amount=.7)
shot("the white spellers who", "apart", "in", [air(n=26)], focus=(-.75, .1), amount=.7)
shot("they do not want", "curtain", "in", [beam(.5, .72, r=.30, dark=.55), cut("marie", .5, .735, .42, enter="none")], dim=.3)
shot("Cleveland's answer was simple", "curtain", "in", [beam(.5, .72, r=.4, dark=.3), dict(k="row", imgs=["girls#0", "boys#0"], x0=.14, x1=.30, y=.70, h=.24, at=.7, gap=.16), dict(k="row", imgs=["boys#1", "girls#4"], x0=.70, x1=.86, y=.70, h=.24, at=.9, gap=.16), cut("marie", .5, .73, .34, enter="pop"), title("She earned|her place.", .5, .17, px=.085, at="She earned her place")])
shot("If you don't like it", "door", "in+", [title("go home.", .5, .20, px=.10, at="go home")])
shot("when the spelling is finished", "stage", "in", [dict(k="row", imgs=["girls#0", "boys#0", "marie", "girls#2", "boys#1"], x0=.12, x1=.88, y=.71, h=.28, gap=.08, leave={0: 1.9, 4: 2.6, 1: 3.3, 3: 4.0}), title("no mistakes", .5, .17, at="no mistakes", px=.085)])
shot("Marie Bolden", "curtain", "in", [air("sparks", n=46, x=.5, y=.45), cut("marie", .5, 1.13, .86, floor=False, sway=.5), title("Marie Bolden", .5, .14, px=.10, at=-1), tag("13 years old", .5, .215, px=.058, at="Thirteen")], dim=.2)
shot("Cleveland takes the team", "curtain", "in", [beam(.5, .73, r=.34, dark=.4), cut("marie", .5, .735, .44, enter="none", out="gold medal"), cut("marie-medal", .5, .735, .44, enter="fade", at="gold medal"), air("confetti", at="gold medal", n=130), title("Champion", .5, .15, px=.09, at="individual champion"), tag("June 1908", .5, .225, at="individual champion", late=.4, px=.05)])
shot("her gold medal", "curtain", "in", [cut("medal", .5, .62, .34, enter="drop", sway=2.2, out="Nobody knows where", exit="up"), beam(.5, .72, dark=.6), dict(k="ghost", y=.46, r=.13, at="Nobody knows where")], dim=.45)
shot("It was lost somewhere", "attic", "in+", [air(n=80)], focus=(.35, .2))
shot("People have gone looking", "archive", "in", [air(n=60)])
shot("It has never been found", "hills", "hold", [dict(k="ghost", y=.46, r=.13), title("never found", .5, .20, px=.085, at="never been")], dim=.45)
end(60.15, "Remember|her name.")

FILM = dict(id="the-missing-gold-medal", title="The gold medal nobody can find", size=(1080, 1920), fps=24, length=65.0, art="../origins-of-the-bee/art", captions={"y": .79}, shots=S, spell=["1925", "1908"],
    music=[dict(src="parlour.mp3", t0=0, t1=65, skip=0)])
