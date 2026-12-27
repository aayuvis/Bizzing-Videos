#!/usr/bin/env python3
"""Finds when each word of the script is spoken, so pictures can follow the voice.

    words.py voice.mp3 script.txt words.json
"""
import difflib, json, re, subprocess, sys
import numpy as np
NUM = {n: w for n, w in zip("0 1 2 3 4 5 6 7 8 9 10 11 12".split(), "zero one two three four five six seven eight nine ten eleven twelve".split())}
key = lambda w: NUM.get(k := re.sub(r"[^a-z0-9]", "", w.lower().replace("’", "'")), k)

def heard(path, names=""):
    from faster_whisper import WhisperModel
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    seg, _ = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(a, word_timestamps=True, beam_size=3, condition_on_previous_text=False, initial_prompt=names or None)
    return [(w.word.strip(), w.start, w.end) for s in seg for w in s.words], len(a) / 16000

def align(script, got, length):
    b, a = [key(w) for w in script], [key(w) for w, _, _ in got]; t = [None] * len(script)
    for i, j, n in difflib.SequenceMatcher(None, b, a, autojunk=False).get_matching_blocks():
        for k in range(n): t[i + k] = got[j + k][1]
    hit = sum(x is not None for x in t); known = [(-1, 0.0)] + [(i, x) for i, x in enumerate(t) if x is not None] + [(len(t), length)]
    for (i0, x0), (i1, x1) in zip(known, known[1:]):
        for i in range(i0 + 1, i1): t[i] = x0 + (x1 - x0) * (i - i0) / (i1 - i0)
    return t, hit

if __name__ == "__main__":
    voice, script, out = sys.argv[1:4]; words = open(script, encoding="utf8").read().split(); words = [w for w in words if key(w)]
    names = " ".join(sorted({w.strip(".,?!;:“”\"'") for w in words if w[0].isupper()}))[:600]; got, length = heard(voice, names); t, hit = align(words, got, length)
    if hit < .85 * len(words): sys.exit(f"Only {hit} of {len(words)} words were heard. Is this the right recording? Listen to it before going on.")
    json.dump([dict(w=w, t=round(x, 3)) for w, x in zip(words, t)], open(out, "w"), ensure_ascii=False); print(f"{hit} of {len(words)} words heard, {length:.1f}s. Not heard: " + ", ".join(w for w, x in zip(words, t) if key(w) not in {key(g[0]) for g in got})[:300])
