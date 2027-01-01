"""Shot list of long-form #19 (the hammer that keeps getting heavier), timed to the narration.   python3 gpu/thfilm.py  lists the shots
Shot = (seconds, set, moment it starts at, speed, camera A, camera B, options). Cameras 'ex,ey,ez:tx,ty,tz:FOV', with ':h' at the end measured from the hammer.
Sets: table, car, bridge, tower, street (thview.py; moments in simulated pictures, speed 1 = one a frame: table plays 3 times slower than life, car 4, street 1.5, the others in real time) | star, throw, drop, iowa (thtown.py, seconds) | cut, bang (thearth.py; minutes of the fall, seconds of film).
Options: ex = lens, glow = runes, w = weight shown, end = seconds of pictures and sound after the voice, white = the picture goes white over the last .. seconds."""
import json, os; H = os.path.dirname(os.path.abspath(__file__)); D = H + '/../long/hammer'; FPS = 30
W1, W2, W3, W4, W5, W6 = '300 KG', '40 TONS', '400 TONS', '10,000 TONS', '100 BILLION TONS', '16 TRILLION TONS'
SC = [
 ('title', .15, [(3.2, 'star', 2.2, .75, '-.85,-2.5,.95:.05,0,.12:60:h', '-.75,-2.1,.75:.05,0,.14:60:h', dict(ex=1.3))]),
 ('normal', .10, [(3.0, 'table', 0, 1, '2.8,-5.4,1.7:0,0,2.25:60', '2.2,-3.0,1.5:0,0,.9:50', {}), (2.9, 'table', 64, 1, '-2.4,-2.2,1.0:0,0,.6:50', '-2.1,-1.9,.9:0,0,.5:50', dict(w=W1, end=.9))]),
 ('rule', .10, [(4.9, 'car', 0, .05, '4.0,4.6,4.7:5.55,1.45,4.3:46', '4.5,3.6,4.5:5.55,1.45,4.35:46', dict(glow=(1, 22)))]),
 ('car', .10, [(3.0, 'car', 12, 1, '9.3,6.2,1.9:5.6,0,1.1:50', '9.1,5.9,1.8:5.6,0,1.0:50', dict(w=W2)), (3.0, 'car', 26, 1, '1.9,4.9,.9:5.4,.6,.9:56', '1.7,4.4,1.1:5.4,.6,.8:56', dict(w=W2, end=1.0))]),
 ('bridge', .10, [(1.6, 'bridge', 46, 1, '-2.3,-7.9,2.0:.7,-4.8,-.25:62:h', '-1.9,-7.5,1.7:.7,-4.8,-.3:62:h', dict(w=W3)), (4.2, 'bridge', 90, 1, '-45,-78,40:5,0,31:60', '-42,-74,34:3,0,22:60', dict(w=W3)), (4.2, 'bridge', 130, 1, '10,-66,8:-2,0,24:66', '12,-70,7:-2,0,13:66', dict(w=W3, end=1.5))]),
 ('tower', .10, [(2.2, 'tower', 29, .45, '-12.6,-16.5,149.2:-7.5,-7.5,147.2:60', '-11.6,-15,147.6:-7.5,-7.5,144.4:60', dict(w=W4)), (4.5, 'tower', 62, 1, '-130,-150,80:0,0,96:64', '-128,-148,50:0,0,52:64', dict(w=W4)), (4.5, 'tower', 205, 1.1, '-47,-104,6:0,0,48:84', '-44,-97,6:0,0,36:84', dict(w=W4, end=2.4))]),
 ('everest', .10, [(2.8, 'street', 0, .03, '1.7,-3.9,6.9:0,0,6.6:52', '1.5,-3.2,6.8:0,0,6.6:52', dict(w=W5, glow=(5, 25))), (3.2, 'street', 1.5, .085, '0,-27,5.4:0,0,4.8:62', '0,-26,5.2:0,0,4.8:62', dict(w=W5))]),
 ('sideways', .10, [(3.4, 'street', 9.6, .28, '0,-26,6:0,0,4.8:62', '0,-25,5.6:0,0,5.0:62', dict(w=W5)), (3.6, 'street', 34, .5, '5,-27,10:0,0,5:60', '3,-25,8:0,0,5.8:60', dict(w=W5, end=1.8))]),
 ('legend', .15, [(5.2, 'star', -3.2, 1, '1.1,-3.3,.5:0,0,.2:50:h', '.8,-2.3,.45:0,0,.2:50:h', dict(ex=1.3, glow=(4, 40)))]),
 ('weight', .10, [(3.4, 'star', 2.2, 1, '-420,-520,260:0,0,120:60', '-400,-495,250:0,0,120:60', dict(w=W6, ex=1.3)), (3.3, 'star', 3.6, 1, '-250,330,330:0,0,110:62', '-240,315,320:0,0,115:62', dict(w=W6, ex=1.4))]),
 ('midtown', .10, [(3.2, 'star', 5.2, 1, '-420,-520,260:0,0,120:60', '-440,-545,265:0,0,120:60', dict(w=W6, ex=1.3)), (3.4, 'star', 6.6, 1, '460,-260,210:0,0,130:58', '430,-240,200:0,0,140:58', dict(w=W6, ex=1.3, end=3.2))]),
 ('throw', .15, [(2.3, 'throw', .5, .8, '-1.3,-2.5,.75:1,1.8,0:70:h', '-1.1,-2.1,.65:1,1.8,0:70:h', dict(w=W6, ex=1.3))]),
 ('touch', .10, [(3.0, 'throw', 6.4, 1, '-520,-120,330:0,40,40:62', '-500,-100,320:40,110,40:62', dict(w=W6, ex=1.3)), (3.6, 'throw', 8.6, 1, '-250,-520,260:60,120,40:60', '-240,-500,270:60,120,40:60', dict(w=W6, ex=1.3, end=3.)),]),
 ('drop', .15, [(1.5, 'drop', .3, 1, '-1.3,-1.9,3.4:0,0,-.5:74:h', '-1.2,-1.7,3.1:0,0,-.6:74:h', dict(w=W6, ex=1.3)), (5.0, 'drop', 1.6, 1, '-420,-520,330:0,0,170:62', '-430,-535,300:0,0,60:62', dict(w=W6, ex=1.3, end=1.3))]),
 ('through', .15, [(7.0, 'cut', .1, 5.44, '-7000,-15500,1500:0,0,-5900:63', '-7600,-16800,-4200:0,0,-6371:63', dict(open=(0, 1.9), ex=1.1)), (3.0, 'cut', 38.15, .5, '-3600,-8200,-15200:-300,0,-12300:50', '-3600,-8200,-15600:-300,0,-12500:50', dict(ex=1.1, end=.3))]),
 ('turned', .10, [(4.3, 'cut', 40., 8.5, '-7600,-16800,-9000:0,0,-6371:63', '-6800,-15200,-1500:-300,0,-5600:63', dict(ex=1.1))]),
 ('iowa', .9, [(4.2, 'iowa', 4.3, 1, '-300,-330,70:0,0,20:58', '-290,-318,66:0,0,45:58', dict(w=W6, ex=1.25)), (3.6, 'iowa', 7.4, 1, '330,-190,16:0,0,70:62', '345,-200,16:0,0,80:62', dict(w=W6, ex=1.25, end=4.2))]),
 ('squeeze', .10, [(6.9, 'iowa', 9.2, .35, '-230,-250,30:0,0,80:62', '-165,-180,26:0,0,82:62', dict(ex=1.25, hot=(0, .8)))]),
 ('bang', .10, [(1.5, 'iowa', 11.6, .35, '-165,-180,26:0,0,82:62', '-150,-165,26:0,0,82:62', dict(ex=1.25, hot=(.8, 3.), white=.5)), (5.6, 'bang', .02, .6, '-3800,-5200,2600:0,0,-1500:56', '-8500,-13500,7500:0,0,-3300:56', dict(ex=.75))]),
 ('world', .10, [(4.9, 'bang', 2.6, .75, '9500,-11500,-3500:0,0,-6371:52', '9800,-12500,-5000:0,0,-6371:52', dict(ex=.75, end=.6))]),
 ('last', .10, [(5.9, 'bang', 9., 1., '-9500,-15500,-1500:0,0,-6371:50', '-14500,-24500,1500:0,0,-6371:50', dict(ex=.85, end=2.6))]),
]
def voice():
    o = {}
    for c in json.load(open(D + '/timing.json')):
        for s in c['scenes']: o[s['scene']] = (c['chapter'], s['start'], s['end'], [w for w in c['words'] if s['start'] - .02 <= w[1] < s['end']])
    return o
VO = voice()
def shots():
    o, t = [], 0.
    for nm, lead, S in SC:
        ch, a, b, w = VO[nm]; need = lead + b - a + .12 + S[-1][6].get('end', 0); have = sum(s[0] for s in S); S = [list(s) for s in S]; S[-1][0] += max(need - have, -.6 if need < have else 0.); t0 = t
        for j, s in enumerate(S): i0 = round(t * FPS); n = round((t + s[0]) * FPS) - i0; r = s[3] if s[1] in ('table', 'car', 'bridge', 'tower', 'street') else s[3] / FPS; o.append(dict(id=f'{nm}_{j}', scene=nm, t=i0 / FPS, i0=i0, n=n, set=s[1], f0=s[2], rate=r, a=s[4], b=s[5], voice=t0 + lead, o=s[6])); t += s[0]
    return o
def cam(s, u): A, B = [[[float(v) for v in q.split(',')] for q in s[k].split(':')[:3]] for k in 'ab']; c = [[p * (1 - u) + q * u for p, q in zip(a, b)] for a, b in zip(A[:2], B[:2])]; return c[0], c[1], A[2][0] * (1 - u) + B[2][0] * u, s['a'].endswith(':h')
def opt(s, k, u, d=0.): v = s['o'].get(k, d); return v if not isinstance(v, tuple) else v[0] + (v[1] - v[0]) * u
if __name__ == '__main__':
    L = shots(); k = {}
    for s in L: print(f"{s['t']:6.2f} {s['n'] / FPS:4.1f}s {s['id']:11s} {s['set']:7s} voice {s['voice']:6.2f} from {s['f0']:.2f} to {s['f0'] + s['rate'] * (s['n'] - 1):.2f}"); k[s['set']] = k.get(s['set'], 0) + s['n']
    print('film %.1f s, %d frames' % (L[-1]['t'] + L[-1]['n'] / FPS, sum(s['n'] for s in L)), k)
