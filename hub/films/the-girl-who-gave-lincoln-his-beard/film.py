"""The girl who gave Lincoln his beard. The two portraits are real photographs from 1860, cropped and never changed."""
from claykit import *
S, shot = shots()
step = lambda t, y, **k: tag(t, .5, y, **dict(dict(px=.075, face=CREAM), **k))

shot(0, "desk", "in", [badge(at=-1), title("The girl who|gave Lincoln|his beard", .5, .285, px=.08, at=-1), cut("grace#1", .5, .775, .345, enter="none")])
shot("It's eighteen sixty", "mat", "in", [photo("lincoln-1860-hesler.jpg", .5, .385, w=.66, crop=(.16, .22, .84, .90)), tag("Photo: Alexander Hesler, 1860", .5, .675, px=.034), tag("No beard!", .5, .09, at="No beard", px=.085, face=RASP, ink=CREAM)])
shot("In a little town", "town", "in", [cut("grace#0", .5, .77, .38), tag("Grace Bedell, 11", .5, .27, at="Grace Bedell", px=.065)])
shot("And she has an idea", "town", "in+", [cut("grace#0", .5, .775, .40, enter="none"), cut("beard", .5, .33, .20, enter="drop", floor=False)])
shot("So she writes to him", "desk", "in", [cut("envelope", .5, .42, .17, enter="drop", floor=False)])
shot("First, she gives him", "mat", "in", [title("1. A reason", .5, .16, px=.095), tag("Your face is so thin", .5, .28, at="Your face", px=.062), cut("beard", .5, .73, .34, enter="drop", floor=False, at="You'd look")])
shot("Then, she makes him", "town", "in", [title("2. An offer", .5, .17, px=.095, at="an offer"), row([f"brothers#{i}" for i in range(4)], .765, .33, x0=.15, x1=.85, at="She has four brothers"), tag("4 votes?", .5, .33, at="every one of them", px=.085, face=RASP, ink=CREAM)])
shot("Four days later", "sky", "in", [cut("envelope", .15, .45, .18, enter="none", to=(.5, .40), over=1.2, floor=False), title("Isn't it silly|to start now?", .5, .58, px=.075, at="Wouldn't people")])
shot("But the very next month", "mat", "in", [photo("lincoln-1860-bearded.png", .5, .385, w=.66, crop=(.10, .02, .98, .92)), tag("November 1860", .5, .675, px=.045), tag("Look at his chin!", .5, .09, at="look at his chin", px=.07, face=RASP, ink=CREAM)])
shot("That winter", "station", "in", [tag("February 1861", .5, .13, px=.06), air("snow", n=60, colors=[WHITE])])
shot("He asked for Grace", "station", "in+", [cut("tallman", .68, .765, .48, enter="walk", side="right"), cut("grace#2", .30, .765, .30), air("snow", n=60, colors=[WHITE])])
shot("So if you want to change", "mat", "in", [title("Want to change|somebody's mind?", .5, .17, px=.075), step("1. Write to them", .33, at="write to them"), step("2. Give a reason", .45, at="Give a reason", face=BUTTER), step("3. Make an offer", .57, at="Make an offer", face=RASP, ink=CREAM)])
shot("You might end up", "sky", "in", [title("$5", .5, .24, px=.30, at="five-dollar"), cut("beard", .5, .72, .30, enter="drop", floor=False, at="Well, your idea")])
FILM = film("the-girl-who-gave-lincoln-his-beard", "The girl who gave Lincoln his beard", S, 65.0, "letter.mp3", last="Who will you|write to?")
