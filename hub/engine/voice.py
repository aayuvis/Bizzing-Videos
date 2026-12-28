#!/usr/bin/env python3
"""Records the narrator: the same voice in every Bizzing Hive video.

    voice.py script.txt voice.mp3        VOICE and VOICE_MODEL can be set in the environment
"""
import base64, os, subprocess, sys
import draw
HOW = os.environ.get("VOICE_NOTE", "") + " Read this as a warm, bright storyteller talking to a curious ten-year-old and their parent. Natural pace, clear words, a little smile, real pauses at full stops. Never sell. Read only the words:\n\n"
d = draw.call(os.environ.get("VOICE_MODEL", "gemini-2.5-pro-preview-tts"), {"contents": [{"parts": [{"text": HOW + open(sys.argv[1], encoding="utf8").read()}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": os.environ.get("VOICE", "Despina")}}}}}, timeout=280)
pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", "-", "-af", "silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-17:TP=-2", "-ar", "48000", "-c:a", "libmp3lame", "-b:a", "160k", sys.argv[2]], input=pcm, check=True)
r = subprocess.run(["ffmpeg", "-i", sys.argv[2], "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr; mean = float(r.split("mean_volume:")[1].split()[0])
if mean < -35 or len(pcm) < 48000: sys.exit("The recording is silent or far too short. Run it again.")
print(f"{len(pcm) / 48000:.1f}s recorded. Listen to every name before you use it.")
