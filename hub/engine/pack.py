#!/usr/bin/env python3
"""Packs a finished film for the Google Drive folder the Studio page reads.

    pack.py FOLDER        ->  FOLDER/build/drive/  NAME.json, NAME.jpg and NAME.mp4 (or NAME.mp4.001, .002 ...)

Files of up to 6.5 MB go up whole. Bigger ones are cut into 6.5 MB pieces, because the chat's Drive connection takes about 7 MB
at a time; the page joins them back, byte for byte. Checks the film against what YouTube, Facebook and Instagram accept.
"""
import hashlib, json, os, re, shutil, subprocess as sp, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); PIECE = 26 * 256 * 1024
folder = os.path.abspath(sys.argv[1]); card = json.load(open(os.path.join(folder, "card.json"))); name = os.path.basename(folder); out = os.path.join(folder, "build", "drive")
src = os.path.join(folder, "build", name + ".mp4"); bad = []
if os.path.getsize(src) > 230e6:      # a long film: a lighter copy that YouTube will shrink again anyway
    lite = os.path.join(folder, "build", name + ".upload.mp4")
    if not os.path.exists(lite) or os.path.getmtime(lite) < os.path.getmtime(src): sp.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", lite + ".part.mp4"], check=True); os.replace(lite + ".part.mp4", lite)
    src = lite
i = json.loads(sp.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", src], capture_output=True, text=True, check=True).stdout); v = next(s for s in i["streams"] if s["codec_type"] == "video"); a = next(s for s in i["streams"] if s["codec_type"] == "audio"); sec = float(i["format"]["duration"]); size = os.path.getsize(src); head = open(src, "rb").read(4096)
if not re.fullmatch(r"[a-z0-9-]+", name): bad.append("the folder name may use only small letters, numbers and dashes")
if v["codec_name"] != "h264" or v["pix_fmt"] != "yuv420p": bad.append("the picture must be H.264, 4:2:0")
if a["codec_name"] != "aac" or a["sample_rate"] != "48000": bad.append("the sound must be AAC at 48 kHz")
if b"moov" not in head: bad.append("the index must be at the front of the file (faststart)")
short = card["kind"] == "short"
if short and not v["height"] > v["width"]: bad.append("a Short must be upright")
if short and not 3 <= sec <= 90: bad.append(f"a Short is 3 to 90 seconds; this is {sec:.0f}")
if short and size > 300e6: bad.append("Instagram takes up to 300 MB")
if not 0 < len(card["title"]) <= 100: bad.append("a title is 1 to 100 letters")
if len(card["desc"].encode()) > 5000: bad.append("a description is up to 5,000 bytes")
if "<" in card["title"] + card["desc"] or ">" in card["title"] + card["desc"]: bad.append("YouTube refuses < and >")
plan = json.load(open(os.path.join(HERE, "..", "studio", "plan.json")))
if card["subject"] not in plan["subjects"]: bad.append("the subject must be one of " + ", ".join(plan["subjects"]))
if card.get("ai") and "AI" not in card["desc"]: bad.append("say in the description what was made with AI")
if bad: sys.exit("Not packed:\n- " + "\n- ".join(bad))
shutil.rmtree(out, ignore_errors=True); os.makedirs(out); data = open(src, "rb").read(); n = max(1, -(-size // PIECE))
for k in range(n): open(os.path.join(out, name + ".mp4" + (f".{k + 1:03d}" if n > 1 else "")), "wb").write(data[k * PIECE:(k + 1) * PIECE])
assert b"".join(open(os.path.join(out, f), "rb").read() for f in sorted(os.listdir(out))) == data
import cv2, make
f = make.film(folder); im = cv2.cvtColor(f.draw(card["cover"]), cv2.COLOR_RGB2BGR) if not os.path.exists(os.path.join(folder, "cover.jpg")) else cv2.imread(os.path.join(folder, "cover.jpg"))
im = cv2.resize(im, (1280, 720) if im.shape[1] > im.shape[0] else (720, 1280), interpolation=cv2.INTER_AREA); cv2.imwrite(os.path.join(out, name + ".jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 88])
json.dump({**{k: card[k] for k in ("subject", "kind", "title", "desc", "caption", "tags")}, "kids": card.get("kids", True), "ai": card.get("ai", True), **({"link": card["link"]} if card.get("link") else {}), **({"idea": card["idea"]} if card.get("idea") else {}), "sec": round(sec), "parts": n, "size": size, "sha256": hashlib.sha256(data).hexdigest()}, open(os.path.join(out, name + ".json"), "w"), ensure_ascii=False, indent=1)
print(f"{name}: {sec:.0f}s, {size / 1e6:.1f} MB, {n} file{'s' if n > 1 else ''}")
for x in sorted(os.listdir(out)): p = os.path.join(out, x); print(f"  {x}  sha256:{hashlib.sha256(open(p, 'rb').read()).hexdigest()}:{p}")
