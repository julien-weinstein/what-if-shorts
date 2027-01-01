"""Shot list of long-form #18 (the concert that keeps getting louder), timed to the narration.   python3 gpu/lzfilm.py  lists the shots and the gaps between the events
Shot = (seconds, set, moment it starts at, speed, camera A, camera B, options). The music runs at 84 beats a minute through the whole film; where the picture hits on the beat, the moment is moved by up to half a beat so that both agree (snap).
Sets: normal, crowd, dead (lzhall.py) | knob, cups, lobby, wave (lzprops.py) | roof, city (lzview.py, metres from the middle of the Garden) | forty, isle, tsar, coast, dino, air, bare (lzspace.py, km).
Options: ex = lens opening from..to; db = loudness shown from..to; end = seconds of music after the voice."""
import json, os; H = os.path.dirname(os.path.abspath(__file__)); D = H + '/../long/loud'; FPS = 30; BEAT = 60 / 84
SC = [      # scene, seconds before the voice starts, shots
 ('title', .15, [(3.5, 'city', 10.71, 1, '-700,-800,300:0,0,90:48', '-660,-750,285:0,0,110:48', dict(ex=(1.5, 1.3), db=(230, 230)))]),
 ('normal', .10, [(3.2, 'normal', 0, 1, '0,-56,17:0,0,8:58', '0,-47,13:0,0,8:58', dict(ex=(1.1, 1.1), db=(130, 130))), (2.9, 'normal', 3.2, 1, '-8,-18,2.6:1,0,5:58', '-5,-18,2.6:1,0,5:58', dict(ex=(1.1, 1.1), db=(130, 130)))]),
 ('rule', .10, [(3.0, 'knob', 0, .36, '-1.5,-7.5,1.7:0,0,0:38', '-.6,-5.6,1.0:0,0,0:38', dict(ex=(1., 1.), turn=(7.5, 11.2), db=(130, 140))), (2.6, 'normal', 6, 1, '14,5.5,7.5:-4,-34,6:62', '11,5.5,7.:-4,-34,6:62', dict(ex=(1.1, 1.1), db=(140, 140)))]),
 ('cups', .15, [(4.0, 'cups', 0, 1, '-.75,-15.3,1.62:.25,-8,2.7:54', '-.35,-15.1,1.58:.25,-8,2.7:54', dict(ex=(1.1, 1.1), db=(150, 150), end=1.2))]),
 ('glass', .15, [(4.6, 'lobby', 0, 1, '-9,-19,2.0:0,0,5.6:60', '-8,-16.5,1.8:0,0,5.6:60', dict(ex=(1., 1.), db=(170, 170), end=.7))]),
 ('crowd', .15, [(3.0, 'crowd', 0, 1, '13,3,8.5:-3,-34,4:64', '11,3,8.5:-3,-34,4:64', dict(ex=(1.1, 1.1), db=(180, 180))), (3.1, 'crowd', 3., 1, '-33,-20,9:0,-22,1:58', '-31,-24,9:0,-22,1:58', dict(ex=(1.1, 1.1), db=(180, 180), end=.5))]),
 ('roof', .15, [(2.4, 'roof', .45, 1, '-190,-250,150:0,0,45:44', '-180,-240,160:0,0,55:44', dict(ex=(1.5, 1.5), db=(190, 190))), (2.5, 'roof', 1.3, 1, '40,-120,135:0,0,20:60', '30,-100,120:0,0,15:60', dict(ex=(1.7, 1.7), db=(190, 190), end=1.6))]),
 ('vacuum', .20, [(5.4, 'wave', 0, 1, '9.5,-17,1.5:9,0,0:54', '9.5,-15.5,1.:9,0,0:54', dict(ex=(1., 1.), amp=(.25, .97), db=(190, 194)))]),
 ('beat', .10, [(1.9, 'wave', 5.4, 1, '9.5,-15.5,1.:9,0,0:54', '11,-15,1.:10.5,0,0:54', dict(ex=(1., 1.), amp=(.97, 1.5), shock=(.2, 1.), db=(194, 195))), (3.7, 'roof', 3.0, 1, '-120,-165,85:0,0,12:52', '-95,-130,70:0,0,12:52', dict(ex=(1.7, 1.7), db=(195, 196)))]),
 ('saturn', .15, [(2.3, 'dead', 0, 1, '-5,-15,2.6:.5,0,4.5:60', '-4,-14,2.6:.5,0,4.5:60', dict(ex=(1., 1.), db=(200, 200), alt='roof')), (3.2, 'roof', 1.9, 1, '150,-190,70:0,0,30:50', '140,-175,75:0,0,35:50', dict(ex=(1.6, 1.6), db=(200, 200), end=.4))]),
 ('block', .15, [(3.6, 'city', 0, 1, '-330,-420,210:0,0,30:50', '-310,-395,200:0,0,30:50', dict(ex=(1.5, 1.4), db=(210, 210))), (3.9, 'city', 2.5, 1, '300,-170,60:60,0,70:62', '320,-180,70:60,0,70:62', dict(ex=(1.5, 1.4), db=(210, 210), end=.8))]),
 ('midtown', .15, [(2.3, 'city', 6.43, 1, '-700,-800,330:0,0,60:50', '-690,-790,330:0,0,60:50', dict(ex=(1.4, 1.3), db=(220, 220))), (2.4, 'city', 8.5, 1, '250,-700,120:60,0,110:56', '250,-720,125:60,0,110:56', dict(ex=(1.4, 1.3), db=(220, 220), end=1.6))]),
 ('hiro', .15, [(3.2, 'city', 10.71, 1, '900,-1000,420:0,0,100:50', '930,-1040,440:0,0,120:50', dict(ex=(1.4, .9), db=(230, 230))), (2.9, 'city', 13., 1, '-1100,300,260:0,0,140:54', '-1150,300,280:0,0,160:54', dict(ex=(.9, .8), db=(230, 230))), (2.9, 'city', 15.7, 1, '-900,-1500,700:0,0,150:52', '-950,-1600,760:0,0,170:52', dict(ex=(.8, .8), db=(230, 230), end=1.2))]),
 ('forty', .15, [(3.0, 'forty', 0, 1, '-3.4,-3.6,1.5:0,0,.5:55', '-3.8,-4.0,1.8:0,0,.6:55', dict(ex=(.9, .85), db=(240, 240))), (3.3, 'forty', 2.4, 1, '3.6,-6.0,2.6:0,0,.5:55', '3.9,-6.6,2.9:0,0,.6:55', dict(ex=(.85, .85), db=(240, 240), end=.5))]),
 ('island', .15, [(3.6, 'isle', 0, 1, '-5.5,-8.5,4.2:0,0,.6:54', '-6.2,-9.6,4.9:0,0,.8:54', dict(ex=(.9, .85), db=(250, 250))), (4.2, 'isle', 3.0, 1, '9,-9,6.5:0,0,.8:54', '11,-11,8:0,0,1.:54', dict(ex=(.85, .85), db=(250, 250), end=.8))]),
 ('tsar', .15, [(4.9, 'tsar', 0, 1, '-55,-105,58:0,0,2:52', '-110,-205,115:0,0,0:52', dict(ex=(.9, .85), db=(270, 270), end=1.1))]),
 ('coast', .15, [(3.2, 'coast', 0, 1, '900,-2600,1500:200,0,-100:55', '1400,-3500,2100:500,200,-250:55', dict(ex=(.9, .9), db=(300, 300))), (2.9, 'coast', 3.0, 1, '5200,-2300,2600:1800,600,-900:55', '5900,-2400,3000:1900,700,-1000:55', dict(ex=(.9, .9), db=(300, 300), end=.5))]),
 ('dino', .15, [(5.9, 'dino', 0, .7, '2000,-13000,7000:0,0,-3600:56', '3500,-21000,11000:0,0,-3000:56', dict(ex=(.62, .30), db=(330, 330), end=1.0))]),
 ('air', .15, [(4.0, 'air', 0, 1, '3000,-22000,4000:0,0,-6371:52', '4200,-29000,5000:0,0,-6371:52', dict(ex=(.9, .9), db=(330, 330)))]),
 ('stairway', .10, [(6.4, 'air', 2.8, .55, '-9000,-27000,-2000:0,0,-6371:52', '-12000,-33000,-1000:0,0,-6371:52', dict(ex=(.9, 1.), db=(330, 330)))]),
 ('silence', .35, [(3.5, 'bare', 0, 1, '6000,-20000,3000:0,0,-6371:48', '5200,-16500,2200:0,0,-6371:48', dict(ex=(1., 1.), db=(0, 0)))]),
 ('last', .35, [(4.2, 'dead', 0, 1, '-9,-22,3.0:1,0,6:56', '-7,-20,3.0:1,0,6:56', dict(ex=(1., 1.), db=(0, 0))), (6.0, 'dead', 4.2, 1, '-22,-62,5.2:3,0,10:52', '-46,-140,26:6,0,16:50', dict(ex=(1., 1.), db=(0, 0), end=3.2))]),
]
def voice():
    o = {}
    for c in json.load(open(D + '/timing.json')):
        for s in c['scenes']: o[s['scene']] = (c['chapter'], s['start'], s['end'], [w for w in c['words'] if s['start'] - .02 <= w[1] < s['end']])
    return o
VO = voice(); ON = ('normal', 'crowd', 'cups', 'lobby', 'roof', 'city', 'forty', 'isle', 'tsar', 'dead')
def shots():
    o, t, last = [], 0., {}
    for nm, lead, S in SC:
        ch, a, b, w = VO[nm]; need = lead + b - a + .12 + S[-1][6].get('end', 0); have = sum(s[0] for s in S); S = [list(s) for s in S]; S[-1][0] += max(need - have, -.6 if need < have else 0.)
        t0 = t
        for j, s in enumerate(S):
            i0 = round(t * FPS); n = round((t + s[0]) * FPS) - i0; f0 = s[2]
            if s[1] in ON and abs(s[3] - 1) < .01: e = (i0 / FPS - f0) % BEAT; f0 = f0 + (e if e < BEAT / 2 or f0 < BEAT / 2 else e - BEAT)
            o.append(dict(id=f'{nm}_{j}', scene=nm, t=i0 / FPS, i0=i0, n=n, set=s[1], f0=f0, rate=s[3] / FPS, a=s[4], b=s[5], voice=t0 + lead, o=s[6])); t += s[0]
    return o
def cam(s, u): A, B = [[[float(v) for v in q.split(',')] for q in s[k].split(':')] for k in 'ab']; c = [[p * (1 - u) + q * u for p, q in zip(a, b)] for a, b in zip(A[:2], B[:2])]; return c[0], c[1], A[2][0] * (1 - u) + B[2][0] * u
def opt(s, k, u, d=0.): v = s['o'].get(k, d); return v if not isinstance(v, tuple) else v[0] + (v[1] - v[0]) * u
if __name__ == '__main__':
    L = shots(); k = {}
    for s in L: print(f"{s['t']:6.2f} {s['n'] / FPS:4.1f}s {s['id']:10s} {s['set']:7s} voice {s['voice']:6.2f} from {s['f0']:.2f} to {s['f0'] + s['rate'] * (s['n'] - 1):.2f}"); k[s['set']] = k.get(s['set'], 0) + s['n']
    print('film %.1f s, %d frames' % (L[-1]['t'] + L[-1]['n'] / FPS, sum(s['n'] for s in L)), k)
