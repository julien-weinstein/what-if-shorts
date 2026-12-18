#!/usr/bin/env python3
"""Soundtrack for a narrated long-form video: narration + original music bed (ducked under the voice) + SFX.

    python3 long/audio_long.py long/black-hole-flyby out/black-hole-flyby

Reads <dir>/timeline.json (narration segments from build.py) and out/NAME.cues.json + out/NAME.silent.mp4
(from engine/render.js), writes out/NAME.mp4. Music and effects are synthesised by engine/audio.py.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
import audio as A  # noqa: E402

SR = A.SR

def decode(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)

def smooth(x, sec):
    """Fast moving-average smoothing (box filter twice) for gain envelopes."""
    n = max(1, int(SR * sec)); k = np.ones(n) / n
    return np.convolve(np.convolve(x, k, "same"), k, "same")

def main():
    d, base = Path(sys.argv[1]), Path(sys.argv[2])
    tl = json.loads((d / "timeline.json").read_text()); cues = json.loads(base.with_suffix(".cues.json").read_text())
    n = int(SR * (tl["total"] + 1)); voice = np.zeros(n); cache = {}
    for seg in tl["voice"]:
        f = d / seg["file"]
        if f not in cache: cache[f] = decode(f)
        x = cache[f][int(seg["from"] * SR): int(seg["to"] * SR)].copy()
        fl = min(len(x) // 2, int(0.012 * SR)); x[:fl] *= np.linspace(0, 1, fl); x[-fl:] *= np.linspace(1, 0, fl)
        s = int(seg["at"] * SR); voice[s:s + len(x)] += x[: n - s]
    voice = voice / (np.max(np.abs(voice)) or 1) * 0.9
    # music: original cinematic bed, ducked while the narrator talks
    mu = A.music_cinematic(tl["total"], 72); mu = mu / (np.max(np.abs(mu)) or 1)
    talk = smooth((np.abs(voice) > 0.02).astype(float), 0.25); talk = np.clip(talk * 3, 0, 1)
    gain = 0.26 - 0.17 * talk[: len(mu)]
    fade = int(SR * 3); gain[-fade:] *= np.linspace(1, 0, fade); gain[: int(SR * 0.5)] *= np.linspace(0, 1, int(SR * 0.5))
    music = np.zeros(n); music[: len(mu)] = mu * gain
    fx = np.zeros(n)
    for at, name in cues["sfx"]:
        try: x = A.sfx(name)
        except TypeError: x = A.sfx(name + ":3")   # effects that need a length (drawback, kick, ...) default to 3 s
        s = int(at * SR)
        if s < n: fx[s:s + len(x)] += x[: n - s]
    fx = fx / (np.max(np.abs(fx)) or 1) * 0.55 * (1 - 0.45 * talk)
    mix = voice + music + fx
    mix = np.tanh(mix / (np.max(np.abs(mix)) or 1) * 1.1) / np.tanh(1.1) * 0.9
    raw = base.with_suffix(".f32"); mix.astype(np.float32).tofile(raw)
    out = base.parent / f"{base.name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{base}.silent.mp4", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(raw),
                    "-af", "loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.75:attack=2:release=60:level=false", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", str(out)], check=True)
    raw.unlink(); print(f"wrote {out}")

if __name__ == "__main__":
    main()
