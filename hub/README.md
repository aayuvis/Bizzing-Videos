# Bizzing Hub: one video a day

Marketing videos for the six Bizzing apps, made in a Claude chat, kept in Google Drive, and sent to YouTube, Facebook and Instagram from one page.

| Step | Who | Where |
|---|---|---|
| 1. Ask for a video | You | Copy a request from the page's **Plan** tab and paste it into the chat |
| 2. Script, pictures, sound, film | Claude | this folder |
| 3. Save it | Claude | the Drive folder **Bizzing Hub videos** |
| 4. Send it | You | the page: one tap, then one tap to confirm |
| 5. Go live | YouTube, Facebook, the Instagram helper | on the day, by themselves |

Every weekday has a subject: Monday Bee, Tuesday English, Wednesday Maths, Thursday Geography, Friday India, Saturday Money, Sunday a big film. Subjects, playlists, links and ideas live in [`studio/plan.json`](studio/plan.json).

## Making a video (for Claude)

1. **Read the idea and check every fact** with a source before writing. Put the sources in `film.py`'s opening note or the description. India follows Bizzing India's editorial policy (badge the story, cite history, Survey of India maps). Money names no real company or share and gives no advice. Never invent a date, quotation or number.
2. **Write 45 to 60 seconds** for a Short. First sentence is the surprise. One idea. End with the app's name and link.
3. **Show the user the script and a sheet of stills** before the full render, unless they said to go ahead.
4. **Record the voice**, then time it: `python3 engine/words.py voice.mp3 script.txt words.json`. The film's cues are phrases the narrator says, so nothing carries a typed time.
5. **Draw** what's missing with `engine/draw.py`, paper-theatre style, one style line for the whole film. Reuse pictures from other films first: `art="../origins-of-the-bee/art"`.
6. **Write `film.py`** (copy the nearest one) and run `engine/make.py FOLDER check`, then `still`, then `film`. Look at a still from every shot.
7. **Write `card.json`** (title, YouTube description, words for parents, tags) and run `python3 engine/pack.py FOLDER`.
8. **Save to Drive** every file in `build/drive/`, `.json` last, so the page never shows a half-saved video. The upload tool takes the `sha256:...:path` that `pack.py` prints.

A Short is 1080 x 1920, H.264, AAC. Keep faces and words between 8% and 78% of the height: each app covers the bottom with its buttons.

## Rules that hold for every video

- **No generated video.** Pictures are drawn once, then moved by code, so a word on screen is always spelled right.
- **Real photographs are never altered**, only cropped, and always credited. A drawing is never presented as a photograph or as a real place.
- **Say it was made with AI**, in the description and with each site's own label where the API offers one.
- **Made for kids** is on by default. It turns off comments and personal ads on YouTube. The owner can change it on each video.
- **No bait**: no "smash that like button", no countdowns, no prizes.
- **Facebook and Instagram words are for parents.** Both sites are for people aged 13 and over.
- **Keys never go in this repository or in the chat.** The drawing key is in `~/.config/bizzing/env`. The Instagram helper's key is a GitHub secret.
- **A finished film never goes in git.** Drive keeps it.

## What's here

| Folder | What it is |
|---|---|
| `studio/` | the page: Plan, Videos, Results, Set up. No server; sign-ins live in memory only. Tests: `node --test studio/tests/studio.test.mjs` |
| `instagram/` | the hourly helper that copies Facebook videos to Instagram. Tests: `node --test instagram/mirror.test.mjs` |
| `engine/` | `stage.py` draws, `make.py` renders and mixes, `captions.py` adds spoken words, `draw.py` and `music.py` call the picture and music models, `cut.py` makes a Short from a longer film's voice, `pack.py` packs for Drive |
| `films/` | one folder per video |

Set-up for a new computer: `pip install -r engine/requirements.txt`, ffmpeg, and a Depth Anything V2 small ONNX file at `~/.cache/bizzing/depth.onnx`.
