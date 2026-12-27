"""KNACK took the national title in 1928. GUETAPENS took it in 2012 (scripps.com, NPR 31 May 2012). A Short cut from the long film's narration."""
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

shot(0, "museum", "in", [title("This word won|in 1928.", .5, .16, at=-1, px=.082), cut("betty", .5, .735, .30, enter="none"), drop("KNACK", at="knack", late=-.35, px=.12, y=.385, gap=.05, face=GOLD, back=INK), air("confetti", at="knack", n=110)], dim=.2)
shot("Today you need words", "curtain", "in", [title("And in 2012?", .5, .16, at=.1, px=.082), drop("GUETAPENS", at="guetapens", late=-.1, px=.12, y=.36, gap=.04, face=CORAL), dict(k="row", imgs=["girls#4", "boys#1", "girls#1"], x0=.22, x1=.78, y=.725, h=.26, gap=.0, enter="none")], dim=.25)
shot("The bee didn't get harder", "crowd", "in", [title("Not smarter|children.", .5, .17, px=.080, at="children got smarter")])
shot("It got harder because", "newsboys", "up", [air("sheets", n=22), title("The word list|got out.", .5, .17, px=.080, at="word list went")])
shot("everybody studied it", "windows", "in", [air("snow", n=30)])
end(16.62, "Could you|win today?")

FILM = dict(id="the-word-that-won-in-1928", title="The word that won in 1928", size=(1080, 1920), fps=24, length=21.6, art="../origins-of-the-bee/art", captions={"y": .79}, shots=S, spell=["KNACK", "GUETAPENS"],
    music=[dict(src="jazz.mp3", t0=0, t1=21.6, skip=54)])
