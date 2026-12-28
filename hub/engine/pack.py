#!/usr/bin/env python3
"""Checks a finished film and hands it to the Studio page.

    pack.py FOLDER          checks it, then puts it in git on the branch hub-videos, where the page finds it
    pack.py FOLDER --dry    checks it only
    pack.py FOLDER --words  the video is already on the page: sends only its card again (title, words, tags, day)
    pack.py --clear ID BYTES    deletes a video from git, once Drive has it. BYTES is the size Drive shows; it must match.

Git is only the way in. The page saves the video to Drive as one file; then --clear removes it here. The branch always has a
single commit with no history, so nothing piles up. Titles, words and covers stay in it: the page needs them.
"""
import datetime, hashlib, json, os, re, subprocess as sp, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); PIECE = 45 * 1000 * 1000     # GitHub warns above 50 MB a file
BRANCH = "hub-videos"

def git(*a, data=None, env=None): return sp.run(["git", "-C", HERE, *a], input=data, capture_output=True, check=True, env={**os.environ, **(env or {})}).stdout.decode().strip()
def outbox(change):
    """Rewrites the branch as one new commit. change(list, files) edits the list of cards and {name: blob or None}."""
    there = git("ls-remote", "origin", "refs/heads/" + BRANCH).split("\t")[0]; files = {}
    if there: git("fetch", "-q", "origin", BRANCH); files = {l.split("\t")[1]: l.split()[2] for l in git("ls-tree", "-r", "--full-tree", there).splitlines()}
    cards = json.loads(git("cat-file", "blob", files["list.json"])) if "list.json" in files else []; cards = change(cards, files)
    files["list.json"] = git("hash-object", "-w", "--stdin", data=json.dumps(cards, ensure_ascii=False, indent=1).encode())
    tree = git("mktree", data="".join(f"100644 blob {b}\t{n}\n" for n, b in sorted(files.items()) if b).encode())
    done = git("commit-tree", tree, "-m", "Videos waiting for Drive\n\nCo-Authored-By: Claude <noreply@anthropic.com>")
    sp.run(["git", "-C", HERE, "-c", "push.negotiate=false", "push", "-q", f"--force-with-lease=refs/heads/{BRANCH}:{there}", "origin", f"{done}:refs/heads/{BRANCH}"], check=True)

if sys.argv[1] == "--clear":
    vid, size = sys.argv[2], int(sys.argv[3])
    def drop(cards, files):
        c = next((c for c in cards if c["id"] == vid), None) or sys.exit(f"There is no video called {vid}.")
        if c["size"] != size: sys.exit(f"Not deleted: Drive has {size} bytes, the video is {c['size']}.")
        for n in c["parts"]: files[n] = None
        c["parts"] = []; return cards
    outbox(drop); sys.exit(print(f"{vid} is out of git. Its title, words and cover stay."))
folder = os.path.abspath(sys.argv[1]); card = json.load(open(os.path.join(folder, "card.json"))); name = os.path.basename(folder); KEYS = ("subject", "kind", "title", "desc", "caption", "tags", "idea", "day")
def wrong(card):
    """What is wrong with the words. "day" is only for a video that belongs to one date, such as New Year; the rest go out on their subject's next free day."""
    bad = []; plan = json.load(open(os.path.join(HERE, "..", "studio", "plan.json")))
    if not 0 < len(card["title"]) <= 100: bad.append("a title is 1 to 100 letters")
    if len(card["desc"].encode()) > 5000: bad.append("a description is up to 5,000 bytes")
    if "<" in card["title"] + card["desc"] or ">" in card["title"] + card["desc"]: bad.append("YouTube refuses < and >")
    if card["subject"] not in plan["subjects"]: bad.append("the subject must be one of " + ", ".join(plan["subjects"]))
    if "https://bizzinghive.com" not in card["desc"]: bad.append("the description must end with: Like the video? Visit https://bizzinghive.com")
    if "day" in card:
        try: ok = datetime.date.fromisoformat(card["day"]).isoformat() == card["day"]
        except (TypeError, ValueError): ok = False
        if not ok: bad.append("the day must be a real date, written like 2026-12-31")
    return bad
if "--words" in sys.argv:
    if wrong(card): sys.exit("Not sent:\n- " + "\n- ".join(wrong(card)))
    def reword(cards, files):
        c = next((c for c in cards if c["id"] == name), None) or sys.exit(f"{name} is not on the page yet. Run pack.py {sys.argv[1]} first.")
        for k in KEYS: c.pop(k, None)
        return [{"id": name, **{k: card[k] for k in KEYS if card.get(k)}, **{k: v for k, v in c.items() if k != "id"}, "kids": card.get("kids", True)} if x is c else x for x in cards]
    outbox(reword); sys.exit(print(f"{card['title']}: the words on the page are up to date."))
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
bad += wrong(card)
if bad: sys.exit("Not packed:\n- " + "\n- ".join(bad))
import cv2, make, sync
bad = sync.check(folder, src)      # the last thing before it can be posted: do the pictures follow the voice?
if bad: sys.exit("Not packed, the voice and the pictures do not line up:\n- " + "\n- ".join(bad[:5]))
own = os.path.join(folder, "cover.jpg"); im = cv2.imread(own) if os.path.exists(own) else cv2.cvtColor(make.film(folder).draw(card["cover"]), cv2.COLOR_RGB2BGR)
im = cv2.resize(im, (1280, 720) if im.shape[1] > im.shape[0] else (720, 1280), interpolation=cv2.INTER_AREA); jpg = cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tobytes()
data = open(src, "rb").read(); sha = hashlib.sha256(data).hexdigest(); names = [f"{name}-{sha[:8]}.{k + 1}" for k in range(-(-size // PIECE))]; pic = f"{name}-{hashlib.sha256(jpg).hexdigest()[:8]}.jpg"
print(f"{card['title']}: {sec:.0f}s, {size / 1e6:.1f} MB. All checks pass.")
if "--dry" in sys.argv: sys.exit()
def add(cards, files):
    for n in list(files):
        if re.fullmatch(re.escape(name) + r"-[0-9a-f]{8}\.(jpg|\d+)", n): files[n] = None
    files[pic] = git("hash-object", "-w", "--stdin", data=jpg)
    for k, n in enumerate(names): files[n] = git("hash-object", "-w", "--stdin", data=data[k * PIECE:(k + 1) * PIECE])
    new = {"id": name, **{k: card[k] for k in KEYS if card.get(k)}, "kids": card.get("kids", True), "ai": card.get("ai", True), "sec": round(sec), "size": size, "sha256": sha, "made": time.strftime("%Y-%m-%d"), "cover": pic, "parts": names}
    return [new] + [c for c in cards if c["id"] != name]
outbox(add); print("It is on the Studio page now. After the page has saved it to Drive, run: pack.py --clear", name, size)
