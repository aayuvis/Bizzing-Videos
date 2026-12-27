"""Before the Bee: 1908, 1925 and the first four champions. The cut-paper edition.

Every shot starts on a phrase the narrator says; nothing here carries a typed time.
The facts and their sources are in Bizzing-Bee/video/ep-origins-first-four-bees.md.
Photographs are real archive pictures, never altered. Everything else is openly paper.
"""
GOLD, CREAM, CORAL, CHERRY, INK, PLUM = "#f0b13c", "#fbf1dc", "#e8674a", "#d42a55", "#1d1a45", "#4a2350"
cut = lambda img, x, y, h, **k: dict(k="cut", img=img, x=x, y=y, h=h, **k)
tag = lambda t, x=.5, y=.88, **k: dict(k="tag", t=t, x=x, y=y, **k)
title = lambda t, x=.5, y=.5, **k: dict(k="title", t=t, x=x, y=y, **k)
drop = lambda w, **k: dict(k="letters", w=w, **k)
air = lambda of="dust", **k: dict(k="bits", of=of, **k)
photo = lambda src, **k: dict(k="photo", src=src, **k)
beam = lambda x=.5, y=.92, **k: dict(k="beam", x=x, y=y, **k)
credit = lambda t, y=.945, **k: dict(k="tag", t=t, x=.5, y=y, px=.024, font="hanken-500", rot=0, at=.8, **k)
CLE, NOL, LOU, DC = (738.4, 222.8), (614.4, 501.3), (678.4, 305.6), (827.4, 267.5)
NINE = ["edna", "girls#0", "girls#1", "frank", "girls#2", "boys#0", "girls#3", "boys#1", "girls#4"]
ST = (.20, .13, .80, .73)   # close on the stage itself, floor at the bottom of the picture
NIGHT = "#43348a"
A = "curtain"          # how one act gives way to the next
S = []
def shot(cue, set, move="in", items=(), **k): S.append(dict(cue=cue, set=set, move=move, items=list(items), **k))

# ---- 1. Marie
shot("Cleveland, Ohio", "cleveland", "in+", [cut("carriage", 1.12, 1.03, .33, enter="none", to=(.58, 1.03), over=7, hop=2.2, sway=.4), tag("Cleveland, Ohio", .07, .10, align="left", px=.058, at=.5), tag("June 1908", .07, .215, align="left", face=GOLD, px=.042, at=1.5)], crop=(.03, .02, .97, .96))
shot("A thirteen-year-old girl", "stage", "in", [beam(.5, .70, r=.12), cut("marie", .5, .70, .36, enter="walk", side="left", over=2.0, near=.2), air()])
shot("in front of thousands", "behind", "out", [air(n=70)])
shot("Her name is Marie", "curtain", "in", [cut("marie", .27, 1.62, 1.45, floor=False, sway=.5), title("Marie|Bolden", .66, .47, px=.20, at=.15)], dim=.25, crop=(.06, 0, .94, .92))
shot("Her father is a mail", "mail", "right", [air("petals", colors=[CORAL, GOLD], n=16)])
shot("She is Black", "apart", "left", [air(n=26)], zoom=1.22, focus=(0, .25), amount=1.0)
shot("Cleveland's answer was simple", "curtain", "in", [beam(.5, .93, r=.3, dark=.35), dict(k="row", imgs=["girls#0", "boys#0", "girls#3"], x0=.17, x1=.37, y=.92, h=.56, at=.9, gap=.16), dict(k="row", imgs=["girls#2", "boys#1", "girls#4"], x0=.63, x1=.83, y=.92, h=.56, at=1.1, gap=.16), cut("marie", .5, .95, .70, enter="pop"), title("She earned her place.", .5, .13, px=.105, at="She earned her place")], crop=(.06, 0, .94, .92))
shot("If you don't like it", "door", "in+", [title("go home.", .27, .62, px=.15, at="go home", wide=.5)])

# ---- 2. Title
shot("Everybody will tell you", "curtain", "in", [title("the first National|Spelling Bee", .5, .22, px=.115, at="Everybody will tell", late=.5, out="wasn't"), drop("1925", at="nineteen twenty-five", px=.38, y=.76, gap=.10, out="It wasn't", exit="fall"), drop("1908", at="wasn't", late=.55, px=.46, y=.62, gap=.10, face=GOLD, back=INK), tag("BEFORE THE BEE", .5, .78, px=.05, at="wasn't", late=1.1)], turn=A, dim=.3, crop=(.06, 0, .94, .92))

# ---- 3. Where bees come from
shot("Quick, because you need it", "hills", "right", [cut("book", .33, .74, .46, enter="drop", at=.35, sway=1.6), cut("bee", .67, .66, .34, enter="drop", at="Two things", sway=2.4), air("sparks", x=.67, y=.45, at="things made", n=24)], turn=A)
shot("First, a book", "webster", "in", [photo("webster.jpg", x=.77, y=.46, w=.30, at="Noah Webster", crop=(.12, .06, .95, .80)), tag("Noah Webster", .77, .86, at="Noah Webster", face=GOLD), credit("Portrait by James Herring, 1833 · National Portrait Gallery, Smithsonian", .955)], focus=(.35, 0))
shot("Kids called it the blue-backed", "bets", "in", [cut("book", .5, .86, .72, enter="pop", sway=1.2), tag("the blue-backed speller", .5, .87, px=.052, at=.5)], dim=.45)
shot("sold tens of millions", "wagon", "right", [cut("book", .20, 1.0, .15, enter="drop", at=.3), cut("book", .33, .97, .11, enter="drop", at=.7), cut("book", .11, .93, .10, enter="drop", at=1.0), tag("tens of millions of copies", .30, .10, px=.05, face=GOLD, at=.4)])
shot("Webster wanted American", "hills", "left", [cut("boys#0", .30, .95, .56, at=.15, out="Colour loses", exit="fall"), cut("girls#3", .70, .95, .56, at=.35, out="Colour loses", exit="fall"), title("spell differently", .5, .25, px=.14, at="spell differently", out="Colour loses"), dict(k="morph", w="COLOUR", to="COLOR", y=.44, px=.24, at="Colour loses", turn="U"), dict(k="morph", w="CENTRE", to="CENTER", y=.83, px=.24, at="Centre flips", turn="to center")])
shot("American spelling was", "hills", "in", [dict(k="map", face=GOLD), title("a deliberate act", .5, .5, px=.13, at="a deliberate act")])
shot("Second, the word bee", "hills", "right", [drop("BEE", at=.7, px=.36, y=.62, face=GOLD, back=INK), cut("bee", -.12, .40, .30, enter="none", to=(.80, .42), over=2.2, sway=5), cut("bee", .80, .42, .30, enter="none", at="nothing to do with", to=(1.3, -.2), over=1.2, sway=5)][:2])
shot("In early America", "quilt", "in", [air(n=30), tag("a quilting bee", .5, .88, at="a quilting bee", face=GOLD)], crop=(.09, .10, .91, .92))
shot("a husking bee", "husk", "in", [tag("a husking bee", .5, .88, face=GOLD), air("petals", colors=[GOLD, "#d99a2b"], n=18)], crop=(.10, .10, .90, .92))
shot("A spelling bee was a night out", "schoolnight", "in", [air("snow"), cut("sleigh", 1.25, .98, .30, enter="none", to=(.35, 1.0), over=6, hop=1.8, sway=.5), tag("a spelling bee", .30, .10, at=.3, px=.052, face=GOLD)])
shot("You packed the schoolhouse", "schoolbee", "in+", [air(n=30)], focus=(-.1, .1))
shot("There was betting", "bets", "in+", [cut("coin", .40, .60, .09, enter="drop", at=.1, floor=False), cut("coin", .52, .63, .09, enter="drop", at=.45, floor=False), cut("coin", .46, .66, .09, enter="drop", at=.8, floor=False)])
shot("So spelling in public", "schoolbee", "out", [air(n=30)], focus=(-.1, .1))
shot("What nobody had done", "hills", "in", [dict(k="map", face=NIGHT, lights=420, over=2.4)])

# ---- 4. 1908
shot("Until the summer", "cleveland", "left", [cut("car", 1.2, 1.02, .36, enter="none", to=(.30, 1.02), over=5, sway=.5, hop=3), title("1908", .5, .30, px=.30, at="nineteen oh eight", face=GOLD, back=INK)], turn=A, crop=(.03, .02, .97, .96))
shot("The National Education", "teachers", "up", [air("petals", colors=[CREAM, GOLD], n=14)])
shot("between teams of", "hills", "in", [dict(k="map", pins=[("Cleveland", *CLE, .5), ("New Orleans", *NOL, 1.2)], face=NIGHT, lights=90, over=2)])
shot("The venue is the Hippodrome", "stage", "up", [air(), title("29 June 1908", .5, .45, px=.16, at="The date is", face=GOLD, back=INK)])
shot("It is a team", "teams", "in+", [air(n=30)])
shot("And when the spelling is finished", "stage", "in", [dict(k="row", imgs=["girls#0", "boys#0", "girls#4", "marie", "girls#2", "boys#1", "girls#1"], x0=.12, x1=.88, y=.93, h=.50, gap=.08, leave={0: 1.9, 6: 2.4, 2: 3.0, 5: 3.5, 1: 4.1, 4: 4.6}), tag("no mistakes at all", .5, .10, at="no mistakes at all", px=.055, face=GOLD)], crop=ST)
shot("Marie Bolden", "curtain", "in", [air("sparks", n=46, x=.5, y=.5), cut("marie", .72, 1.62, 1.45, floor=False, sway=.5), title("Marie|Bolden", .33, .42, px=.20, face=GOLD, back=INK), tag("thirteen years old", .33, .69, at="Thirteen years old")], crop=(.06, 0, .94, .92), dim=.2)
shot("Cleveland takes the team", "curtain", "in", [beam(.5, .94, r=.26, dark=.4), cut("marie", .5, .95, .80, enter="none", out="gold medal"), cut("marie-medal", .5, .95, .80, enter="fade", at="gold medal"), air("confetti", at="gold medal", n=130), tag("individual champion, 1908", .5, .06, at="Marie is named", px=.05)], crop=(.06, 0, .94, .92))
shot("Now understand what that meant", "doors", "right", [], amount=.8)
shot("A Black teenager", "behind", "in+", [air(n=70)])
shot("in front of teams", "apart", "in", [air(n=24)], zoom=1.45, focus=(.55, .3))
shot("Newspapers carried it", "newsboys", "up", [air("sheets", n=20)])
shot("For a lot of Black", "family", "in", [air(n=30)])
shot("Guinness World Records", "curtain", "in", [title("the first nationwide|spelling bee", .5, .47, px=.15, at="the first nationwide", face=GOLD, back=INK), tag("recognised by Guinness World Records", .5, .76, at=.3)], dim=.3, crop=(.06, 0, .94, .92))
shot("And her gold medal", "curtain", "in", [cut("medal", .5, .80, .66, enter="drop", sway=2.2, out="Nobody knows where", exit="up"), beam(.5, .95, dark=.6), dict(k="ghost", y=.53, r=.22, at="Nobody knows where")], dim=.45, crop=(.06, 0, .94, .92))
shot("It was lost somewhere", "attic", "in+", [air(n=80)], focus=(.25, .3))
shot("People have gone looking", "archive", "in", [air(n=60)])
shot("It has never been found", "hills", "hold", [dict(k="ghost", y=.52, r=.24)], dim=.45)

# ---- 5. Why 1925 still matters
shot("So why does everyone say", "hills", "in", [drop("1925", at="nineteen twenty-five", late=-.75, px=.42, y=.62, gap=.09)], turn=A)
shot("Because nineteen oh eight didn't", "chairs", "out", [air(n=30)])
shot("What began in nineteen twenty-five", "museum", "in", [title("never stopped", .5, .42, px=.15, at="never stopped", face=GOLD, back=INK), air(n=40)])
shot("And it started, of all things", "press", "in", [air("sheets", n=18)])
shot("The Louisville Courier-Journal", "newsroom", "in+", [tag("Louisville, Kentucky", .5, .88, at=.5)], crop=(.04, .06, .96, .95))
shot("invite newspapers in other", "hills", "in", [dict(k="map", pins=[("Louisville", *LOU, .1)], face=NIGHT, lights=300, over=3.6)])
shot("It's clever", "stand", "right", [air("sheets", n=8)])
shot("because radio had just", "radio", "in", [air(n=36)])
shot("Nine newspapers said yes", "press", "left", [dict(k="row", imgs=["paper"] * 9, x0=.10, x1=.90, y=.62, h=.20, gap=.10, enter="drop"), title("nine newspapers", .5, .80, px=.12, at=.5, face=GOLD, back=INK)], dim=.5)
shot("More than two million", "crowd", "out", [dict(k="count", to=2000000, over=2.0, px=.27, y=.45), tag("children entered", .5, .66, at=.6, px=.055)], dim=.25, alive=4.0, crop=(.06, .04, .94, .96))
shot("Nine made it to Washington", "train", "right", [air("steam", x=.42, y=.42), title("nine", .5, .80, px=.26, face=GOLD, back=INK)])

# ---- 6. The 1925 final
shot("The seventeenth of June", "museum", "up", [tag("Washington, D.C.", .07, .10, align="left", px=.058, at=2.2), tag("17 June 1925", .07, .215, align="left", px=.042, face=GOLD, at=.6), air(n=46)], turn=A)
shot("Six girls, three boys", "museum", "in", [dict(k="row", imgs=NINE, x0=.115, x1=.885, y=.95, h=.46, gap=.10)])
shot("most of them have never", "train", "left", [air("steam", x=.42, y=.42), cut("train", 1.5, .99, .24, enter="none", to=(-.3, .99), over=7, floor=False, sway=.15)])
shot("Before it starts", "coolidge", "in", [air("petals", colors=[CORAL, CREAM], n=14)])
shot("Calvin Coolidge shakes", "coolidge", "in+", [photo("coolidge.jpg", x=.76, y=.46, w=.30, crop=(.08, .05, .92, .93)), tag("President Calvin Coolidge", .76, .87, at=.3, face=GOLD), credit("Photograph by Doris Ulmann, c. 1924 · National Portrait Gallery, Smithsonian", .955)], focus=(-.4, 0))
shot("Then they're walked back in", "museum", "right", [dict(k="row", imgs=NINE, x0=.115, x1=.885, y=.95, h=.46, gap=.05, enter="walk")])
shot("It runs an hour and a half", "museum", "in", [
    beam(.10, .95, r=.13, at="Edna Stover", dark=.35), beam(.40, .95, r=.13, at="Frank Neuhauser", dark=0),
    dict(k="row", imgs=NINE, x0=.115, x1=.885, y=.95, h=.46, gap=.0, enter="none", leave={1: 1.7, 8: 2.0, 4: 2.35, 6: 2.7, 2: 3.0, 7: 3.35, 5: 3.7}),
    tag("Edna Stover", .10 + .02, .30, at="Edna Stover", px=.046, align="left"), tag("Trenton, New Jersey", .12, .39, at="Trenton", px=.034, face=GOLD, align="left"),
    tag("Frank Neuhauser", .47, .30, at="Frank Neuhauser", px=.046, align="left"), tag("Louisville, Kentucky", .47, .39, at="Louisville, Kentucky", px=.034, face=GOLD, align="left")])
shot("The word is gladiolus", "museum", "in", [drop("GLADIOLUS", at="gladiolus", px=.27, y=.56, gap=.07)], dim=.55)
shot("Latin", "sword", "up", [cut("glad", .32, 1.02, .92, sway=1.4), cut("sword2", .68, .86, .70, enter="drop", at="little sword", sway=1.6), tag("little sword", .68, .90, at="little sword", px=.055, face=GOLD)])
shot("Edna goes first", "museum", "in", [cut("edna", .5, 1.0, .46), drop("GLADIOLUS", px=.25, y=.36, gap=.06, wrong=(4, "Y"), wrong_at="Y where", snap=3.45)], dim=.5)
shot("She sits down", "chairs", "in", [cut("edna", .26, .97, .66, enter="none", dark=.25, fade_dark=True), dict(k="count", to=250, pre="$", over=.8, px=.27, x=.64, y=.33, at="Two hundred and fifty"), tag("second in the country", .64, .53, at="second in the country")], focus=(0, .3))
shot("And now the same word", "museum", "in", [cut("frank", .5, .96, .62, enter="walk", side="right", over=1.8), beam(.5, .96, r=.2, dark=.5)])
shot("Here's the thing", "garden", "in", [air("petals", colors=[CORAL, GOLD, "#8a4f86"], n=20)], crop=(.07, .02, .97, .92), focus=(.2, -.2))
shot("Of all nine children", "hills", "in", [dict(k="row", imgs=["glad"] * 7, x0=.08, x1=.92, y=1.05, h=.70, gap=.16), cut("frank", .5, .98, .56, at=.2), air("petals", colors=[CORAL, GOLD], n=16)])
shot("with his hands", "museum", "in", [cut("frank", .5, 1.02, .50, enter="none"), drop("GLADIOLUS", px=.27, y=.38, sync=True, face=GOLD, back=INK), beam(.5, 1.0, r=.22, dark=.45)], dim=.35)
shot("Champion of the United States", "stage", "in", [air("confetti", n=190), cut("frank-win", .5, .95, .66), title("Champion of the|United States", .5, .19, px=.105, face=GOLD, back=INK)], crop=ST)
shot("Five hundred dollars", "curtain", "in", [dict(k="coins", n=90, y=.97), dict(k="count", to=500, pre="$", px=.34, y=.30, over=1.2)], dim=.35, crop=(.06, 0, .94, .92))
shot("And when he got home", "parade", "right", [air("confetti", n=170)], crop=(.05, .02, .95, .98))

# ---- 7. What happened to Frank
shot("He grew up", "patent", "in", [tag("engineering, 1934", .30, .12, at="Engineering degree"), tag("law, 1940", .30, .22, at="law degree", face=GOLD)], turn=A, crop=(.04, .02, .92, .94))
shot("And then he became a patent", "invent", "in", [air(n=40)], crop=(.05, .06, .95, .95))
shot("Get one wrong", "invent", "right", [air(n=40)], crop=(.05, .06, .95, .95), zoom=1.3, focus=(0, .3))
shot("He did it for nearly fifty", "patent", "right", [dict(k="count", to=50, px=.40, y=.42, over=1.8), tag("nearly fifty years", .5, .70, at=.5, px=.05)], dim=.4, crop=(.04, .02, .92, .94))
shot("He kept coming back", "oldhall", "in", [air(n=30)], crop=(.04, .02, .96, .96))
shot("Frank Neuhauser died", "hills", "in", [title("1913 – 2011", .5, .42, px=.19, at=.6), tag("Frank Neuhauser, aged ninety-seven", .5, .64, at="ninety-seven", face=GOLD)])
shot("And into his nineties", "oldgarden", "in", [air("petals", colors=[CORAL, GOLD, PLUM], n=26)], crop=(.08, .06, .92, .94))

# ---- 8. 1926
shot("Watch how fast it grows", "museum", "out", [dict(k="row", imgs=["boys#1", "girls#3", "girls#0", "boys#0", "girls#4", "girls#1", "boys#1", "girls#2", "girls#0", "boys#0", "girls#3", "girls#4", "boys#1", "girls#1", "boys#0", "girls#2"], x0=.04, x1=.96, y=.70, h=.25, gap=.05, at="becomes twenty-five"), dict(k="row", imgs=NINE, x0=.10, x1=.90, y=.97, h=.40, gap=.05), dict(k="count", to=25, **{"from": 9}, px=.26, y=.20, over=1.4, at="nine children becomes")], turn=A)
shot("the prize doubles", "curtain", "in", [dict(k="coins", n=120, gap=.03, y=.97), dict(k="count", to=1000, **{"from": 500}, pre="$", px=.34, y=.30, over=1.6, at="to a thousand")], dim=.35, crop=(.06, 0, .94, .92))
shot("That is serious money", "kitchen", "in", [air(n=24)], crop=(.12, .10, .94, .92))
shot("The winner is Pauline", "kentucky", "in", [cut("pauline", .27, .97, .74, enter="walk", over=1.3), title("Pauline|Bell", .64, .36, px=.19), tag("thirteen, of Clarkson, Kentucky", .64, .63, at="thirteen", face=GOLD)], crop=(.02, .06, .98, .98))
shot("Her word", "curtain", "in", [drop("CERISE", at="cerise", px=.33, y=.50, face="#e03a63", back=CREAM), cut("cherries", .5, .92, .34, enter="drop", at="It means cherry")], dim=.35, crop=(.06, 0, .94, .92))
shot("Cerise is a colour", "curtain", "in", [dict(k="wash", color=CHERRY, a=.82, mode="SrcOver", over=.7), title("a colour", .5, .5, px=.24, at=.5)], crop=(.06, 0, .94, .92))
shot("A thirteen-year-old is expected", "window", "in", [air("snow", n=50)])
shot("Gladiolus came from the garden", "garden", "right", [cut("glad", .80, 1.05, .85), air("petals", colors=[CORAL, GOLD], n=16)], crop=(.07, .02, .97, .92))
shot("Cerise came from a shop", "window", "left", [cut("cherries", .20, .92, .46, enter="drop")], zoom=1.25)
shot("And hold on to one name", "hills", "in", [beam(.5, .97, r=.22, dark=.6), cut("betty", .5, .97, .72, enter="fade", dark=.93)])
shot("Second place that year", "curtain", "in", [photo("finalists-1926.jpg", x=.5, y=.47, w=.80, maxh=.66, crop=(.215, .215, .865, .80)), credit("Finalists with President Coolidge, 1926 · Library of Congress")], dim=.45, crop=(.06, 0, .94, .92))
shot("Betty Robinson", "hills", "in", [cut("betty", .28, .98, .78, enter="none"), title("Betty|Robinson", .65, .38, px=.18), tag("second place, 1926", .65, .66, at=.4, face=GOLD)])

# ---- 9. 1927
shot("nineteen twenty-seven", "ohio", "in", [title("1927", .5, .32, px=.30, face=GOLD, back=INK, out="Dean Lucas"), tag("seventeen contestants", .5, .55, at="Seventeen contestants", out="Dean Lucas"), cut("dean", .28, .97, .74, enter="walk", over=1.2, at="Dean Lucas"), title("Dean|Lucas", .64, .34, px=.19, at="Dean Lucas"), tag("thirteen, of West Salem, Ohio", .64, .61, at="thirteen", face=GOLD)], turn=A, crop=(.05, .07, .95, .95))
shot("His word", "court", "in", [drop("ABROGATE", at="abrogate", px=.28, y=.42, gap=.07), cut("gavel", .5, .95, .36, at="to repeal a law", sway=2)], dim=.3)
shot("Not a flower", "court", "right", [cut("glad", .22, .92, .62, enter="drop", out="not a colour", exit="up"), cut("cherries", .42, .70, .34, enter="drop", at="not a colour", out="A courtroom", exit="up"), cut("gavel", .72, .90, .46, at="A courtroom", sway=2)])
shot("And this is America", "protest", "in", [air("sheets", n=8)], crop=(.05, .10, .95, .97))

# ---- 10. 1928
shot("nineteen twenty-eight", "return", "in+", [title("1928", .5, .30, px=.30, face=GOLD, back=INK, out="And the girl who"), air(n=60)], turn=A)
shot("Betty Robinson", "museum", "in", [beam(.5, .97, r=.2, dark=.45), cut("betty", .5, .97, .72, enter="walk", over=1.5), tag("Betty Robinson", .5, .10, px=.06)])
shot("This time she wins", "curtain", "in", [air("confetti", n=130), photo("sanders-robinson-1928.jpg", x=.5, y=.46, w=.46, maxh=.74, crop=(.03, .05, .97, .95)), tag("Betty Robinson, 1928 champion", .5, .86, at=.4, face=GOLD), credit("Harris & Ewing · Library of Congress", .955)], dim=.4, crop=(.06, 0, .94, .92))
shot("Her word", "hills", "in", [*[cut("book", x, .72, .38, enter="drop", at="Ask three", late=i * .25, out="some say knack", exit="up", sway=1.6) for i, x in enumerate((.25, .5, .75))], drop("KNACK", at="knack", px=.25, y=.42), drop("ALBUMEN", at="albumen", px=.25, y=.80, face=GOLD, back=INK)])
shot("Back then", "museum", "in", [cut("betty", .5, 1.02, .50), drop("KNACK", at="knack", px=.27, y=.38, out="Then albumen"), drop("ALBUMEN", at="Then albumen", px=.27, y=.38, face=GOLD, back=INK)], dim=.4)
shot("the white of an egg", "egg", "in", [air(n=30)], crop=(.09, .04, .93, .96))

# ---- 11. What happened to them
shot("So what became of them", "chairs", "hold", [air(n=26)], turn=A)
shot("Marie Bolden, Pauline Bell", "stage", "in", [cut("marie", .17, .94, .60), cut("pauline", .39, .94, .55, at="Pauline Bell"), cut("dean", .61, .94, .55, at="Dean Lucas"), cut("betty", .83, .94, .55, at="Betty Robinson"),
    tag("Marie Bolden, 1908", .17, .20, px=.030), tag("Pauline Bell, 1926", .39, .20, px=.030, at="Pauline Bell"), tag("Dean Lucas, 1927", .61, .20, px=.030, at="Dean Lucas"), tag("Betty Robinson, 1928", .83, .20, px=.030, at="Betty Robinson")], crop=ST)
shot("And then they went home", "home", "out", [air(n=30)], crop=(.05, .02, .95, .98))
shot("Marie's medal is still missing", "hills", "hold", [dict(k="ghost", y=.52, r=.24)], dim=.45)
shot("They weren't professional", "play", "right", [air(n=40)], crop=(.12, .06, .90, .96))
shot("They were ordinary kids", "stage", "in", [beam(.5, .96, r=.40, dark=.3), cut("marie", .17, .94, .60, enter="none"), cut("pauline", .39, .94, .55, enter="none"), cut("dean", .61, .94, .55, enter="none"), cut("betty", .83, .94, .55, enter="none"), air(n=70), air("confetti", at="extraordinary", n=110)], crop=ST)

# ---- 12. Close
shot("Four words", "curtain", "in", [cut("glad", .16, .82, .60, enter="drop", at="a garden flower"), cut("cherries", .39, .74, .36, enter="drop", at="a Paris"), cut("gavel", .62, .72, .32, enter="drop", at="a legal term"), cut("eggs", .85, .74, .32, enter="drop", at="the white of"),
    tag("gladiolus", .16, .86, at="a garden flower", px=.042), tag("cerise", .39, .86, at="a Paris", px=.042), tag("abrogate", .62, .86, at="a legal term", px=.042), tag("albumen", .85, .86, at="the white of", px=.042)], turn=A, dim=.3, crop=(.06, 0, .94, .92))
shot("That's not a random list", "crowd", "in", [], alive=4.0, crop=(.06, .04, .94, .96))
shot("Which is why they look easy", "hills", "in", [*[cut(n, x, .80, h, at=.1 + i * .16, out="Today you need", exit="fall") for i, (n, x, h) in enumerate((("glad", .12, .62), ("cherries", .34, .38), ("gavel", .60, .30), ("eggs", .86, .30)))], drop("GUETAPENS", at="guetapens", px=.25, y=.42, face=CORAL), drop("KNACK", at="knack", px=.25, y=.82, face=GOLD, back=INK)])
shot("The bee didn't get harder", "windows", "in", [air("snow", n=40)])
shot("And it all starts", "dawn", "in", [air(n=80), cut("marie", .47, .79, .40, enter="walk", over=2.4, near=.3)])
shot(502.1, "comb", "in", [title("Bizzing Bee", .5, .44, px=.22, at=.6, face=GOLD, back=INK), tag("bizzingbee.com", .5, .62, at=1.4, px=.058), cut("bee", .5, .30, .17, enter="fly", at=1.2, floor=False), tag("Voice, music and artwork made with AI. The photographs are real.", .5, .90, at=2.2, px=.028, font="hanken-500", rot=0, face="#d9cfe6")], turn=A)

FILM = dict(id="origins-of-the-bee", title="The First Spelling Bee Wasn't in 1925", size=(1920, 1080), fps=24, length=511.0, shots=S,
    spell=["1925", "1908", "BEE", "GLADIOLUS", "CERISE", "ABROGATE", "KNACK", "ALBUMEN", "GUETAPENS"],
    music=[dict(src="parlour.mp3", t0=0, t1=32.4), dict(src="folk.mp3", t0=32.4, t1=90.5), dict(src="parlour.mp3", t0=90.5, t1=168.4, skip=32), dict(src="jazz.mp3", t0=168.4, t1=222.2, gain=.85), dict(src="final.mp3", t0=222.2, t1=294.4),
           dict(src="garden.mp3", t0=294.4, t1=336.4), dict(src="jazz.mp3", t0=336.4, t1=434.5, skip=54, gain=.85), dict(src="garden.mp3", t0=434.5, t1=511, skip=42)])
