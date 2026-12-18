#!/usr/bin/env python3
"""Narrate a long-form script with ElevenLabs (one request per chapter, with character timestamps).

    python3 long/tts_long.py long/black-hole-flyby            -> vo/<chapter>.mp3 + vo/<chapter>.json, timing.json

Script format (script.md): '## chapter' headings, and '[scene]' tags that start each scene's narration.
The API key is injected by the network proxy in cloud sessions (any placeholder works locally only with a real key).
Requests are cached by content hash, so re-running only pays for chapters that changed.
"""
import base64, hashlib, json, re, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path

VOICE = "Dslrhjl3ZpzrctukrQSN"   # Brad (shared library), the owner's pick
MODEL = "eleven_v3"
SETTINGS = {"stability": 0.5, "similarity_boost": 0.75, "style": 0.15, "use_speaker_boost": True}

def parse(md):
    chapters = []
    for block in re.split(r"^## ", md, flags=re.M)[1:]:
        name, body = block.split("\n", 1)
        scenes = re.findall(r"\[([a-z0-9]+)\]\s*(.*?)(?=\n\[|\Z)", body.strip(), flags=re.S)
        chapters.append((name.strip(), [(s, " ".join(t.split())) for s, t in scenes]))
    return chapters

def tts(text):
    body = {"text": text, "model_id": MODEL, "voice_settings": SETTINGS}
    for a in range(5):
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                                     data=json.dumps(body).encode(), headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
        try:
            return json.loads(urllib.request.urlopen(req, timeout=300).read())
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            if e.code in (429, 500, 502, 503) and a < 4: time.sleep(6 * (a + 1)); continue
            raise SystemExit(f"ElevenLabs {e.code}: {msg}")

def main():
    d = Path(sys.argv[1]); vo = d / "vo"; vo.mkdir(exist_ok=True)
    timing = []
    for name, scenes in parse((d / "script.md").read_text()):
        text = " ".join(t for _, t in scenes)
        h = hashlib.sha256(json.dumps([VOICE, MODEL, SETTINGS, text]).encode()).hexdigest()[:16]
        meta = vo / f"{name}.json"
        if not (meta.exists() and json.loads(meta.read_text()).get("hash") == h):
            r = tts(text)
            (vo / f"{name}.mp3").write_bytes(base64.b64decode(r["audio_base64"]))
            al = r.get("normalized_alignment") or r["alignment"]
            meta.write_text(json.dumps({"hash": h, "text": text, "alignment": r["alignment"]}))
            print("narrated", name, flush=True)
        al = json.loads(meta.read_text())["alignment"]
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(vo / f"{name}.mp3")], capture_output=True, text=True).stdout)
        st = al["character_start_times_seconds"]; en = al["character_end_times_seconds"]; chars = "".join(al["characters"])
        # map each scene's text to its start time; words (for subtitles) with start/end
        pos = 0; sc = []
        for s, t in scenes:
            i = chars.find(t[:20], pos); i = pos if i < 0 else i
            j = i + len(t)
            sc.append({"scene": s, "text": t, "start": st[i], "end": en[min(j, len(en)) - 1]}); pos = j
        words = [(m.group(), st[m.start()], en[m.end() - 1]) for m in re.finditer(r"\S+", chars)]
        timing.append({"chapter": name, "file": f"vo/{name}.mp3", "duration": dur, "scenes": sc, "words": words})
    (d / "timing.json").write_text(json.dumps(timing, indent=1))
    tot = sum(c["duration"] for c in timing)
    print(f"total narration {tot/60:.2f} min across {sum(len(c['scenes']) for c in timing)} scenes")

if __name__ == "__main__":
    main()
