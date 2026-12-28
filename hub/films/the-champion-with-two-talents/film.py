"""The champion with two talents: Zaila Avant-garde, seen from behind in every shot. The four spellers are made up and nameless.
The same bounce carries the balls and, later, the letters: that is the whole point of the film."""
from neonkit import *
S, shot = shots()
B = "ball"

shot(0, "court", "in+", [rush(.5, .5), burst(.5, .56, .60), bounce((B, .13, .0, .15, .52), (B, .87, .26, .15, .52), y=.765), cut("zaila#0", .5, .765, .42, enter="none"), badge(at=-1), title("Two things?", .5, .20, px=.085, at="two things")])
shot("It's twenty", "beestage", "in", [tag("2021", .5, .13, px=.12, face=YEL, at="twenty-one")], hue=CYA)
shot("Zaila Avant-garde", "beestage", "in+", [cut("zaila#1", .5, .765, .46, enter="skate"), tag("Zaila Avant-garde, 14", .5, .13, px=.068, face=YEL, at="Avant-garde")], hue=CYA)
shot("and she's in the final", "beestage", "left", [cut("spell#0", .15, .76, .34, enter="leap", at=.05), cut("spell#1", .385, .76, .32, enter="leap", at=.17), cut("spell#2", .62, .76, .33, enter="leap", at=.29), cut("spell#3", .855, .76, .34, enter="leap", at=.41), title("The final!", .5, .16, px=.10, at="final"), tag("National Spelling Bee", .5, .275, px=.07, at="National Spelling")])
shot("But she already has", "mat", "in", [burst(.5, .52, .68, at="three world"), cut("zaila#0", .5, .765, .42, enter="leap", at=.05), title("3 world|records!", .5, .15, px=.095, at="three world", late=.02)])
shot("For basketball", "court", "in+", [rush(.5, .5, at=.1), burst(.5, .50, .66, at=.1), cut(B, .5, .70, .36, at="basketball"), title("Basketball!", .5, .19, px=.09, at="basketball"), flash(B, .5, .70, .36, at="basketball")])
shot("She can dribble", "court", "in", [cut("zaila#0", .5, .70, .40, enter="slam"), bounce((B, .15, .85, .17, .50), (B, .85, 1.65, .17, .50), (B, .33, 2.35, .13, .46), (B, .67, 2.95, .13, .46), (B, .05, 3.15, .20, .54), (B, .95, 3.35, .20, .54), y=.765), title("All at the|same time!", .5, .17, px=.08, at="same time")], hue=ORA)
shot("Spelling, she said", "beestage", "in", [cut("zaila#1", .5, .765, .46, enter="skate", side="right"), title("Her side|hobby?", .5, .16, px=.09, at="side hobby")], hue=CYA)
shot("A side hobby that", "mat", "in", [hours(7, at=.1, over=2.9, y=.46), title("7 hours|a day!", .5, .16, px=.09, at="hours")], hue=CYA)
shot("Then came her last", "beestage", "in+", [cut("zaila#1", .5, .765, .50, enter="none"), title("The last|word", .5, .15, px=.09, at="last word")])
shot("Murraya", "mat", "in", [burst(.5, .48, .72, hues=(VIO, CYA, YEL)), cut("murraya", .5, .74, .48), tag("A tree from", .5, .115, px=.075, at="tree"), tag("Asia and Australia", .5, .20, px=.075, face=YEL, at="Asia", side="right")])
shot("sweet white flowers", "mat", "in+", [burst(.42, .52, .74, hues=(VIO, CYA, YEL)), cut("murraya", .42, 1.02, .86, enter="none"), title("Sweet!", .5, .15, px=.10, at=.1)])
shot("M U R R A Y A", "beestage", "in", [cut("zaila#1", .5, .765, .40, enter="none"), drop("MURRAYA", x=.5, y=.30, px=.105, sync=True)], hue=CYA)
shot("Right", "beestage", "in+", [rush(.5, .5, at=.1), burst(.5, .50, .72, at=.1), title("Right!", .5, .15, px=.13, at=.02), cut("zaila#2", .5, .765, .46, enter="leap", at="jumped"), flash("zaila#2", .5, .765, .46, hue=CYA, at="jumped")])
shot("she twirled", "beestage", "in", [burst(.5, .50, .66, hues=(VIO, MAG, YEL)), twirl("zaila#2", .5, .765, .46)])
shot("The first African", "mat", "in", [burst(.5, .50, .72), cut("trophy", .5, .755, .44), title("The first!", .5, .13, px=.10, at="first"), tag("African American champion", .5, .24, px=.064, at="African", side="right")])
shot("So how do you get good", "court", "in", [bounce((B, .5, .0, .24, .62), y=.76, px=.22), title("How?", .5, .16, px=.12, at="how")], hue=ORA)
shot("You do it again", "court", "in+", [bounce((B, .5, .0, .15, .62), y=.76, px=.20), title("Again!", .5, .14, px=.095, at="again"), title("Again!", .5, .235, px=.095, face=CYA, at="and again"), title("Again!", .5, .33, px=.095, face=WHITE, at="again And how")], hue=ORA)
shot("And how do you get good at spelling", "beestage", "in", [cut("spell#2", .5, .765, .46, enter="skate", side="right"), title("And|spelling?", .5, .17, px=.09, at="spelling")], hue=CYA)
shot("Exactly the same way", "beestage", "in", [bounce(("A", .14, .0, .20, .62), ("B", .32, .1, .23, .62), ("C", .50, .2, .20, .62), ("D", .68, .3, .23, .62), ("E", .86, .4, .20, .62), y=.72, px=.13), title("The same|way!", .5, .16, px=.09, at="same way")])
shot("You don't have to pick", "mat", "hold", [panels((-.05, dict(img=B, h=.62, x=.5, y=.05, bg=VIO, dot=MAG)), ("just one", dict(img="trophy", h=.52, x=.5, y=-.20, bg=CYA, dot=YEL, rot=-6)))])
shot("Pick two", "court", "in", [rush(.5, .5), burst(.5, .52, .70), bounce((B, .12, .0, .14, .50), y=.765, px=.10), cut("zaila#2", .5, .74, .46, enter="leap"), cut("trophy", .87, .765, .15, at=.15), title("Pick two!|And practise.", .5, .16, px=.080, at="Pick two")])
FILM = film("the-champion-with-two-talents", "The champion with two talents", S, 61.2, "bounce.mp3", last="What are your|two things?")
