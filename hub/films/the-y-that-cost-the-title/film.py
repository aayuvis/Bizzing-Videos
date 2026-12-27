"""The Y that cost the title: 17 June 1925, one word, two eleven-year-olds. A Short cut from the long film's narration."""
GOLD, CREAM, CORAL, INK, PLUM = "#f0b13c", "#fbf1dc", "#e8674a", "#1d1a45", "#4a2350"
cut = lambda img, x, y, h, **k: dict(k="cut", img=img, x=x, y=y, h=h, **k)
tag = lambda t, x=.5, y=.6, **k: dict(dict(k="tag", t=t, x=x, y=y, px=.05), **k)
title = lambda t, x=.5, y=.2, **k: dict(dict(k="title", t=t, x=x, y=y, px=.075, face=GOLD, back=INK), **k)
drop = lambda w, **k: dict(k="letters", w=w, **k)
air = lambda of="dust", **k: dict(k="bits", of=of, **k)
beam = lambda x=.5, y=.70, **k: dict(k="beam", x=x, y=y, **k)
S = []
def shot(cue, set, move="in", items=(), **k): S.append(dict(cue=cue, set=set, move=move, items=list(items), **k))
TOP = dict(crop=(0, 0, 1, .97))

shot("The seventeenth of June", "museum", "in+", [title("One letter|decided it.", at=.15, px=.082), tag("Washington, D.C., 17 June 1925", .5, .335, at=1.3), air()])
shot("One by one", "museum", "in", [dict(k="row", imgs=["girls#0", "boys#0", "girls#3"], x0=.25, x1=.75, y=.655, h=.205, gap=.0, enter="none", leave={0: .5, 1: .9, 2: 1.2}), dict(k="row", imgs=["girls#1", "girls#2", "boys#1", "girls#4"], x0=.13, x1=.87, y=.715, h=.25, gap=.0, enter="none", leave={3: .3, 0: .7, 2: 1.0, 1: 1.35})])
shot("Until two eleven-year-olds", "museum", "in", [beam(.5, .71, r=.36, dark=.35), cut("edna", .28, .70, .34, enter="pop"), cut("frank", .73, .70, .36, enter="pop", at=.25), tag("Edna Stover", .27, .295, px=.044, at="Edna Stover"), tag("Trenton, New Jersey", .27, .340, px=.034, face=GOLD, at="Trenton"), tag("Frank Neuhauser", .735, .295, px=.044, at="Frank Neuhauser"), tag("Louisville, Kentucky", .735, .340, px=.034, face=GOLD, at="Louisville, Kentucky")])
shot("The word is gladiolus", "hills", "in", [drop("GLADIOLUS", at="gladiolus", px=.12, y=.32, gap=.06), cut("glad", .5, .73, .36, enter="pop", at=.9)], quiet=True)
shot("Latin", "sword", "up", [cut("glad", .27, .72, .50, sway=1.4), cut("sword2", .72, .66, .42, enter="drop", at="little sword", sway=1.6), title("little sword", .5, .15, at="little sword", px=.07)])
shot("Edna goes first", "museum", "in", [cut("edna", .5, .71, .38), drop("GLADIOLUS", px=.12, y=.24, gap=.06, wrong=(4, "Y"), wrong_at="Y where", snap=3.45)], dim=.45)
shot("She sits down", "chairs", "in", [cut("edna", .5, .71, .36, enter="none", dark=.3, fade_dark=True), dict(k="count", to=250, pre="$", over=.8, px=.12, y=.17, at="Two hundred and fifty"), tag("second in the country", .5, .27, at="second in the country")], focus=(0, .2))
shot("And now the same word", "museum", "in", [cut("frank", .5, .71, .42, enter="walk", side="right", over=1.6), beam(.5, .71, r=.3, dark=.5)])
shot("Here's the thing", "garden", "in", [air("petals", colors=[CORAL, GOLD, "#8a4f86"], n=26)], focus=(.12, -.1))
shot("Of all nine children", "hills", "in", [dict(k="row", imgs=["glad"] * 4, x0=.08, x1=.92, y=.72, h=.42, gap=.2), cut("frank", .5, .72, .34, at=.2), air("petals", colors=[CORAL, GOLD], n=20)])
shot("with his hands", "museum", "in", [cut("frank", .5, .74, .40, enter="none"), drop("GLADIOLUS", px=.12, y=.26, sync=True, face=GOLD, back=INK), beam(.5, .74, r=.32, dark=.45)], dim=.35, quiet=True)
shot("Champion of the United States", "stage", "in", [air("confetti", n=170), cut("frank-win", .5, .72, .44), title("Champion", .5, .17, px=.09)], crop=(.2, .13, .8, .8))
shot("Five hundred dollars", "curtain", "in", [dict(k="coins", n=90, y=.72), dict(k="count", to=500, pre="$", px=.15, y=.28, over=1.2), tag("in gold coins", .5, .40, at="gold coins")], dim=.35)
shot("And when he got home", "parade", "in", [air("confetti", n=150)], focus=(-.25, 0))
shot(57.6, "comb", "in", [cut("bee", .5, .24, .13, enter="fly", at=.2, floor=False), title("Can you|spell it?", .5, .37, px=.10, at=.3), tag("Start free at bizzingbee.com", .5, .56, at=1.1, px=.054), tag("Voice, music and pictures made with AI", .5, .66, at=1.6, px=.03, font="hanken-500", rot=0, face="#d9cfe6")], turn="curtain", quiet=True)

FILM = dict(id="the-y-that-cost-the-title", title="The Y that cost the title", size=(1080, 1920), fps=24, length=62.0, art="../origins-of-the-bee/art", captions={"y": .79}, shots=S, spell=["GLADIOLUS"],
    music=[dict(src="final.mp3", t0=0, t1=62, skip=18)])
