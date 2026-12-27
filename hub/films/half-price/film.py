"""You saved 50%. So where did it go? One coin is one dollar, and engine/props.py counts them.
No real shop, brand or price, and no advice: it asks one question."""
from kit import *
S, shot = shots(); jar = lambda n, x=.5, **k: prop("jar", n=n, x=x, **k); FULL, NOW = 40, 20; assert NOW * 2 == FULL
sign = lambda t, **k: title(t, .5, .15, px=.066, face=CREAM, back=CORAL, wide=.6, **k)

shot("Half price", "shop", "in", [sign("HALF PRICE", at=-1), cut("hat", .5, .60, .30, enter="drop"), tag(f"You save ${FULL - NOW}!", .5, .63, at="saved twenty", px=.07, face=GOLD)])
shot("So, where is it", "bedroom", "in", [title("So where|is it?", .5, .20, px=.09), cut("mia#1", .5, .735, .42, enter="pop")])
shot("Look in your pocket", "bedroom", "in+", [cut("mia#0", .5, .78, .54, enter="none"), tag("not there", .5, .14, at="Not there", px=.075)])
shot("Look in your jar", "bedroom", "in", [jar(NOW), tag("not there either", .5, .16, at="Not there either", px=.065)], dim=.2)
shot("Let's go back", "shop", "in", [cut("hat", .5, .575, .30, enter="pop"), tag(f"${FULL}", .5, .60, at="forty dollars", px=.12, out="Now it's twenty"), sign("HALF PRICE", at="Now it's twenty"), tag(f"${NOW}", .5, .60, at="Now it's twenty", late=.3, px=.12, face=GOLD)])
shot("Say you had forty", "bedroom", "hold", [jar(FULL, .42, leave=(FULL - NOW, "You buy")), cut("hat", .82, .30, .15, enter="drop", at="You buy", late=1.0)], dim=.25)
shot("So the twenty dollars", "bedroom", "hold", [jar(NOW, .5, fall=False), title("It didn't come.|It left.", .5, .15, at="It left", px=.062)], dim=.25)
shot("The sign says save", "shop", "in", [sign("SAVE!", at="save")])
shot("But real saving", "bedroom", "in", [jar(NOW, .5, fall=False), title("Money that|stays", .5, .16, at="money that stays", px=.075)], dim=.25)
shot("Is a sale a bad thing", "shop", "in", [sign("SALE"), cut("mia#1", .5, .78, .44, enter="pop")])
shot("If you needed a hat", "bedroom", "in", [jar(NOW, .30, coin=.062), cut("mia#2", .74, .76, .44, enter="pop"), dict(cut("hat", .742, .400, .128, enter="drop", at="You get your hat"), hang=False), title("Needed it?|Great!", .5, .13, at="half price is great", px=.065)], dim=.1)
shot("But if you only bought", "shop", "in", [sign("HALF PRICE"), title(f"Saved ${NOW}", .5, .36, at="you didn't save", px=.085, out="You spent"), title(f"Spent ${NOW}", .5, .36, at="You spent", px=.10, face=CORAL, back=CREAM)], dim=.35)
shot("So next time", "shop", "in+", [sign("SALE"), cut("mia#1", .5, .78, .44, enter="none")])
shot("Would I want this", "hills", "in", [title("Would I|want this if|it wasn't|on sale?", .5, .34, px=.075), air()], quiet=True)
FILM = film("half-price", "You saved 50%. So where did it go?", S, 54.0, "shop.mp3", last="Ask it|next time")
