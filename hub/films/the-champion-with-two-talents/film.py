"""The champion with two talents: Zaila Avant-garde, seen from behind in every shot. The four spellers are made up and nameless.
The same bounce carries the balls and, later, the letters: that is the whole point of the film."""
from neonkit import *
S, shot = shots()
B = "ball"

shot(0, "beestage", "in+", [rush(.5, .5), burst(.5, .50, .72), badge(at=-1), cut("zaila#2", .5, .765, .46, enter="none"), tag("Zaila Avant-garde", .5, .185, px=.075, face=YEL, at="won the"), tag("Champion at 14", .5, .27, px=.07, at="fourteen", side="right")])
shot("spelling wasn't even", "beestage", "in", [cut("zaila#1", .5, .765, .46, enter="skate"), title("Not her|main thing", .5, .16, px=.08, at="main thing")], hue=CYA)
shot("That was basketball", "court", "in+", [rush(.5, .5, at=.1), burst(.5, .50, .66, at=.1), cut(B, .5, .70, .36, at="basketball"), title("Basketball", .5, .19, px=.09, at="basketball"), flash(B, .5, .70, .36, at="basketball")])
shot("She already had three", "court", "in", [cut("zaila#0", .5, .70, .40, enter="slam"), bounce((B, .15, 1.6, .17, .50), (B, .85, 2.3, .17, .50), (B, .33, 2.9, .13, .46), (B, .67, 3.3, .13, .46), (B, .05, 3.6, .20, .54), (B, .95, 3.9, .20, .54), y=.765), title("3 world|records", .5, .17, px=.085, at="three world")], hue=ORA)
shot("Spelling was a side hobby", "beestage", "in", [cut("zaila#1", .5, .765, .46, enter="skate", side="right"), tag("Her side hobby", .5, .15, px=.08, face=YEL, at="side hobby")], hue=CYA)
shot("basketball was the main dish", "court", "in", [bounce((B, .5, .0, .22, .62), y=.76, px=.24), tag("The main dish", .5, .15, px=.08, face=YEL, at="main dish")], hue=ORA)
shot("Mind you", "mat", "in", [hours(7, at="practising", over=2.6, y=.46), title("7 hours|a day", .5, .16, px=.09, at="seven hours")], hue=CYA)
shot("In the final", "beestage", "left", [cut("spell#0", .15, .76, .34, enter="leap", at=.05), cut("spell#1", .385, .76, .32, enter="leap", at=.17), cut("spell#2", .62, .76, .33, enter="leap", at=.29), cut("spell#3", .855, .76, .34, enter="leap", at=.41), title("The final", .5, .16, px=.10, at="final"), tag("2021", .5, .275, px=.09, at="twenty-one")])
shot("she got the word", "beestage", "in+", [cut("zaila#1", .5, .765, .50, enter="none"), title("Murraya", .5, .16, px=.10, at="murraya")])
shot("It's a tree", "mat", "in", [burst(.5, .48, .72, hues=(VIO, CYA, YEL)), cut("murraya", .5, .74, .48), tag("It grows in", .5, .115, px=.075, at="grows"), tag("Asia and Australia", .5, .20, px=.075, face=YEL, at="Asia", side="right")])
shot("and it has little white", "mat", "in+", [burst(.42, .52, .74, hues=(VIO, CYA, YEL)), cut("murraya", .42, 1.02, .86, enter="none"), tag("Little white flowers", .5, .14, px=.07, at="white")])
shot("She took her time", "beestage", "in", [cut("zaila#1", .5, .765, .46, enter="skate")], hue=CYA)
shot("M U R R A Y A", "beestage", "in", [cut("zaila#1", .5, .765, .40, enter="none"), drop("MURRAYA", x=.5, y=.30, px=.105, sync=True)], hue=CYA)
shot("When they told her", "beestage", "in+", [rush(.5, .5, at="right"), burst(.5, .50, .72, at="right"), title("Correct", .5, .15, px=.11, at="right"), cut("zaila#2", .5, .765, .46, enter="leap", at="jumped"), flash("zaila#2", .5, .765, .46, hue=CYA, at="jumped")])
shot("and twirled round", "beestage", "in", [burst(.5, .50, .66, hues=(VIO, MAG, YEL)), twirl("zaila#2", .5, .765, .46)])
shot("She was the first African", "mat", "in", [burst(.5, .50, .72), cut("trophy", .5, .755, .44), title("The first", .5, .13, px=.10, at="first"), tag("African American winner", .5, .24, px=.064, at="African", side="right")])
shot("She got good at both", "court", "in", [bounce((B, .5, .0, .24, .62), y=.76, px=.22)], hue=ORA)
shot("by doing them over and over", "beestage", "in", [bounce(("A", .14, .0, .20, .62), ("B", .32, .1, .23, .62), ("C", .50, .2, .20, .62), ("D", .68, .3, .23, .62), ("E", .86, .4, .20, .62), y=.72, px=.13), title("Over|and over", .5, .16, px=.085, at="over and over")], hue=CYA)
shot("If you love two things", "mat", "hold", [panels((-.05, dict(img=B, h=.62, x=.5, y=.05, bg=VIO, dot=MAG)), ("two things", dict(img="trophy", h=.52, x=.5, y=-.20, bg=CYA, dot=YEL, rot=-6)))])
shot("you're allowed to hang on", "court", "in", [rush(.5, .5), burst(.5, .52, .70), bounce((B, .12, .0, .14, .50), y=.765, px=.10), cut("zaila#2", .5, .74, .46, enter="leap"), cut("trophy", .87, .765, .15, at=.15), title("Keep both", .5, .16, px=.095, at="both of them")])
FILM = film("the-champion-with-two-talents", "The champion with two talents", S, ends(__file__), "bounce.mp3", last="What are your|two things?")
