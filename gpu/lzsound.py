# Sound of long-form #18: a made-up riff at exactly 84 beats a minute under the whole film, getting rougher; muffled once the eardrums are gone; then a blow on every beat; at the end no air and no sound.   (python3 gpu/lzpost.py sound)
import numpy as np, subprocess, wave, lzpost as P; from realmix import mix, pause, load, SR; from scipy.signal import butter, sosfiltfilt
def riff(TT):      # one long track; beat 0 of the recording (0.061 s in) falls on time 0 of the film
    x = load('out/lz/riff/riff2_sfx.mp3'); n = int(round(28 * P.BEAT * SR)); a = int(.061 * SR); f = int(.03 * SR); x = x[a:]; m = int(round(24 * P.BEAT * SR)); w = np.linspace(0, 1, f)[:, None]; o = np.zeros((int(TT * SR) + SR, 2)); i = 0      # 24 whole beats, overlapped by 30 ms
    while i < len(o): s = x[:m + f].copy(); s[:f] *= np.sqrt(w) if i else 1; s[-f:] *= np.sqrt(1 - w); q = min(len(s), len(o) - i); o[i:i + q] += s[:q]; i += m
    return o
def save(n, x): x = np.clip(x / np.abs(x).max() * .9, -1, 1); f = wave.open(n, 'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype('<i2').tobytes()); f.close()
def make():
    o = dict; C = []; S = P.S; TT = P.TOTAL; end = lambda sc: max(s['t'] + s['n'] / 30 for s in S if s['scene'] == sc); beg = lambda sc: min(s['t'] for s in S if s['scene'] == sc); VV = P.voices(); R = riff(TT); lp = lambda x, h: sosfiltfilt(butter(3, h, 'low', fs=SR, output='sos'), x, axis=0); sat = lambda x, g: np.tanh(x * g) / np.tanh(g)
    save('out/lz/m_clean.wav', R); save('out/lz/m_hot.wav', sat(R, 4.)); save('out/lz/m_muf.wav', lp(R, 330.)); save('out/lz/m_torn.wav', lp(sat(R, 14.), 2600.))
    for i, (n, ch, a, b, ws, at) in enumerate(VV):      # cut the narration only where it is silent
        p = f'long/loud/vo/{ch}.mp3'; q = [v for v in VV if v[1] == ch]; j = q.index(VV[i]); A = pause(p, q[j - 1][3] - .02, a + .2) if j else 0.; E = pause(p, b - .02, q[j + 1][2] + .2) if j + 1 < len(q) else b + .4; C.append((at - a + A, p, 1, o(at=A, len=E - A, fade_in=.012, fade_out=.03, rms=-16.5, voice=1)))
    def mus(n, a, b, db, fi=.03, fo=.03): C.append((a, f'out/lz/m_{n}.wav', 1, o(at=a, len=b - a + .03, rms=db, fade_in=fi, fade_out=fo)))
    def bed(n, a, b, db, **k): C.append((a, n, 1, o(len=b - a + .15, rms=db, flat=1, fade_in=k.pop('fi', .1), fade_out=k.pop('fo', .15), **k)))
    def ev(n, t, db, L, **k): q = {a: v for a, v in k.items() if a not in ('fi', 'fo')}; e = o(fade_in=k.get('fi', .005), fade_out=k.get('fo', .8)); C.append((t, n, 1, o(len=L, rms=db, **e, **q))); C.append((t, n, 1, o(len=L, rms=db - 2, hp=220, **e, **q)))
    def beats(a, b, n, db, L=.68, step=1, **k):      # a blow on every beat
        j = int(np.ceil(a / P.BEAT - .02))
        while j * P.BEAT < b - .05: ev(n, j * P.BEAT, db, min(L, b - j * P.BEAT + .1), fo=min(.45, L * .7), **k); j += step
    B = beg; E_ = end
    mus('torn', 0, E_('title'), -19); beats(0, E_('title'), 'nb_bomb', -11); bed('tr_towers', 0, E_('title'), -17, at=1.6, fi=.01)
    mus('clean', B('normal'), E_('normal'), -15); bed('lz_crowd', B('normal'), E_('rule'), -22); ev('lz_knob', B('rule') + .05, -19, 2.9); mus('clean', B('rule'), B('rule') + 1.6, -19); mus('hot', B('rule') + 1.6, E_('rule'), -14, fi=.3)
    mus('hot', B('cups'), E_('crowd') - 1.9, -14); ev('lz_cups', B('cups') + .55, -15, 3.2); beats(B('cups'), E_('cups'), 'lz_beat', -19); bed('lz_crowd', B('cups'), E_('glass'), -25)
    beats(B('glass'), E_('glass'), 'lz_beat', -16); ev('lz_lobby', B('glass') + P.BEAT - (B('glass') % P.BEAT), -11, 4., fo=.6); ev('fc_windows', B('glass') + 2 * P.BEAT, -15, 3., lp=6000)
    beats(B('crowd'), E_('crowd') - 1.9, 'lz_beat', -13); bed('lz_crowd', B('crowd'), E_('crowd') - 1.9, -20); ev('lz_ears', E_('crowd') - 1.95, -17, 6., fo=3.); mus('muf', E_('crowd') - 1.9, B('vacuum'), -17, fi=.05)      # the eardrums burst: from here the music is only felt
    beats(B('roof'), E_('roof'), 'lz_beat', -12); ev('lz_roof', B('roof') + .5, -10, E_('roof') - B('roof') - .3); ev('wd_roof', B('roof') + 1., -15, 3.)
    mus('muf', B('vacuum'), E_('vacuum'), -20); bed('co_air', B('vacuum'), E_('vacuum') + 1.9, -27); mus('torn', B('beat'), B('hiro'), -19, fi=.2); beats(B('beat'), E_('beat'), 'nb_front', -12); beats(B('saturn'), E_('saturn'), 'nb_front', -10); bed('ox_roar', B('saturn'), E_('saturn'), -19)
    beats(B('block'), E_('block'), 'bt_blast', -11); bed('tr_towers', B('block'), E_('block'), -14, at=1., fi=.3); ev('nb_stone', B('block') + 1.2, -14, 5.)
    beats(B('midtown'), E_('midtown'), 'nb_bomb', -10); bed('jj_town', B('midtown'), E_('midtown'), -14); ev('nb_steel', B('midtown') + .6, -13, 3.5)
    mus('torn', B('hiro'), E_('forty'), -23); beats(B('hiro'), E_('hiro'), 'nb_bomb', -8, rate=.9); bed('ox_roar', B('hiro'), E_('hiro'), -15); bed('jj_down', B('hiro') + .3, E_('hiro'), -15, fi=.4)
    beats(B('forty'), E_('forty'), 'nb_bomb', -9, rate=.82); bed('ox_roar', B('forty'), E_('island'), -16, rate=.85); beats(B('island'), E_('island'), 'nb_front', -8, rate=.75); bed('tr_far', B('island'), E_('tsar'), -15)
    beats(B('tsar'), E_('tsar'), 'nb_bomb', -9, rate=.72); mus('muf', B('island'), E_('dino'), -23); beats(B('coast'), E_('coast'), 'nb_front', -10, L=1.3, step=2, rate=.66); bed('tr_planet', B('coast'), E_('dino'), -14)
    beats(B('dino'), E_('dino'), 'nb_bomb', -8, L=1.4, step=2, rate=.6); bed('ox_roar', B('dino'), E_('dino'), -13, rate=.7)
    a, b = B('air'), B('silence'); C.append((a, 'out/lz/m_muf.wav', 1, o(at=a, len=b - a, rms=-17, env=lambda t: np.clip(1 - t / (b - a), 0, 1) ** 1.2))); C.append((a, 'nb_wind', 1, o(len=b - a, rms=-14, flat=1, fade_in=.4, env=lambda t: np.clip(1.05 - t / (b - a), 0, 1) ** 1.1))); C.append((a, 'tr_planet', 1, o(len=b - a, rms=-17, flat=1, env=lambda t: np.clip(1 - t / (b - a), 0, 1) ** 1.5)))      # the air thins out and the sound with it: silence from "without air"
    bed('co_wind', B('cups'), E_('glass'), -22, hp=300); bed('nb_wind', B('crowd') + 2., E_('beat') + .3, -25, hp=300, fi=.4, fo=.4); bed('nb_wind', B('saturn'), E_('hiro') + .3, -27, hp=300, fi=.3, fo=.4); bed('nb_wind', B('forty'), E_('dino') + .6, -19.5, hp=300, fi=.4, fo=.8); bed('ox_roar', B('coast') - .3, B('dino') + .4, -19, hp=250, rate=.8, fi=.3, fo=.4)      # the air itself never falls silent before the end: no holes on a phone
    mix(C, TT, 'out/lz/mix.wav')
