#!/usr/bin/env python3
"""Make a film from its folder.

    make.py FOLDER check            every cue is spoken, every picture exists, spellings are right
    make.py FOLDER still 12,34.5    draw moments (seconds) on one sheet
    make.py FOLDER picture          render the pictures, four shots at once; unchanged shots are kept
    make.py FOLDER sound            mix voice, music and small paper sounds
    make.py FOLDER film             picture + sound + join + verify  ->  build/<id>.mp4
"""
import concurrent.futures as cf, hashlib, json, math, os, subprocess as sp, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SR = 48000
_f = None

def film(folder):
    global _f
    if _f is None or _f.dir != os.path.abspath(folder): import stage; _f = stage.Film(folder)
    return _f

def check(f):
    import stage; bad = []
    v = os.path.join(f.dir, f.spec.get("voice", "voice.mp3")); n = float(sp.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True, check=True).stdout); last = f.words[-1]["t"]
    if not -.1 < n - last < 3.5: bad.append(f"words.json is from another recording: its last word is at {last:.1f}s and voice.mp3 ends at {n:.1f}s. Run words.py again")
    for s in f.shots:
        L = s["t1"] - s["t0"]
        if L < .9: bad.append(f"shot {s['n']} is only {L:.2f}s long")
        try: stage.find(f.art, s["set"])
        except FileNotFoundError as e: bad.append(str(e))
        for x in s["items"]:
            if x["k"] in ("cut", "row"):
                for q in ([x["img"]] if x["k"] == "cut" else x["imgs"]):
                    try: stage.find(f.art, "s-" + q.split("#")[0])
                    except FileNotFoundError as e: bad.append(str(e))
            if x["k"] in ("globe", "share"): import props; bad += props.check(s["n"], x, s)
            if x["k"] == "photo" and not os.path.exists(os.path.join(f.dir, "photos", x["src"])): bad.append("no photo " + x["src"])
            for k in ("at", "out"):
                if isinstance(x.get(k), (int, float)) and x[k] > L + .05: bad.append(f"shot {s['n']}: a {x['k']} has {k}={x[k]:.1f}s but the shot is {L:.1f}s long, so nobody sees it")
            if x["k"] == "letters" and x["w"] not in f.spec.get("spell", [x["w"]]): bad.append(f"shot {s['n']}: {x['w']} is not on this film's list of checked spellings")
    return bad

def digest(f, s):
    parts = [f.shots[i] for i in (s["n"] - 1, s["n"], s["n"] + 1) if 0 <= i < len(f.shots)]; h = hashlib.sha1(json.dumps([parts, f.W, f.H, f.fps], sort_keys=True, default=str).encode())
    [h.update(open(os.path.join(HERE, n), "rb").read()) for n in ("stage.py", "props.py") + ((f.spec["theme"] + ".py",) if f.spec.get("theme") else ())]
    if f.spec.get("captions"): h.update(open(os.path.join(HERE, "captions.py"), "rb").read() + json.dumps(f.spec["captions"]).encode())
    import stage
    for q in parts:
        for n in [q["set"]] + ["s-" + str(i).split("#")[0] for x in q["items"] for i in ([x["img"]] if "img" in x else x.get("imgs", []))]:
            h.update(str(os.path.getsize(stage.find(f.art, n))).encode())
    return h.hexdigest()[:12]

def frame(f, t):
    a = f.draw(t)
    if f.spec.get("captions"): import captions; a = captions.draw(f, a, t, f.spec["captions"])
    return a

def frames(f, s): return range(math.ceil(s["t0"] * f.fps - 1e-6), math.ceil(s["t1"] * f.fps - 1e-6))

def one(a):
    folder, n = a; f = film(folder); s = f.shots[n]; out = os.path.join(f.build, "shots", f"{n:03d}-{digest(f, s)}.mp4")
    if os.path.exists(out): return n, 0, 0
    t0 = time.time(); tmp = out + ".part.mp4"; fr = frames(f, s)
    p = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{f.W}x{f.H}", "-r", str(f.fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(f.spec.get("crf", 20)), "-threads", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "24000", tmp], stdin=sp.PIPE)
    for i in fr: p.stdin.write(np.ascontiguousarray(frame(f, i / f.fps)).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError(f"shot {n} did not encode")
    os.replace(tmp, out); return n, len(fr), time.time() - t0

def picture(f):
    os.makedirs(os.path.join(f.build, "shots"), exist_ok=True); lock = os.path.join(f.build, "lock")
    if os.path.exists(lock) and os.path.exists(f"/proc/{open(lock).read().strip()}"): sys.exit("This film is already rendering.")
    open(lock, "w").write(str(os.getpid())); t = time.time(); todo = sorted(range(len(f.shots)), key=lambda n: f.shots[n]["t0"] - f.shots[n]["t1"]); done = 0
    try:
        with cf.ProcessPoolExecutor(int(os.environ.get("JOBS", os.cpu_count() or 4))) as ex:
            jobs = {ex.submit(one, (f.dir, n)): n for n in todo}; bad = []
            for j in cf.as_completed(jobs):
                done += 1
                if j.exception(): bad.append(jobs[j]); print(f"shot {jobs[j]} failed: {j.exception()}", flush=True)
                if done % 10 == 0 or done == len(todo): print(f"{done}/{len(todo)} shots, {time.time() - t:.0f}s", flush=True)
    finally: os.remove(lock)
    if bad: sys.exit(f"{len(bad)} shots failed: {sorted(bad)}")

# ------------------------------------------------------------------ sound
def load(p):
    r = sp.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
def tone(kind, r):
    """Small paper-theatre noises, made from noise and sine waves."""
    n = lambda d: np.arange(int(d * SR)) / SR; w = lambda t: r.standard_normal(len(t))
    lp = lambda x, k: np.convolve(x, np.hanning(k) / np.hanning(k).sum(), "same")
    if kind == "tap": t = n(.16); return .55 * np.sin(2 * np.pi * r.uniform(170, 230) * t) * np.exp(-t * 46) + .5 * lp(w(t), 14) * np.exp(-t * 90)
    if kind == "pop": t = n(.22); return .5 * np.sin(2 * np.pi * (130 + 240 * np.exp(-t * 30)) * t) * np.exp(-t * 26) + .35 * lp(w(t), 22) * np.exp(-t * 40)
    if kind == "swish": t = n(1.1); return 1.3 * lp(w(t), 26) * np.sin(np.pi * t / 1.1) ** 2 * (1 + .4 * np.sin(2 * np.pi * 9 * t))
    if kind == "snap": t = n(.5); return .8 * w(t) * np.exp(-t * 160) + .5 * np.sin(2 * np.pi * (520 - 380 * t) * t) * np.exp(-t * 13)
    if kind == "coin": t = n(.5); a = r.uniform(2600, 3900); return .22 * (np.sin(2 * np.pi * a * t) + .7 * np.sin(2 * np.pi * a * 1.51 * t) + .4 * np.sin(2 * np.pi * a * 2.24 * t)) * np.exp(-t * 17)
    if kind == "tick": t = n(.03); return .4 * w(t) * np.exp(-t * 240)
    if kind == "thud": t = n(.35); return .9 * np.sin(2 * np.pi * 84 * t) * np.exp(-t * 17) + .4 * lp(w(t), 50) * np.exp(-t * 30)
    if kind == "shine": t = n(1.6); return sum(.10 * np.sin(2 * np.pi * h * t) * np.exp(-t * 3.2) * (t > d) for h, d in ((1318, 0), (1661, .07), (1976, .14), (2637, .21)))
def effects(f, N):
    b = np.zeros((N, 2), np.float32); r = np.random.default_rng(5); cache = {}
    def put(k, t, g=.1, pan=0.0):
        x = (tone(k, r) * g).astype(np.float32); i = int(t * SR)
        if i < 0 or i >= N: return
        x = x[:N - i]; b[i:i + len(x), 0] += x * (1 - max(0, pan)); b[i:i + len(x), 1] += x * (1 + min(0, pan))
    for s in f.shots:
        t0 = s["t0"]
        if s["n"] and s.get("turn") == "curtain": put("swish", t0 - .62, .12)
        for x in s["items"]:
            a = t0 + x.get("at", 0); k = x["k"]
            if k == "letters":
                each = x.get("each") or [x.get("at", 0) + i * x.get("gap", .09) for i in range(len(x["w"]))]
                for i, e in enumerate(each):
                    if not (x.get("wrong") and x["wrong"][0] == i): put("tap", t0 + e - .10, .16, (i / len(x["w"]) - .5) * .8)
                if x.get("wrong"): put("tap", t0 + x["wrong_at"] - .1, .2); put("snap", t0 + x.get("snap", 0), .28)
                if x.get("exit") == "fall": put("snap", t0 + x["out"], .28)
                if x.get("sync"): put("shine", t0 + each[-1] + .1, .5)
            elif k == "morph": put("snap" if len(x["w"]) != len(x["to"]) else "tap", t0 + x["turn"], .24)
            elif k == "title": put("pop", a, .16)
            elif k == "cut" and x.get("enter", "pop") == "pop": put("pop", a + .05, .13)
            elif k == "cut" and x.get("enter") == "drop": put("tap", a + .42, .20)
            elif k == "row" and x.get("enter", "pop") != "none": [put("pop" if x.get("enter", "pop") == "pop" else "tap", a + i * x.get("gap", .07) + .05, .07, (i / len(x["imgs"]) - .5)) for i in range(len(x["imgs"]))]
            elif k == "photo": put("thud", a + .4, .24)
            elif k == "count": [put("tick", a + i * .075, .13) for i in range(int(x.get("over", 1.6) / .075))]; put("thud", a + x.get("over", 1.6), .15)
            elif k == "coins": [put("coin", a + i * x.get("gap", .045) * 2 + .62, .16, r.uniform(-.5, .5)) for i in range(x.get("n", 60) // 2) if a + i * .09 < s["t1"]]
            elif k == "cells": [put("tap", a + i * x.get("over", 3.0) / x["n"], .10, r.uniform(-.5, .5)) for i in range(x["n"])]
            elif k == "tiles" and x["small"] > 0: [put("tap", t0 + x["small"] + i * .05, .10, -.4) for i in range(9)]; [put("tap", t0 + x["mid"] + i * .035, .09, .3) for i in range(16)]; [put("tap", t0 + x["go"] + i * .055 + .72, .11, r.uniform(-.2, .5)) for i in range(25)]
            elif k == "waffle" and x.get("gap", .42): [put("pop", a + sum(x.get("gap", .42) * max(.22, .86 ** j) for j in range(i)) + .2, .15 * .9 ** i, .05 * i) for i in range(11)]
            elif k == "quake": put("thud", t0 + x["jump"], .5)
            elif k == "fizz": [put("tick", t0 + q, .05, r.uniform(-.8, .2)) for q in np.arange(0, s["t1"] - t0, .06)]
            elif k == "ghost" and x.get("at"): put("shine", a, .12)
            if k == "globe": [put("pop", t0 + q[0], .16) for q in x.get("pins", [])]
            if k == "share": [put("tick", t0 + q[0] + i * .045, .12, r.uniform(-.6, .6)) for q in x.get("steps", []) for i in range(16)]; [put("tap", t0 + q[0] + .75, .14) for q in x.get("steps", [])]
            if k == "page": put("tap", a + .3, .18); x.get("out") is not None and put("snap", t0 + x["out"], .3)
            if k == "jar" and x.get("leave"): [put("coin", t0 + x["leave"][1] + i * .09, .14, .4) for i in range(int(x["leave"][0] * .66))]
            if k == "row":
                for v in x.get("leave", {}).values(): put("tap", t0 + v + .1, .16)
    return b
def sound(f):
    N = int(f.end * SR); v = load(os.path.join(f.dir, f.spec.get("voice", "voice.mp3"))); voice = np.zeros((N, 2), np.float32); voice[:min(N, len(v))] = v[:N]; music = np.zeros((N, 2), np.float32); X = 1.6
    for m in f.spec.get("music", []):
        a = load(os.path.join(f.dir, "music", m["src"])); a = a[int(m.get("skip", 0) * SR):]; i0, i1 = int(max(0, m["t0"] - X / 2) * SR), min(N, int((m["t1"] + X / 2) * SR)); L = i1 - i0
        while len(a) < L: c = int(3 * SR); q = np.linspace(0, 1, c, dtype=np.float32)[:, None]; a = np.concatenate([a[:-c], a[-c:] * (1 - q) + a[:c] * q, a[c:]])
        a = a[:L] * (10 ** ((-23 - 20 * np.log10(np.sqrt((a[:L] ** 2).mean()) + 1e-9)) / 20)); q = int(X * SR); g = np.ones(L, np.float32); g[:q] = np.sin(np.linspace(0, np.pi / 2, q)); g[-q:] = np.cos(np.linspace(0, np.pi / 2, q)); music[i0:i1] += a * g[:, None] * m.get("gain", 1.0)
    # the music steps back whenever the narrator speaks
    h = SR // 50; e = np.abs(voice[:, 0]); k = len(e) // h; e = e[:k * h].reshape(k, h).max(1); on = np.convolve((e > .02).astype(float), np.ones(31), "same") > 0; g = np.where(on, .36, .85); sm = np.hanning(41); sm /= sm.sum(); g = np.convolve(np.pad(g, 20, "edge"), sm, "valid"); music *= np.interp(np.arange(N), np.arange(k) * h, g)[:, None].astype(np.float32)
    mix = voice * f.spec.get("voice_gain", 1.0) + music + effects(f, N) * f.spec.get("fx_gain", .8); q = int(1.6 * SR); mix[-q:] *= np.linspace(1, 0, q)[:, None]; out = os.path.join(f.build, "mix.wav")
    p = sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "alimiter=limit=0.94,loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", str(SR), out], input=mix.astype("<f4").tobytes()); print("sound mixed" if not p.returncode else "sound failed"); return out

def join(f):
    lst = os.path.join(f.build, "list.txt"); L = [os.path.join(f.build, "shots", f"{s['n']:03d}-{digest(f, s)}.mp4") for s in f.shots]; miss = [p for p in L if not os.path.exists(p)]
    if miss: sys.exit(f"{len(miss)} shots are not rendered yet")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in L)); out = os.path.join(f.build, f.spec["id"] + ".mp4")
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(f.build, "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-metadata", "title=" + f.spec["title"], out], check=True)
    d = json.loads(sp.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,nb_frames,duration", "-of", "json", out], capture_output=True, text=True).stdout)["streams"]; want = sum(len(frames(f, s)) for s in f.shots); v = next(x for x in d if x["codec_type"] == "video"); a = next(x for x in d if x["codec_type"] == "audio")
    assert int(v["nb_frames"]) == want, f"{v['nb_frames']} frames, expected {want}"; assert abs(float(v["duration"]) - float(a["duration"])) < .15, "picture and sound are different lengths"
    print(f"{out}  {v['width']}x{v['height']}  {float(v['duration']):.1f}s  {os.path.getsize(out) / 1e6:.1f} MB"); return out

if __name__ == "__main__":
    folder, do = os.path.abspath(sys.argv[1]), sys.argv[2]; f = film(folder); bad = check(f)
    for b in bad: print("PROBLEM:", b)
    if bad: sys.exit(1)
    if do == "check": print(f"{len(f.shots)} shots, {f.end:.0f}s, all good")
    if do == "still":
        import cv2; ims = [cv2.cvtColor(frame(f, float(t)), cv2.COLOR_RGB2BGR) for t in sys.argv[3].split(",")]; cv2.imwrite(os.path.join(f.build, "still.jpg"), np.vstack(ims))
    if do in ("picture", "film"): picture(f)
    if do in ("sound", "film"): sound(f)
    if do in ("join", "film"): join(f)
