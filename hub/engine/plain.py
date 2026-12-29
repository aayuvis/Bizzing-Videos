#!/usr/bin/env python3
"""Does a script sound like a person telling a story? Refuses the habits that make one sound machine-written.

    plain.py script.txt [more files]      also works on a card.json (title, desc, caption)

It can only catch habits it knows. Read the script out loud as well: if you wouldn't say it to a child at the table, change it.
"""
import json, re, sys
RULES = [
    (r"[—–]|;", "a dash or semicolon: nobody says one"),
    (r"\b(not|n't) (just|only|merely)\b[^.?!]{0,60}\b(it|he|she|they|but)\b", "'not just X, but Y'"),
    (r"\b(isn't|wasn't|aren't|weren't)\b[^.?!]{1,40}[.,] (It|He|She|They|it|he|she|they)('s| is| was|'re| were)\b", "'it isn't X, it's Y'"),
    (r"\?\s+(\S+\s?){1,4}[.!](?=\s|$)", "a question answered with a scrap ('And spelling? Exactly the same way.')"),
    (r"(?i)\b(here's the thing|here's the (puzzle|twist|catch)|turns out|little did|but that's not all|the rest is history|and that made all the difference|what happened next|the best part|plot twist)\b", "a stock storytelling phrase"),
    (r"(?i)\b(unlock|journey|testament|delve|tapestry|embark|remarkable|incredible|extraordinary|truly|simply|quietly|game[- ]chang\w+|spark(ed|s)? (a|an|his|her|the)|dream big|believe in yourself|the power of|never give up)\b", "a poster word"),
    (r"\b([Ii]magine|[Pp]icture this|Meet [A-Z])", "'Imagine...' or 'Meet...'"),
]
def faults(text):
    out = [f"{why}: “{m.group(0).strip()[:70]}”" for rx, why in RULES for m in re.finditer(rx, text)]; S = [s.strip() for s in re.findall(r"[^.!?]+[.!?]+", re.sub(r"\b([A-Z])\.(?= )|(?<=\d)\.(?=\d)", r"\1", text)) if s.strip()]; n = [len(s.split()) for s in S]
    if S:
        q = sum(s.endswith("?") for s in S); short = [s for s, k in zip(S, n) if k <= 3]
        long = max(1, sum(n) / 160)     # the limits below are for a Short; a lesson of ten minutes gets them once for every minute, and may ask the child things
        if q > max(1, long): out.append(f"{q} questions: one a minute is plenty")
        if len(short) > 2 * long: out.append("chopped into scraps: " + " / ".join(short[:5]))
        if len(S) > 5 and max(n) - min(n) < 9: out.append("every sentence is about as long as the next")
        if len(S) > 5 and sum(n) / len(S) < 9.5: out.append(f"sentences average {sum(n) / len(S):.1f} words: join some up, the way people talk")
        if sum(s.endswith("!") for s in S) > 2: out.append("more than two exclamation marks")
        if sum(bool(re.match(r"(So|And|But)\b", s)) for s in S) > max(2, len(S) // 4): out.append("too many sentences start with So, And or But")
        if re.match(r"(So|And|Now)\b", S[-1]) or n[-1] <= 4: out.append(f"it ends on a slogan: “{S[-1]}”")
    return out
def of(path):
    t = open(path, encoding="utf8").read()
    if not path.endswith(".json"): return faults(t)
    d = json.loads(t); return [f for k in ("title", "caption") for f in faults(d[k]) if "average" not in f] + faults(re.split(r"\n\n(?:Like the video\?|Aaj:|Itihaas:|Katha:)", d["desc"])[0])
if __name__ == "__main__":
    bad = {p: of(p) for p in sys.argv[1:]}
    for p, b in bad.items(): print(p, "reads fine" if not b else "".join("\n  - " + x for x in b))
    sys.exit(any(bad.values()))
