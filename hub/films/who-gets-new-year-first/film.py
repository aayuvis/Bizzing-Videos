"""Who gets New Year first? The globe is Natural Earth's real coastline with no borders, and its real date line.
Checked: Kiribati's Line Islands are UTC+14, Samoa +13, American Samoa -11 (timeanddate.com). Samoa had no Friday 30 December 2011 (EarthSky, NBC News). 1 January 2027 is a Friday."""
import datetime
from kit import *
assert datetime.date(2011, 12, 30).weekday() == 4 and datetime.date(2027, 1, 1).weekday() == 4
S, shot = shots(); globe = lambda path, **k: prop("globe", path=path, **k); isles = lambda **k: prop("isles", **k)

shot("While you wait", "hills", "hold", [globe([(.4, 172, -8, 13.6, .43), (6, 142, 4, 7.6, .43)], y=.47, enter=False), title("Who gets|New Year first?", .5, .15, at=-1, px=.062)])
shot("The first people", "atoll", "in", [air("sparks", x=.5, y=.25, n=40), tag("Kiribati", .5, .17, at="Kiribati", px=.10), tag("say it KIRR-i-bass", .5, .27, at="Kiribati", late=.7, px=.05, face=GOLD)])
shot("Then midnight rolls", "hills", "hold", [globe([(0, 184, 2, 13, .43), ("New Zealand", 176, -14, 11.2, .43), ("Japan", 140, 12, 8.6, .43), ("India", 82, 14, 4.6, .43), ("Egypt", 32, 16, 1.6, .43), ("London", 2, 26, -.6, .43), ("New York", -72, 24, -5.4, .43), ("Los Angeles", -116, 22, -8.6, .43)], y=.42, enter=False, sweep=True, pins=[("New Zealand", "New Zealand", 174.8, -41.3), ("Japan", "Japan", 139.7, 35.7), ("India", "India", 78, 22), ("Egypt", "Egypt", 31.2, 30), ("London", "London", 0, 51.5), ("New York", "New York", -74, 40.7), ("Los Angeles", "Los Angeles", -118.2, 34)])])
shot("It takes more than a day", "hills", "hold", [globe([(0, -116, 22, -8.6, .43), ("American Samoa", -168, -6, -11.7, .43)], y=.42, enter=False, sweep=True, pins=[("American Samoa", "American Samoa", -170.7, -14.3)]), tag("25 hours from first to last", .5, .135, at=.9, px=.052)])
shot("Now look next door", "hills", "hold", [isles(), tag("Samoa", .27, .255, at="This is Samoa", px=.07), tag("American Samoa", .73, .56, at=.2, px=.055), dict(cut("plane", .30, .405, .055, enter="fade", at="short flight", flip=True, floor=False), to=(.79, .435), over=2.2), tag("1 January", .30, .105, at="whole day ahead", px=.058, face=GOLD), tag("31 December", .62, .665, at="whole day ahead", late=.35, px=.058)])
shot("Here's why", "hills", "hold", [globe([(0, 192, 8, 0, .43), (9, 178, 4, 0, .43)], y=.44, enter=False, front=False, line="There's a line", line_over=2.2), title("International|Date Line", .5, .125, at="International", px=.055), tag("tomorrow", .25, .47, at="one day meets", px=.056, face=GOLD), tag("today", .76, .47, at="the next", px=.056)])
shot("And it isn't straight", "hills", "hold", [globe([(0, -178, 4, 0, .43), (1.5, -170, -3, 0, 1.0), (6, -166, -4, 0, 1.12)], y=.42, enter=False, front=False, line=-9, keep=True, px=.048, pins=[("It bends", "Kiribati", -157.4, 1.9), ("neighbours", "Samoa", -172.1, -13.8)])])
shot("In twenty eleven", "hills", "hold", [isles(hop="hopped across"), tag("Samoa", .27, .255, at=0, px=.07), title("2011", .33, .16, px=.10)])
shot("People went to bed", "fale", "in", [page("DEC 2011", "Thu 29", .23, .25, w=.29, at="Thursday", tall=.24), page("DEC 2011", "Fri 30", .5, .27, w=.29, at="Thursday", late=.25, out="no Friday", tall=.24), page("DEC 2011", "Sat 31", .77, .25, w=.29, at="Saturday", band=GOLD, tall=.24)])
shot("So if one New Year", "atoll", "in+", [air("confetti", n=150), title("Party|number 1", .5, .17, at="party in Samoa", px=.075)])
shot("Then take a short flight", "hills", "hold", [isles(), tag("Samoa", .27, .255, at=0, px=.07), tag("American Samoa", .73, .56, at=0, px=.055), dict(cut("plane", .27, .405, .06, enter="none", flip=True, floor=False), to=(.80, .435), over=1.6)])
shot("and do it all over again", "fireworks", "in", [air("confetti", n=170), title("Party|number 2!", .5, .30, px=.09)], dim=.15)
FILM = film("who-gets-new-year-first", "Who gets New Year first?", S, 59.4, "isles.mp3", last="Happy|New Year!")
