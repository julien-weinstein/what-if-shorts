#!/usr/bin/env python3
"""Assemble a narrated long-form video script from its parts.

    python3 long/build.py long/black-hole-flyby       -> long/black-hole-flyby/video.js + timeline.json

Timeline: each chapter's narration is cut at the scene boundaries (midway through the pause between sentences),
then laid out with breathing room: PAD after each scene, CH_PAD after each chapter, LEAD before the first line.
The video script gets SCENES (start, length), subtitle phrases and the chapter list; the audio mixer reads timeline.json.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PAD, CH_PAD, LEAD, TAIL = 0.9, 2.2, 0.5, 4.0
EXTRA = {"title": 1.0, "runs": 1.5, "unravel": 1.0, "last": 2.0}   # extra hold for scenes that need to breathe

def main():
    d = Path(sys.argv[1]).resolve(); T = json.loads((d / "timing.json").read_text())
    if (d / "extra.json").exists(): EXTRA.update(json.loads((d / "extra.json").read_text()))
    t = LEAD; scenes, voice, subs = [], [], []
    for ci, ch in enumerate(T):
        sc = ch["scenes"]
        for i, s in enumerate(sc):
            a0 = 0 if i == 0 else (sc[i - 1]["end"] + s["start"]) / 2
            a1 = ch["duration"] if i == len(sc) - 1 else (s["end"] + sc[i + 1]["start"]) / 2
            start = t - (LEAD if not scenes else 0)
            voice.append({"file": ch["file"], "from": a0, "to": a1, "at": t})
            for w, ws, we in ch["words"]:
                if a0 <= ws < a1: subs.append([round(t + ws - a0, 3), round(t + we - a0, 3), w])
            dur = (a1 - a0) + PAD + EXTRA.get(s["scene"], 0) + (CH_PAD if i == len(sc) - 1 else 0)
            if not scenes: dur += LEAD
            scenes.append({"name": s["scene"], "chapter": ch["chapter"], "start": round(start, 3), "dur": round(dur, 3), "first": i == 0})
            t = start + dur
    total = t + TAIL; scenes[-1]["dur"] = round(scenes[-1]["dur"] + TAIL, 3)
    # subtitle phrases: break on punctuation or every ~7 words
    phrases, cur = [], []
    for s0, s1, w in subs:
        cur.append((s0, s1, w))
        if re.search(r"[.?!,;…]$", w) or len(cur) >= 7: phrases.append([cur[0][0], cur[-1][1], " ".join(x[2] for x in cur)]); cur = []
    if cur: phrases.append([cur[0][0], cur[-1][1], " ".join(x[2] for x in cur)])
    (d / "timeline.json").write_text(json.dumps({"total": round(total, 3), "scenes": scenes, "voice": voice}, indent=1))
    # outcome grid from the trajectory scan (E ejected, K kept by the Sun, C captured by the black hole)
    runs = ""
    for f in sorted((d / "sim").glob("scan_*.txt")):
        for l in f.read_text().splitlines():
            if "timeout" in l: continue
            runs += "C" if "bh=None" not in l else ("K" if "sun=None" not in l else "E")
    head = (d / "header.js").read_text() if (d / "header.js").exists() else ""
    data = [(d / f).read_text() for f in ("traj.js", "spinstop.js") if (d / f).exists()]
    js = [head, "// @canvas 1920x1080", *data,
          f"const TL = {json.dumps({'scenes': scenes, 'phrases': phrases, 'total': total})};",
          f"const RUNS_SCAN = {json.dumps(runs)};",
          (d / "helpers.js").read_text(), (d / "scenes.js").read_text().replace("const RUNS = ", "const RUNS_PLACEHOLDER = "),
          "const RUNS = RUNS_SCAN;", (ROOT / "long" / "frame.js").read_text()]
    kit = (ROOT / "shorts" / "lsd-water.js").read_text().split("\n")[311:]
    js.append("\n".join(kit))
    (d / "video.js").write_text("\n".join(js))
    print(f"{len(scenes)} scenes, total {total/60:.2f} min, {len(phrases)} subtitle phrases, runs {len(runs)} ({runs.count('E')} E, {runs.count('K')} K, {runs.count('C')} C)")

if __name__ == "__main__":
    main()
