#!/usr/bin/env python3
"""Makes a Short's narration out of a longer film's: same voice, same words, no new recording.

    cut.py LONGFOLDER SHORTFOLDER 222.1-227.4 242.1-294.3
writes SHORTFOLDER/voice.mp3 and words.json, with every word's time moved to match.
"""
import json, os, subprocess, sys
GAP = .12   # a breath between two pieces
src, out, parts = sys.argv[1], sys.argv[2], [tuple(map(float, p.split("-"))) for p in sys.argv[3:]]
os.makedirs(out, exist_ok=True); words, new, at, f = json.load(open(os.path.join(src, "words.json"))), [], 0.0, []
for i, (a, b) in enumerate(parts):
    d = b - a; new += [{**w, "t": round(w["t"] - a + at, 3)} for w in words if a - .02 <= w["t"] < b]
    f.append(f"[0]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d - .05:.3f}:d=0.05,apad=pad_dur={GAP}[a{i}]"); at += d + GAP
f.append("".join(f"[a{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(src, "voice.mp3"), "-filter_complex", ";".join(f), "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "160k", os.path.join(out, "voice.mp3")], check=True)
json.dump(new, open(os.path.join(out, "words.json"), "w"), ensure_ascii=False); print(f"{at:.2f}s, {len(new)} words:", " ".join(w["w"] for w in new)[:160])
