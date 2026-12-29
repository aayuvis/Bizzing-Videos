# Bizzing Hive: one video a day

Marketing videos for the six Bizzing apps, made in a Claude chat, and sent to YouTube, Facebook and Instagram from one page. Google Drive keeps the finished videos, one file each, and nothing else.

| Step | Who | Where |
|---|---|---|
| 1. Ask for a video | You | Copy a request from the page's **Plan** tab and paste it into the chat |
| 2. Script, pictures, sound, film | Claude | this folder |
| 3. Hand it over | Claude | the branch `hub-videos`, where the page finds it |
| 4. Connect | You | the page: Google Drive and YouTube, one tap each |
| 5. Send it | You | the page: one tap, then one tap to confirm. Each video is saved to Drive as one file, then posted |
| 6. Tidy up | Claude | deletes the video from git once Drive has it |
| 7. Go live | YouTube, Facebook, the Instagram helper | on the day, by themselves |

Every weekday has a subject: Monday Bee, Tuesday English, Wednesday Maths, Thursday Geography, Friday India, Saturday Money, Sunday a big film. Subjects, playlists, links and ideas live in [`studio/plan.json`](studio/plan.json).

## Making a video (for Claude)

1. **Read the idea and check every fact** with a source before writing. Put the sources in `film.py`'s opening note or the description. India follows Bizzing India's editorial policy (badge the story, cite history, Survey of India maps). Money names no real company or share and gives no advice. Never invent a date, quotation or number.
2. **Write 45 to 60 seconds** for a Short. First sentence is the surprise. One idea. End with the app's name and link.
   **How a script should sound.** The owner asked for this on 28 December 2026: like a person telling a child a good story at the table, never like a machine writing an advert. The same goes for the words on screen, the title, the description and the words for parents.
   - Tell what happened, in order, and let the odd remark in ("I do wonder what her teacher thought about that").
   - Join sentences up the way people talk. No strings of three-word sentences, no "not this, but that", no question answered with a scrap, no lesson polished into a slogan at the end.
   - Use everyday words and contractions. No dashes or semicolons, no poster words, no "Imagine" and no "Meet".
   - Run `python3 engine/plain.py films/FOLDER/script.txt films/FOLDER/card.json`. It refuses the habits it knows. Then read the script out loud, because it can't hear the rest.
3. **Show the user the script and a sheet of stills** before the full render, unless they said to go ahead.
4. **Record the voice**, then time it: `python3 engine/words.py voice.mp3 script.txt words.json`. The film's cues are phrases the narrator says, so nothing carries a typed time.
5. **Draw** what's missing with `engine/draw.py`, paper-theatre style, one style line for the whole film. Reuse pictures from other films first: `art="../origins-of-the-bee/art"`.
   **Every subject has two or three named styles, and each style has its own job.** The owner approved this plan on 28 December 2026, so follow it for every new video and change it only when the owner asks. The plan is in `studio/styles.json`, which the Studio page shows under Styles; the drawing instructions are in `styles.json`; sample pictures are in `art/styles/`. Bee: Paper, Comic. English: Scrapbook, Shadow, Felt. Maths: Chalk, Clay. Geography: Travel Camera, Postcard. India: Indian folk art, Travel Camera, Paper. Money: Bubble, Clay. "A kid did that": Neon, Spray. Wood and Pixel were turned down.
   Indian folk art is eight arts, never one: the place in the story picks the art (Warli, Madhubani, Gond, Pattachitra, Kalamkari, Kolam, Phulkari, Block print), and the video names the art and its region.
   **Travel Camera looks like photographs, so it must not pass for them.** A real, named place is shown only in real, credited photographs. Made pictures are for scenes that are nowhere in particular. People are seen from behind or far away. Pictures are drawn sharp all over and in separate layers (land, person, near thing), and the code does the soft focus: a picture that arrives blurred can't be focused, and one flat picture tears at the edges when the camera moves in.
   Built into the engine: Paper (`kit.py`), Clay (`claykit.py`), Neon (`neonkit.py`). `engine/neon_test.py` and `engine/travel_test.py` made the first moving tests.
   **A real person's name is said the way they say it.** Find that out before recording, spell it by sound in the copy given to `voice.py` (never in `script.txt`), and check the recording on that one word alone: a listener that hears the whole sentence recognises the person and reports the right name whatever was said.
   Faces stay simple in every style: draw again any face that could be a real child, has a forehead mark, or has thick coloured lips. A Neon film has at most three full-screen flashes, never close together; `neonkit.film()` refuses more.
   **Paper and Clay.** Paper (`from kit import *`, pictures in `art/`) and clay (`from claykit import *`, pictures in `art/clay/`, all drawn from the one style line in `art/clay/art.json`). Same words in both; a film has one look from start to end. In clay everything on the set moves twelve times a second, like stop-motion. A picture with several people is one sprite each: `pair#0`, `pair#1`. `cut("pair")` shows only the first.
   **A real person who is named must not be drawn wrong.** Keep them generic and from behind, and look at skin and hair against the real person before rendering. Then zoom in on every face: a drawing model that is told "butter yellow" for the clothes will put it on skin too.
6. **Shorts from a big film cost nothing to record or draw.** `engine/cut.py` re-cuts the narration, `art=` reuses the pictures. Cut only in silence, open on the hook, and give each Short one story of its own.
7. **Write `film.py`** (copy the nearest one; `kit.py` has the short names and puts the last card on for you) and run `engine/make.py FOLDER check`, then `still`, then `film`. Look at a still from every shot.
8. **Write `card.json`** (title, YouTube description, words for parents, tags) and run `python3 engine/pack.py FOLDER` (several folders at once go in one send, which is much quicker). If the video belongs to one date (New Year, Diwali), add `"day": "2026-12-31"`: it goes out that day and never slides to another. To change only the words or the day later, `pack.py FOLDER --words` does it without uploading the video again.
9. That puts the video on the Studio page. Tell the user it's ready to save and send.
10. **Tidy up, at the start of every chat.** For each video that still has `parts` in `list.json` on `hub-videos`, look for it in the owner's Drive. If Drive has it, run `pack.py --clear ID BYTES` with the size Drive shows. It refuses if the size is different.

**Never put pieces, covers or working files in Drive.** The chat's own Drive connection takes only about 7 MB a file, which is why the page does the saving.

**Google Drive has its own guide in the page**, under Set up, with every step and Google's own button names (`studio/guide.js`). Send people to `…/studio/#drive`: it opens at the first step they haven't done. Links open the right Google project, because a Client ID starts with its project's number. If the Drive API is off, the page says so, opens the switch and keeps checking; it never shows Drive as connected until Google has answered.

**If Google refuses the sign-in**, the page only learns that the window closed. It then lists what Google's window can say and the fix for each (`REFUSALS` in `studio/google.js`). Until Google lets the owner in, every video still has **Post it on YouTube yourself**: the file, the words and YouTube's upload page, with nothing to set up.

**Which Drive:** the owner's own Gmail, never a work account. The page asks once, shows the address, and refuses any other account. Don't write the address in this repository: it is public.

A Short is 1080 x 1920, H.264, AAC. Keep faces and words between 8% and 78% of the height: each app covers the bottom with its buttons.

## Long lessons (Sundays)

On 28 December 2026 the owner asked for the long films to teach. The first list was mostly stories. The twenty that replaced it are in `studio/plan.json` under `lessons`, and the Studio's Plan tab shows them.

- **One skill for each film**, and `can` says it: "Afterwards a child can…". If the end of the film doesn't deliver that sentence, it isn't finished.
- **7 to 9 minutes, about 1,000 to 1,250 words** at the 150 words a minute our narrator speaks, and room for the pauses. Match the grade in the plan.
- **The order that works:** say what they'll be able to do, teach one small step, show it, let them try it, give the answer. Show the mistake most children make and why. Three to try at the end, then how to practise it this week. `films/twenty-one-times-tables/script.txt` is the pattern.
- **Leave real time to think.** After each question put five silent seconds in the voice with `engine/pause.py`, and show only the question. The answer never appears on screen before the narrator gives it.
- **Check every sum and answer with code**, and make the picture do the working (144 boxes that really cross out), so a wrong number can't be drawn.
- **Styles come from the lesson's own subject.** Use the ending every video has.
- **Hindi letters, words and numbers are read by a real person.** Bizzing India's rule: nothing a child will copy is made by a machine. Set the script properly, and never let Hindi stand for all of India.
- A lesson gives three or four Shorts, cut with `engine/cut.py`.

## Rules that hold for every video

- **No generated video.** Pictures are drawn once, then moved by code, so a word on screen is always spelled right.
- **Real photographs are never altered**, only cropped, and always credited. A drawing is never presented as a photograph or as a real place.
- **Every video ends with "Like the video? Visit bizzinghive.com"**, on its last card and in its description. Never point to one app.
- **No AI wording** in a video, its description or its posts. The owner decided this. Never claim the opposite either.
- **Site labels follow each site's own rules.** YouTube asks for its label only on AI scenes that look real, so our drawn videos don't set it. Meta asks for its label on a Reel with a realistic AI voice, so the Instagram helper sets it. A video with AI scenes that could pass for real needs the owner's yes and YouTube's label.
- **Made for kids** is on by default. It turns off comments and personal ads on YouTube. The owner can change it on each video.
- **No bait**: no "smash that like button", no countdowns, no prizes.
- **Facebook and Instagram words are for parents.** Both sites are for people aged 13 and over.
- **Keys never go in this repository or in the chat.** The drawing key is in `~/.config/bizzing/env`. The Instagram helper's key is a GitHub secret.
- **Git is only the way in for a finished video.** It waits on `hub-videos`, one commit with no history, until Drive has it. Never commit one to any other branch. GitHub clears the leftovers of a deleted commit in its own time.

## What's here

| Folder | What it is |
|---|---|
| `studio/` | the page: Plan, Videos, Styles, Results, Set up. No server; sign-ins live in memory only. Tests: `node --test studio/tests/studio.test.mjs` |
| `instagram/` | the hourly helper that copies Facebook videos to Instagram. Tests: `node --test instagram/mirror.test.mjs` |
| `engine/clay.py` | the clay look, and its things that must be true: honey cells that count, 9 + 16 tiles that fill 25, the waffle cone, the sea cut open, a sum on a slate |
| `engine/` | `stage.py` draws, `make.py` renders and mixes, `props.py` holds things that must be true (a cookie-sharer that does the division, a globe with real coastlines, a jar where a coin is a dollar), `captions.py` adds spoken words, `pause.py` gives the narrator a breath, `sync.py` listens to the finished video and refuses one whose pictures drift from the voice (`pack.py` runs it every time), `draw.py` and `music.py` call the picture and music models, `cut.py` makes a Short from a longer film's voice, `pack.py` checks a finished video, hands it to the page, and clears it from git afterwards |
| `art/` | pictures shared by every film: present-day homes, streets and children |
| `films/` | one folder per video |
| `brand/` | the YouTube banner and channel picture. `python3 brand/brand.py` rebuilds both |

Set-up for a new computer: `pip install -r engine/requirements.txt`, ffmpeg, and a Depth Anything V2 small ONNX file at `~/.cache/bizzing/depth.onnx`.
