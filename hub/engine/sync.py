#!/usr/bin/env python3
"""Do the pictures follow the voice? Listens to the finished video and compares every word with the time the pictures use.

    sync.py FOLDER          exits with an error if they drift apart
"""
import difflib, json, os, statistics as st, subprocess as sp, sys, tempfile
import words as W
def compare(ws, got):
    a, b = [W.key(x["w"]) for x in ws], [W.key(g[0]) for g in got]; out = []
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        if n > 1: out += [(ws[i + q]["t"], got[j + q][1] - ws[i + q]["t"], ws[i + q]["w"]) for q in range(n)]
    return out
def check(folder, video=None, most=150):
    """Returns what is wrong in plain words, or an empty list. A long film is heard in two parts: its start and its end."""
    folder = os.path.abspath(folder); video = video or os.path.join(folder, "build", os.path.basename(folder) + ".mp4"); ws = json.load(open(os.path.join(folder, "words.json"))); end = ws[-1]["t"] + 3; bad = []
    for a, b in ([(0, end)] if end <= most else [(0, most / 2), (end - most / 2, end)]):
        with tempfile.NamedTemporaryFile(suffix=".wav") as f:
            sp.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", video, "-ac", "1", "-ar", "16000", f.name], check=True); got, _ = W.heard(f.name, " ".join(sorted({w["w"].strip(".,?!") for w in ws if w["w"][0].isupper()}))[:600])
        part = [w for w in ws if a <= w["t"] <= b]; r = compare(part, [(w, x + a, y + a) for w, x, y in W.unpack(got)])
        if len(r) < .7 * len(part): bad.append(f"only {len(r)} of {len(part)} words were recognised between {a:.0f}s and {b:.0f}s"); continue
        for i in range(0, len(r) - 7, 4):       # eight words in a row that are all late or all early is drift, one odd word is not
            m = st.median(x[1] for x in r[i:i + 8])
            if abs(m) > .25: bad.append(f'at {r[i][0]:.0f}s the pictures are {abs(m):.1f}s {"ahead of" if m > 0 else "behind"} the voice, near "{" ".join(x[2] for x in r[i:i + 4])}"')
    return bad
if __name__ == "__main__":
    bad = check(sys.argv[1]); print("\n".join(bad[:4] + ([f"and {len(bad) - 4} more places"] if len(bad) > 4 else [])) or "The pictures follow the voice."); sys.exit(bool(bad))
