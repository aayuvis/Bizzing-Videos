"""Square roots in her head: Priyanshi Somani, seen from behind. The dots are counted, the trick is worked out line by line, and the ten numbers are examples with their real roots. The globe is a real coastline with no borders."""
from neonkit import *
S, shot = shots()

shot(0, "contesthall", "in+", [rush(.5, .5), burst(.5, .52, .62), badge(at=-1), bounce(("7", .14, .1, .20, .60), ("4", .86, .3, .20, .60), ("9", .70, .6, .24, .66), y=.74, px=.11), cut("pri#0", .46, .765, .40, enter="none"), title("A world cup|for sums", .5, .22, px=.070, at="world cup")])
shot("in twenty ten it was won", "contesthall", "in", [burst(.5, .50, .72), cut("pri#2", .5, .765, .46, enter="leap", at="eleven-year-old"), tag("2010", .5, .11, px=.09, at="twenty ten"), tag("Priyanshi Somani, 11", .5, .20, px=.072, face=YEL, at="Priyanshi", side="right"), flash("pri#2", .5, .765, .46, at="Priyanshi")])
shot("She's from Surat", "suratroom", "out", [tag("Surat, India", .5, .14, px=.085, face=YEL, at="Surat")], hue=ORA)
shot("and she used to practise", "suratroom", "in", [cut("abacus", .5, .66, .30, enter="slam", hop=2), title("2 or 3 hours|a day", .5, .16, px=.080, at="two or three")], hue=CYA)
shot("That June she went", "comb", "hold", [globe([(0, 72.8, 21.2, 14, .46), (.5, 72.8, 21.2, 14, .46), ("Germany", 11.6, 50, 14, .62)], [(.1, "Surat", 72.83, 21.17), ("Germany", "Magdeburg, Germany", 11.63, 52.13)], y=.44)], hue=CYA)
shot("The part she was best", "contesthall", "in+", [cut("pri#0", .5, .765, .46, enter="slam"), title("Square roots", .5, .16, px=.085, at="square roots")])
shot("Five times five", "mat", "hold", [square(5, at=.1, over=1.4, go="square root", y=.50, w=.66)], hue=CYA)
shot("Priyanshi was given ten", "mat", "hold", [roots(at=.1), title("6 digits each", .5, .158, px=.068, at="six digits"), tag("Numbers like these", .5, .066, px=.05, at=.8)], hue=ORA)
shot("and she had to find", "mat", "hold", [roots(at=-9, go="square root", over=3.2), title("Under 7 minutes", .5, .158, px=.068, at="did all", gap=.025), tag("Numbers like these", .5, .066, px=.05, at=-1)], hue=ORA)
shot("I can't do that", "contesthall", "left", [cut("grown#0", .14, .765, .44, enter="skate", at=.05), cut("grown#1", .38, .765, .39, enter="skate", at=.15), cut("grown#2", .62, .765, .42, enter="skate", at=.25), cut("grown#3", .86, .765, .42, enter="skate", at=.35), tag("A quick one", .5, .15, px=.085, face=YEL, at="quick one")], hue=CYA)
shot("Say you want thirty-five", "mat", "hold", [trick(35, ("thirty-five times", "ask"), ("multiply it", "next"), ("twelve", "times"))])
shot("Then stick twenty-five", "mat", "hold", [trick(35, (-9, "ask"), (-9, "next"), (-9, "times"), ("twenty-five on", "end"), ("one thousand", "sum"))])
shot("It works for any number", "mat", "in", [title("15", .24, .26, px=.12, at="any", rot=-8), title("45", .72, .34, px=.12, face=CYA, at="any", late=.15, rot=6), title("65", .30, .50, px=.12, face=WHITE, at="any", late=.3, rot=-4), title("95", .70, .60, px=.12, at="any", late=.45, rot=8), tag("Any that ends in 5", .5, .13, px=.07, face=WHITE, at="ends in")], hue=CYA)
shot("Try seventy-five on", "suratroom", "in+", [cut("parents", .5, .765, .42, enter="slam"), title("75 × 75", .5, .17, px=.12, at="seventy-five")])
FILM = film("square-roots-in-her-head", "Square roots in her head", S, ends(__file__), "sums.mp3", last="So what is|75 × 75?")
