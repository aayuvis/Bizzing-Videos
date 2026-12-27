"""India has more than one New Year. Badge: Aaj, how it is done today.
Checked: Ugadi and Gudi Padwa are 7 April 2027 (Drik Panchang, officeholidays.com). Puthandu and Baisakhi 14 April; Vishu and Pohela Boishakh 14 or 15 by place, so the script says "the week after".
Six tastes: The Hans India. The tray at Puthandu is the kanni. Gujarati new year follows Diwali (newsonair.gov.in)."""
from kit import *
S, shot = shots(); new = lambda name, where, **k: [title(name, .5, .13, px=.068, at=.15, face=CREAM, back=PLUM, **k), tag(where, .5, .205, at=.6, px=.046)]

shot("Happy New Year", "lane", "in+", [title("India has|more than one|New Year", .5, .17, at=-1, px=.058, face=CREAM, back=PLUM), tag("Aaj: how it is done today", .5, .305, at=.8, px=.036, rot=0), air("petals", colors=[GOLD, CORAL], n=26)])
shot("India keeps many", "lane", "right", [air("petals", colors=[GOLD, CORAL], n=30), page("APRIL", 7, .30, .24, w=.32, at="different days"), page("APRIL", 14, .70, .27, w=.32, at="different days", late=.3, band=GOLD)])
shot("This year, the seventh", "pachadi", "in", [page("APRIL", 7, .5, .255, w=.31, at="seventh of April"), title("Ugadi", .5, .085, at="Ugadi", px=.075, face=CREAM, back=PLUM)])
shot("it starts with six", "pachadi", "hold", [title("6 tastes", .5, .10, at="six tastes", px=.08, face=CREAM, back=PLUM)] + [tag(w, x, y, at=w, px=.048, face=GOLD if i % 2 else CREAM) for i, (w, x, y) in enumerate((("sweet", .16, .195), ("sour", .85, .195), ("salty", .85, .392), ("spicy", .16, .392), ("bitter", .16, .60), ("astringent", .80, .60)))], zoom=1.0)
shot("That same morning", "gudi", "up", [title("Gudi|Padwa", .27, .655, px=.055, at="It's Gudi", wide=.5, face=CREAM, back=PLUM), tag("Maharashtra", .75, .085, at="in Maharashtra", px=.046)] + [air("petals", colors=[GOLD, CORAL], n=20)])
shot("The week after", "baisakhi", "in", new("Baisakhi", "Punjab"), alive=5)
shot("It's Puthandu", "puthandu", "in", new("Puthandu", "Tamil homes"), focus=(.4, 0))
shot("It's Vishu", "konna", "in", new("Vishu", "Kerala"))
shot("Bihu in Assam", "bihu", "in", new("Bihu", "Assam"), alive=4)
shot("And Pohela", "bengal", "in", new("Pohela Boishakh", "Bengal"))
shot("And many Gujarati", "gujarat", "in", new("Bestu Varas", "Gujarati homes, just after Diwali") + [air("dust", n=60)])
shot("So which one", "lane", "in", [title("Which one|is real?", .5, .18, px=.075, out="All of them", face=CREAM, back=PLUM), title("All of|them!", .5, .19, at="All of them", px=.10, face=CREAM, back=PLUM), air("confetti", n=110)])
shot("Ask at home", "jhoola", "in", [title("When does yours|begin?", .5, .15, at="When does", px=.06, face=CREAM, back=PLUM)])
FILM = film("more-than-one-new-year", "India has more than one New Year", S, 72.5, "utsav.mp3", last="Happy|New Year!")
