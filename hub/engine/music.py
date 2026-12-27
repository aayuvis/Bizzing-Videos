#!/usr/bin/env python3
"""Makes a film's instrumental music, one cue at a time, and never pays twice for the same cue.

    music.py music.json OUTDIR [name ...]        music.json: {name: "what it should sound like"}
"""
import base64, concurrent.futures as cf, json, os, subprocess, sys
import draw
MODEL = os.environ.get("MUSIC_MODEL", "lyria-3-pro-preview")
LAW = " Instrumental only: no singing, no voices, no spoken words. Sits quietly under a narrator, so keep it sparse, with no big hits and no sudden loud passages."

def make(name, what, out):
    d = draw.call(MODEL, {"contents": [{"parts": [{"text": what + LAW}]}], "generationConfig": {"responseModalities": ["AUDIO", "TEXT"]}}, timeout=280)
    for p in d["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            f = os.path.join(out, name + ".mp3"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "-", "-c:a", "libmp3lame", "-b:a", "160k", f], input=base64.b64decode(p["inlineData"]["data"]), check=True); return f
    raise RuntimeError(name + ": no audio came back")

def safe(name, what, out):
    try: return make(name, what, out)
    except Exception as e: return "FAILED " + str(e)[:200]

if __name__ == "__main__":
    spec, out = json.load(open(sys.argv[1])), sys.argv[2]; os.makedirs(out, exist_ok=True)
    names = sys.argv[3:] or [n for n in spec if not os.path.exists(os.path.join(out, n + ".mp3"))]
    with cf.ThreadPoolExecutor(4) as ex:
        for n, r in zip(names, ex.map(lambda n: safe(n, spec[n], out), names)): print(n, r)
