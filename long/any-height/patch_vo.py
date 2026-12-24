# Re-voices single scenes and splices them into a chapter (for small fixes without paying for the chapter again).  python patch_vo.py CHAPTER SCENE "text"
import sys, json, base64, subprocess, re, numpy as np; sys.path.insert(0, 'long'); import tts_long as T
D = 'long/any-height/'; ch, scn, text = sys.argv[1:4]; FROM = sys.argv[4] if len(sys.argv) > 4 else None; SR = 44100
dec = lambda b: np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'pipe:0', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], input=b, capture_output=True, check=True).stdout, 'f4')
r = T.tts(text); new = dec(base64.b64decode(r['audio_base64'])); al = r.get('normalized_alignment') or r['alignment']; al = r['alignment']; W = []; cur = ''; a = None
for c, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
    if c.isspace():
        if cur: W.append([cur, a, b])
        cur = ''
    else: a = s if not cur else a; cur += c; b = e
if cur: W.append([cur, a, b])
tm = json.load(open(D + 'timing.json')); C = next(c for c in tm if c['chapter'] == ch); old = dec(open(D + C['file'], 'rb').read()); i = next(k for k, s in enumerate(C['scenes']) if s['scene'] == scn); S = C['scenes']; s = S[i]
c0 = (S[i-1]['end'] + s['start']) / 2; c1 = (s['end'] + S[i+1]['start']) / 2; keep = []
if FROM: j = next(k for k, w in enumerate(C['words']) if s['start'] - .02 <= w[1] <= s['end'] and w[0].startswith(FROM)); c0 = (C['words'][j-1][2] + C['words'][j][1]) / 2; st0 = s['start']; s['start'] = C['words'][j][1]
g0 = s['start'] - c0; g1 = c1 - s['end']
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)); new = new * rms(old) / rms(new); n0 = max(0, W[0][1] - .04); n1 = min(len(new) / SR, W[-1][2] + .12); mid = new[int(n0 * SR):int(n1 * SR)].copy(); k = 400; mid[:k] *= np.linspace(0, 1, k); mid[-k:] *= np.linspace(1, 0, k)
p0 = np.zeros(int(max(0, g0 - .04) * SR)); p1 = np.zeros(int(max(0, g1 - .12) * SR)); y = np.concatenate([old[:int(c0 * SR)], p0, mid, p1, old[int(c1 * SR):]]); off = c0 + len(p0) / SR - n0; sh = (len(y) - len(old)) / SR
w0 = [w for w in C['words'] if w[1] < c0]; w2 = [[w[0], w[1] + sh, w[2] + sh] for w in C['words'] if w[1] >= c1]; C['words'] = w0 + [[w, a + off, b + off] for w, a, b in W] + w2
s['start'], s['end'] = (st0 if FROM else W[0][1] + off), W[-1][2] + off
for q in S[i+1:]: q['start'] += sh; q['end'] += sh
C['duration'] = len(y) / SR; out = D + f'vo/{ch}_patched.mp3'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', out], input=y.astype('f4').tobytes(), check=True); C['file'] = f'vo/{ch}_patched.mp3'
json.dump(tm, open(D + 'timing.json', 'w')); print('spliced', scn, 'shift', round(sh, 2), [w[0] for w in W][-12:], 'chapter', round(C['duration'], 1))
