"""The night the bee ran out of words. Every count comes from the 2019 finals: 562 spellers, eight left, 47 words in a row."""
from claykit import *
S, shot = shots(); A, B = [f"spell#{i}" for i in range(4)], [f"spellb#{i}" for i in range(4)]; EIGHT = len(A) + len(B); assert EIGHT == 8
eight = lambda **k: [row(A, .655, .185, x0=.17, x1=.83, **k), row(B, .765, .215, x0=.13, x1=.87, **k)]
def word(w, **k): shot(w, "mat", "in", [drop(w.upper(), y=.36, **k), tag("Right!", .5, .56, at="Right", px=.09, face=BUTTER)])
rnd = lambda n, cue, say="All eight", over=1.5: shot(cue, "mat", "hold", [title(f"Round {n}", .5, .17, px=.10), prop("cells", n=EIGHT, per=4, y=.42, over=over), tag("8 out of 8", .5, .64, at=say, px=.075, face=RASP, ink=CREAM)])

shot(0, "beestage", "in", [badge(at=-1), title("The night|the words|ran out", .5, .29, px=.085, at=-1), cut("dict#1", .5, .75, .27, enter="none")])
shot("It was the national finals", "beestage", "in+", [tag("The national finals, 2019", .5, .10), title("562|spellers", .5, .31, px=.105, at="Five hundred")])
shot("By late that night", "beestage", "in", [title("8 left", .5, .24, px=.12, at="eight were left"), *eight()])
shot("And nobody would miss", "beestage", "in", eight(enter="none"), focus=(0, .05))
word("Bougainvillea"); word("Erysipelas"); word("Pendeloque")
shot("The man reading", "beestage", "in", [cut("dict#0", .5, .75, .36, enter="drop"), air("sheets", n=12)])
shot("And so far", "beestage", "in+", [cut("spell#2", .24, .765, .33, enter="none"), cut("spellb#0", .76, .765, .33, enter="none"), cut("dict#1", .5, .72, .20, enter="none"), title("Who's boss?", .5, .20, px=.09, at="who's boss")])
shot("Then he said", "comb", "in", [cut("dict#1", .5, .73, .30), title("3 rounds|of words left", .5, .22, px=.085, at="only enough")])
rnd(18, "Round eighteen"); rnd(19, "Round nineteen"); rnd(20, "Round twenty", .9, .9)
shot("That made", "mat", "hold", [title("47 in a row", .5, .15, px=.10, at="forty-seven"), prop("cells", n=47, per=8, y=.30, over=2.2), tag("Not one mistake", .5, .665, at="Not one", px=.065, face=RASP, ink=CREAM)])
shot("It was past midnight", "beestage", "in", [tag("Past midnight", .5, .16, px=.07), cut("dict#2", .5, .745, .17, enter="pop")], dim=.12)
shot("And for the first time", "beestage", "in", [title("8 champions", .5, .15, px=.10, at="eight champions"), cut("trophy", .5, .435, .19, enter="drop"), *eight(), air()])
shot("The oldest was", "sky", "in", [cut("spell#3", .28, .755, .36), tag("14", .28, .31, at="fourteen", px=.10, face=BUTTER), cut("spellb#2", .73, .755, .31, at="The youngest"), tag("12", .73, .36, at="twelve", px=.10, face=RASP, ink=CREAM)])
shot("How do you beat", "comb", "in", [cut("dict#2", .5, .72, .20, enter="pop"), title("One word|at a time", .5, .26, px=.10, at="One word")])
FILM = film("the-night-the-words-ran-out", "The night the bee ran out of words", S, 62.5, "bee.mp3", last="Learn one|tonight!", spell=["BOUGAINVILLEA", "ERYSIPELAS", "PENDELOQUE"])
