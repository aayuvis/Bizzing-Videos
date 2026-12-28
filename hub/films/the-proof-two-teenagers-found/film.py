"""The proof two teenagers found. engine/clay.py works out the tiles (9 + 16 fill 25) and every triangle in the waffle cone."""
from claykit import *
S, shot = shots(); done = dict(small=-20, mid=-20, go=-20)
both = lambda h, d=.21, **k: [cut("pair#0", .5 - d, .775, h, **k), cut("pair#1", .5 + d, .775, h, **k)]          # there are two of them, always

shot(0, "class", "in", [badge("Kids did that", at=-1), title("The proof|two teenagers|found", .5, .28, px=.08, at=-1), *both(.34, enter="none")])
shot("Take a triangle", "mat", "hold", [prop("tiles", y=.45, small="Nine tiles", mid="Sixteen tiles", go="Together"), tag("9", .155, .60, at="Nine tiles", out="Together", px=.085, face=RASP, ink=CREAM), tag("16", .80, .63, at="Sixteen tiles", out="Together", px=.085, face=TANG, ink=CREAM), title("9 + 16 = 25", .5, .13, px=.10, at="Twenty-five")])
shot("It's called the Pythagorean", "mat", "in", [prop("tiles", y=.45, **done), title("a² + b² = c²", .5, .13, px=.11), tag("The Pythagorean theorem", .5, .66, px=.058)])
shot("But why does it always", "comb", "in", [title("But why?", .5, .28, px=.15), tag("You need a proof", .5, .50, at="you need a proof", px=.075)])
shot("There was one way", "class", "in", [title("Impossible?", .5, .20, px=.11, at="impossible"), drop("TRIGONOMETRY", y=.40, at="It's called")])
shot("Then a school", "class", "in+", [tag("New Orleans, 2022", .5, .14, px=.065), title("Bonus|question", .5, .43, px=.085, at="bonus question")])
shot("And two students", "class", "in", [*both(.40), tag("Ne'Kiya Jackson", .5, .14, at="Ne'Kiya Jackson", px=.065, face=RASP, ink=CREAM), tag("Calcea Johnson", .5, .23, at="Calcea Johnson", px=.065, face=BUTTER)])
shot("They put triangles", "mat", "hold", [prop("waffle", y=.70, h=.54, gap=.52)])
shot("It's called the waffle cone", "mat", "in", [prop("waffle", x=.34, y=.70, h=.42, w=.52, gap=0), cut("cone", .76, .71, .40), title("The waffle cone", .5, .15, px=.09)])
shot("And it worked", "class", "in", [title("It worked!", .5, .20, px=.12), *both(.38, enter="none", hop=1.6), air()])
shot("Later, a famous journal", "mat", "in", [cut("journal", .5, .72, .36, enter="drop"), title("5 new proofs", .5, .16, px=.09, at="Five new ones"), tag("and a way to find 5 more", .5, .27, at="a way to find", px=.06)])
shot("So when somebody says", "class", "in", [title("It can't|be done?", .5, .22, px=.10, at="it can't be done", out="Has anybody"), title("Has anybody|tried it|this way?", .5, .22, px=.09, at="Has anybody", late=.35), *both(.32, enter="none")])
FILM = film("the-proof-two-teenagers-found", "The proof two teenagers found", S, 63.1, "proof.mp3", last="What will|you try?", spell=["TRIGONOMETRY"])
