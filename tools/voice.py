"""Turn the briefing script into an mp3 with Kokoro (free, open, runs on CPU, no key).

Run: python3 tools/voice.py SCRIPT.txt OUT.mp3
Downloads the two free model files from the kokoro-onnx GitHub release into ~/.cache/kokoro
the first time. Same voice as the Daily news page briefings so far: am_michael.
"""
import sys, os, json, time, subprocess, urllib.request
import soundfile as sf
from kokoro_onnx import Kokoro

script, mp3 = sys.argv[1:3]
M = os.path.expanduser("~/.cache/kokoro"); os.makedirs(M, exist_ok=True)
REL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
    if not os.path.exists(f"{M}/{f}"):
        urllib.request.urlretrieve(REL + f, f"{M}/{f}")
t = time.time()
text = open(script, encoding="utf-8").read()
samples, sr = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin").create(text, voice="am_michael", speed=1.0, lang="en-us")
wav = f"{M}/out.wav"; sf.write(wav, samples, sr)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "64k", mp3], check=True)
sec = round(len(samples) / sr)
json.dump({"sec": sec}, open(mp3 + ".json", "w"))
print(f"made {mp3}: {sec}s audio in {time.time()-t:.0f}s, {os.path.getsize(mp3)//1024} KB")
