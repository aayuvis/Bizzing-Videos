#!/usr/bin/env python3
"""Gives the narrator a breath where the pictures need time, and moves every later word with it.

    pause.py FOLDER .5 "Bihu in Assam" "And Pohela"        half a second before each phrase
"""
import json, os, re, subprocess as sp, sys
import numpy as np
SR = 48000; d, gap, phrases = sys.argv[1], float(sys.argv[2]), sys.argv[3:]; key = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
v, w = os.path.join(d, "voice.mp3"), os.path.join(d, "words.json"); words = json.load(open(w)); k = [key(q["w"]) for q in words]
a = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", v, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); out, last = [], 0
for p in phrases:
    n = [key(x) for x in p.split()]; i = next(i for i in range(len(k)) if k[i:i + len(n)] == n); t = words[i]["t"] - gap * phrases.index(p); lo, hi = int((t - .45) * SR), int((t + .10) * SR); h = SR // 100
    loud = [np.abs(a[j:j + h]).max() for j in range(lo, hi - h, h // 2)]; j = int(np.argmin(loud)); quiet = lo + j * (h // 2) + h // 2     # the quietest hundredth of a second just before the phrase
    if loud[j] > .03: sys.exit(f'There is no gap in the speech before "{p}" ({loud[j]:.3f}). Nothing was changed.')
    out += [a[last:quiet], np.zeros(int(gap * SR), np.float32)]; last = quiet; [q.update(t=round(q["t"] + gap, 3)) for q in words[i:]]
out.append(a[last:]); sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libmp3lame", "-b:a", "160k", v], input=np.concatenate(out).tobytes(), check=True)
json.dump(words, open(w, "w"), ensure_ascii=False); print(f"{len(phrases)} pauses added")
