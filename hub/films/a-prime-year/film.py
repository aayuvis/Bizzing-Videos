"""2027 is a prime year. Every pile and every leftover on screen is worked out by engine/props.py, not typed.
Checked: 2017, 2027 and 2029 are prime and nothing between 2017 and 2027 is. The twin prime question was still open in December 2026 (Science News)."""
from kit import *
N = 2027; prime = lambda n: n > 1 and all(n % i for i in range(2, int(n ** .5) + 1)); over = lambda d: f"{N % d} left over"
assert [y for y in range(2016, 2030) if prime(y)] == [2017, 2027, 2029]
pairs = [(a, a + 2) for a in range(3, 80) if prime(a) and prime(a + 2)]
KIDS = [f"kids#{i}" for i in range(5)] + ["girls#0", "boys#0", "girls#3", "boys#1", "girls#4", "girls#1"]
S, shot = shots(); share = lambda *steps, **k: prop("share", n=N, steps=list(steps), over=.9, **k)
def friends(d, cue, last, h=.17):      # d friends, each under their own pile
    w = .86 / (d + (d - 1) * .22); x = .07 + w / 2; shot(cue, "party", "hold", [share((.15, d), frm=last), row(KIDS[:d], .735, h, x0=x, x1=1 - x, gap=.03, enter="pop"), tag(over(d), .5, .045, at=1.15, px=.062, face=CORAL, ink=CREAM)], dim=.45)

shot("Here's a secret", "fireworks", "in", [share(), air("confetti", n=60)], dim=.45)
shot("Try it", "party", "in", [share((.35, 1), frm="word"), tag(f"{N:,} cookies", .5, .64, at=.9, px=.07)], dim=.45)
friends(2, "Two friends", 1); friends(3, "Three friends", 2); friends(5, "Five friends", 3); friends(7, "Seven", 5, .15); friends(11, "Eleven", 7, .12)
shot("Keep going", "party", "hold", [share((.1, 13), (1.0, 17), (1.9, 19), (2.8, 23), frm=11), title("Never even.", .5, .68, at="never comes", px=.06)], dim=.5)
shot("There are only two ways", "party", "in", [title("Only|2 ways", .5, .34, px=.12), air()], dim=.35)
shot("One person gets", "party", "in", [share((.05, 1), frm="each"), cut("kids#4", .5, .735, .19, enter="pop", hop=1.4)], dim=.45)
shot("Or, two thousand", "party", "in", [share((.1, "each"), frm=1), tag("one each", .5, .055, at=1.6, px=.062)], dim=.55)
shot("A number like that", "fireworks", "in", [drop("PRIME", at="prime", px=.16, y=.40, gap=.07, face=GOLD, back=INK), tag("only 1 and itself divide it", .5, .52, at="prime", late=.6, px=.048)], dim=.3)
shot("The last prime year", "fireworks", "in", [page("prime year", 2017, .5, .36, w=.5, at="twenty seventeen"), air()], dim=.45)
shot("So if you're eight", "fireworks", "in", [page("prime year", 2017, .27, .27, w=.36, enter="none"), page("prime year", 2027, .66, .33, w=.5, at=.5, band=GOLD), row(["kids#2", "kids#0", "kids#3"], .75, .24, x0=.24, x1=.76, at=.9)], dim=.2)
shot("And this year has a twin", "party", "in", [cut("twins", .5, .98, .62, enter="pop"), page("this year", 2027, .27, .22, w=.38, at="twin"), page("its twin", 2029, .73, .22, w=.38, at="Twenty twenty-nine", band=GOLD)], dim=.2)
shot("Two primes", "party", "in", [page("prime", 2027, .21, .34, w=.34), page("not prime", 2028, .5, .36, w=.25, at="one number", faded=True), page("prime", 2029, .79, .34, w=.34, at=.3, band=GOLD), title("Twin primes", .5, .60, at="twin primes", px=.07)], dim=.3)
shot("Do the twins ever", "train", "up", [tag(f"{a} and {b}", .30 + .40 * (i % 2), .64 - i * .068, at=.1 + i * .22, px=.062 - i * .003, face=GOLD if i % 2 else CREAM) for i, (a, b) in enumerate(pairs[:7])], dim=.35)
shot("Nobody knows", "train", "right", [title("Nobody|knows.", .5, .22, px=.11), air()], dim=.15)
shot("Maybe you will", "fireworks", "in", [row(["kids#0", "kids#1", "kids#2", "kids#4"], .75, .28, x0=.15, x1=.85, hop=1), title("Happy|prime year!", .5, .24, at="Happy", px=.09), air("confetti", n=150)])
FILM = film("a-prime-year", "2027 is a prime year", S, 62.3, "play.mp3", last="Can you|work it out?")
