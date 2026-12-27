#!/usr/bin/env python3
"""Draws stills with Gemini, several at once, and never pays twice for the same picture.

    draw.py slots.json OUTDIR            draw every slot that has no file yet
    draw.py slots.json OUTDIR a b c      draw just these (again, if they exist)

slots.json: {"style": "...", "sprite_style": "...", "slots": {name: {"p": prompt, "ar": "16:9",
             "ref": ["file.png"], "size": "2K", "sprite": true}}}
A sprite is drawn on flat green and cut out afterwards by cut.py.
The API key is read from the environment or ~/.config/bizzing/env and is never printed.
"""
import base64, concurrent.futures as cf, json, os, sys, time, urllib.request, urllib.error
MODEL = os.environ.get("DRAW_MODEL", "gemini-3-pro-image")

def key():
    k = os.environ.get("GEMINI_API_KEY")
    p = os.path.expanduser("~/.config/bizzing/env")
    if not k and os.path.exists(p):
        for l in open(p):
            if l.startswith("GEMINI_API_KEY="): k = l.split("=", 1)[1].strip()
    if not k: sys.exit("No GEMINI_API_KEY. Put it in ~/.config/bizzing/env, never in this repository.")
    return k

def call(model, body, timeout=240):
    r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": key()})
    for n in range(4):
        try: return json.load(urllib.request.urlopen(r, timeout=timeout))
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf8", "replace")[:300]
            if e.code in (429, 500, 502, 503, 504) and n < 3: time.sleep(6 * 2 ** n); continue
            raise RuntimeError(f"{e.code} {msg}")
        except (TimeoutError, urllib.error.URLError):
            if n == 3: raise
            time.sleep(5)

def draw(name, s, spec, out, base):
    parts = [{"inlineData": {"mimeType": "image/png" if f.endswith("png") else "image/webp" if f.endswith("webp") else "image/jpeg",
              "data": base64.b64encode(open(os.path.join(base, f), "rb").read()).decode()}} for f in s.get("ref", [])]
    parts.append({"text": s["p"] + "\n\n" + spec["sprite_style" if s.get("sprite") else "style"]})
    d = call(MODEL, {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE", "TEXT"],
             "imageConfig": {"aspectRatio": s.get("ar", "16:9"), "imageSize": s.get("size", "2K")}}})
    for p in d.get("candidates", [{}])[0].get("content", {}).get("parts", []):
        if "inlineData" in p and not p.get("thought"):
            ext = "png" if "png" in p["inlineData"]["mimeType"] else "jpg"
            for x in ("webp", "png", "jpg"):
                q = os.path.join(out, f"{name}.{x}")
                if os.path.exists(q): os.remove(q)
            f = os.path.join(out, f"{name}.{ext}"); open(f, "wb").write(base64.b64decode(p["inlineData"]["data"])); return f
    raise RuntimeError("no picture came back: " + json.dumps(d)[:200])

if __name__ == "__main__":
    src, out, only = sys.argv[1], sys.argv[2], sys.argv[3:]
    spec = json.load(open(src)); base = os.path.dirname(os.path.abspath(src)); os.makedirs(out, exist_ok=True)
    have = lambda n: any(os.path.exists(os.path.join(out, f"{n}.{x}")) for x in ("webp", "png", "jpg"))
    todo = [n for n in spec["slots"] if (n in only if only else not have(n))]
    bad = 0
    with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", 8))) as ex:
        fs = {ex.submit(draw, n, spec["slots"][n], spec, out, base): n for n in todo}
        for f in cf.as_completed(fs):
            try: print("drawn", os.path.basename(f.result()), flush=True)
            except Exception as e: bad += 1; print("FAILED", fs[f], str(e)[:200], flush=True)
    print(f"{len(todo) - bad} drawn, {bad} failed"); sys.exit(bool(bad))
