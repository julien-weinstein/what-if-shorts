"""Sound mixer for real recordings (out/sfx/*.mp3 from cine/sfxgen.py). No synthesised effects, no music bed: this replaces cine/score.py.
   mix([(start s, name, gain, options)], total seconds, 'out.wav')      options: len, at (skip into the recording), fade_in, fade_out, hp (Hz), lp, pan -1..1, env fn(t array) -> loudness, rate (playback speed), rms (loudness in dB), flat (even out lulls), voice (narration: everything else steps back while it speaks)"""
import numpy as np, subprocess, wave; SR = 48000
from scipy.signal import butter, sosfiltfilt
def load(n): r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', n if '/' in n else f'out/sfx/{n}.mp3', '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True).stdout; x = np.frombuffer(r, 'f4').reshape(-1, 2).copy(); return x / max(1e-6, np.abs(x).max())
def mix(C, T, out, peak=.84):
    N = int(T * SR); Y = np.zeros((N, 2)); VO = np.zeros((N, 2))
    for t0, n, g, o in C:
        x = load(n)
        if o.get('rate', 1) != 1: k = np.arange(0, len(x) - 1, o['rate']); x = np.stack([np.interp(k, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
        if o.get('at'): x = x[int(o['at'] * SR):]
        if o.get('len') and len(x) < o['len'] * SR:      # loop with a smooth overlap
            f = SR // 2; w = np.linspace(0, 1, f)[:, None]
            while len(x) < o['len'] * SR + f: x = np.concatenate([x[:-f], x[-f:] * (1 - w) + x[:f] * w, x[f:]])
        if o.get('len'): x = x[:int(o['len'] * SR)]
        if o.get('hp'): x = sosfiltfilt(butter(2, o['hp'], 'high', fs=SR, output='sos'), x, axis=0)
        if o.get('lp'): x = sosfiltfilt(butter(2, o['lp'], 'low', fs=SR, output='sos'), x, axis=0)
        if o.get('flat'): from scipy.ndimage import uniform_filter1d as uf; q = np.sqrt(np.maximum(1e-12, uf((x ** 2).mean(1), int(.35 * SR)))); x = x / np.maximum(q, .06 * np.median(q))[:, None] * np.median(q)      # steady: recordings that fade or lull would leave holes
        x = x / np.abs(x).max() if o.get('hp') or o.get('lp') else x; m = len(x); t = np.arange(m) / SR; e = np.minimum(1, (t + 1e-4) / max(1e-3, o.get('fade_in', .004))) * np.clip((m / SR - t) / max(1e-3, o.get('fade_out', .06)), 0, 1)
        if o.get('env'): e = e * o['env'](t)
        if o.get('rms'): x = x * (10 ** (o['rms'] / 20) / max(1e-5, np.sqrt((x ** 2).mean())))      # level by loudness: quiet recordings vanish on a phone
        p = o.get('pan', 0.); x = x * e[:, None] * g * np.array([min(1, 1 - p), min(1, 1 + p)]); a = int(t0 * SR); b = max(0, -a); a = max(0, a); q = min(N - a, m - b); Z = VO if o.get('voice') else Y
        if q > 0: Z[a:a + q] += x[b:b + q]
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    if np.abs(VO).max() > 0:
        k = uniform_filter1d((maximum_filter1d(np.abs(VO).max(1), int(.30 * SR)) > .02).astype('f8'), int(.18 * SR)); Y = Y * (1 - .5 * k)[:, None]; L = sosfiltfilt(butter(2, 300, 'low', fs=SR, output='sos'), Y, axis=0); B = []
        for y, u, v in ((L, .13, .045), (Y - L, .10, .036)): m = np.maximum(0, uniform_filter1d((y ** 2).mean(1), SR // 4)) ** .5; B.append(y * np.minimum(1, (u * (1 - k) + v * k) / np.maximum(m, 1e-6))[:, None])      # bass and the rest apart: a heavy hit must not mute everything above it
        Y = B[0] + B[1]; Y = Y + VO      # and never drowns it
    a = np.abs(Y).max(1); w = int(.004 * SR); r = np.minimum(1, .9 / np.maximum(uniform_filter1d(maximum_filter1d(a, 2 * w + 1), w), 1e-6)); Y = Y * r[:, None]; Y = np.clip(Y * peak / np.abs(Y).max(), -1, 1); f = wave.open(out, 'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((Y * 32767).astype('<i2').tobytes()); f.close(); print('peak dB', round(20 * np.log10(np.abs(Y).max()), 2), 'loudness every half second', [int(-60 if v < 1e-3 else 20 * np.log10(v)) for v in np.sqrt((Y[:N // 24000 * 24000].reshape(-1, 24000, 2) ** 2).mean((1, 2)))])
