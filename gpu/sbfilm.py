"""Shot list of long-form #20 (the lightsaber that doubles), timed to the narration.   python3 gpu/sbfilm.py  lists the shots
Shot = (seconds, set, moment it starts at in real seconds, speed (1 = as in life), camera A, camera B, options).
Sets: fruit, knight, car (sbrigs.py) | room, ship (sbview.py) | wood (sbforest.py) | hk (sbcity.py) | fuji (sbmount.py) | italy, iss:KIND, earth:KIND = sbplanet.py KIND | slam (sbslam.py).
Options: ex = lens, n = exponent of the length shown, on = blade drawn (1 with hands, 2 blade alone, 0 off), lab = words top right, end = seconds of picture and sound after the voice, ease = camera starts and stops softly."""
import json, os, math; H = os.path.dirname(os.path.abspath(__file__)); D = H + '/../long/saber'; FPS = 30
EYE = (-1040, -1190, 436); FE = '0,-6000.6,1456.3'
SC = [
 ('title', .15, [(3.3, 'ship', .35, 1, '-190,-12,26:0,0,24:56', '-178,-8,20:0,0,24:56', dict(on=2, end=.5))]),
 ('fruit', .10, [(5.4, 'fruit', .12, .25, '0,-.55,1.62:0,.6,1.36:75', '0,-.55,1.62:0,.6,1.20:75', dict(n=0, lab='4x slower', end=.5))]),
 ('knight', .10, [(3.0, 'knight', .05, .3, '.1,-.1,1.62:0,2.3,1.35:62', '.1,-.1,1.62:0,2.3,1.30:60', dict(n=1, lab='3x slower')), (3.6, 'knight', .85, .5, '.1,-.1,1.62:0,2.3,1.2:62', '.1,0,1.58:0,2.3,.75:62', dict(n=1, lab='2x slower', end=.6))]),
 ('room', .10, [(2.6, 'room', .10, .5, '-1.2,-8.2,4.2:.2,0,1.0:52', '-1.0,-7.6,3.9:.2,0,1.0:52', dict(n=2, on=2, lab='2x slower')), (2.9, 'room', 1.05, .4, '.9,-2.6,1.7:.4,3.3,1.3:75', '.7,-2.9,1.7:.3,3.3,1.0:75', dict(n=2, on=2, lab='2x slower', end=.9))]),
 ('car', .10, [(3.1, 'car', .15, .33, '-.25,0,1.62:5,0,1.0:78', '-.25,0,1.62:5,0,.7:78', dict(n=3, lab='3x slower')), (4.5, 'car', 1.0, .4, '1.2,-1.6,1.9:-7,0,.6:66', '-.6,-2.4,1.7:-8,0,.4:60', dict(n=3, on=0, lab='2.5x slower', end=.9))]),
 ('wood', .10, [(3.0, 'wood', .5, .8, '0,-.6,1.75:-6,40,9:80', '0,-.6,1.75:14,40,9:80', dict(n=6)), (5.6, 'wood', 4.7, 1, '0,-22,175:0,0,0:62', '0,-20,160:0,0,0:62', dict(n=6, on=0, end=2.4))]),
 ('ship', .10, [(3.2, 'ship', .05, .5, '-250,-120,70:-40,0,18:50', '-240,-112,62:-40,0,18:50', dict(n=8, on=2, lab='2x slower')), (5.6, 'ship', 1.35, .6, '-185,0,40:0,0,20:55', '-150,0,34:0,0,18:55', dict(n=8, on=0, lab='2x slower', end=1.9))]),
 ('hk', .10, [(5.6, 'hk', .1, .85, '-1040.3,-1190.5,436.32:-300,0,236:64', '-1040.3,-1190.5,436.32:-290,0,232:62', dict(n=11))]),
 ('fall', .10, [(3.2, 'hk', 7.5, 1, '-1043,-1195,437.6:-380,60,262:44', '-1043,-1195,437.6:-330,60,245:42', dict(n=11, on=0, ex=1.25)), (3.4, 'hk', 12.2, 2.1, '-1043,-1195,437:-290,0,252:38', '-1010,-1140,432:-250,0,246:35', dict(n=11, on=0, ex=1.25, lab='2x faster', end=4.6))]),
 ('fuji', .10, [(3.4, 'fuji', .2, .7, '-7800,-9800,4300:0,-2400,2300:54', '-7500,-9500,4200:0,-2100,2350:52', dict(n=13, on=2)), (2.8, 'fuji', 5, 8, '-6500,-10500,3900:0,0,2700:42', '-6400,-10300,3800:0,-200,2650:42', dict(n=13, on=0, lab='8x faster'))]),
 ('slide', .10, [(3.9, 'fuji', 27, 8, '-3900,-9600,2300:-100,-900,2450:52', '-3800,-9400,2250:-100,-1100,2400:52', dict(n=13, on=0, lab='8x faster', end=.2))]),
 ('lid', .10, [(5.2, 'fuji', 56, 7, '-6500,-10500,3900:0,-400,3500:52', '-8600,-13900,4600:0,-400,6000:58', dict(n=13, on=0, lab='7x faster', end=3.8))]),
 ('italy', .10, [(5.3, 'italy', -.95, .78, '150,-1250,620:40,-60,0:60', '140,-1180,590:40,-60,0:60', dict(n=20, ex=1.6))]),
 ('boot', .10, [(3.9, 'italy', 3.2, 1, '140,-1180,590:40,-60,0:60', '110,-1020,560:60,-90,0:58', dict(n=20, ex=1.6, end=1.7))]),
 ('iss', .10, [(5.9, 'iss:calm', -6, 1, '-78,-110,42:4,0,-6:50', '-62,-88,34:4,0,-6:50', dict(n=22))]),
 ('oops', .05, [(1.1, 'iss:hit', -.55, 1, '-250,-330,140:0,0,-10:48', '-250,-330,140:0,0,-10:48', dict(n=22, ex=.8, lab='1,000x slower')), (4.0, 'iss:after', .6, 1, '-62,-88,34:4,0,-6:50', '-70,-99,38:4,0,-6:50', dict(n=22, end=2.6))]),
 ('earth', .10, [(7.4, 'earth:cut', -7.0, 1, '-400,-16500,10500:0,2000,-3500:62', '-400,-14500,10000:0,1000,-4500:54', dict(n=24, ex=1.3)), (2.9, 'earth:cut', .4, 1, '-400,-14500,10000:0,1000,-4500:54', '-400,-12500,9000:0,0,-6000:46', dict(n=24, ex=1.3, end=1.2))]),
 ('gap', .10, [(5.0, 'slam', .1, .5, '28,-340,310:0,420,0:60', '12,-190,215:0,300,0:64', dict(n=24, lab='2x slower')), (4.2, 'slam', 2.5, .75, '0,-40,120:0,330,-260:74', '0,10,60:0,330,-120:74', dict(n=24, lab='1.5x slower'))]),
 ('slam', .10, [(4.9, 'slam', 5.3, .8, '190,-60,120:-20,330,10:66', '205,-85,140:-20,330,45:66', dict(n=24, end=2.9))]),
 ('ring', .10, [(6.6, 'earth:ring', .15, 1, '-400,-12500,9000:0,0,-6000:46', '-400,-14500,10500:0,0,-6000:48', dict(n=24, ex=1.3, lab='100x faster', end=3.2))]),
 ('bend', .10, [(4.2, 'earth:wide', -1, .0, '400,-26000,13000:400,100,0:52', '100000,-560000,420000:190000,60000,0:62', dict(n=29, ex=1.3, ease=1)), (7.8, 'earth:wide', .55, .42, '100000,-560000,420000:190000,60000,0:62', '110000,-540000,400000:195000,50000,0:62', dict(n=29, ex=1.3, lab='2x slower', end=.2))]),
 ('moon', .10, [(1.7, 'earth:moon', -.0027, .0032, '-4600,-4300,1700:0,0,0:46', '-4600,-4300,1700:0,0,0:46', dict(n=29, ex=1.3, lab='300x slower')), (4.6, 'earth:moon', .1, 1.3, '-4600,-4300,1700:0,0,0:46', '-3500,-3300,1100:-200,-200,0:50', dict(n=29, ex=1.3, lab='25x faster', end=4.6))]),
 ('off', .10, [(3.9, 'earth:off', -1., 1, '60000,-760000,330000:210000,-90000,0:50', '60000,-760000,330000:210000,-90000,0:50', dict(n=29, ex=1.3, end=.7))]),
 ('sun', .10, [(6.6, 'earth:sun', 0, 1, '2171,15505,-13241:3206,1400,-6371:60', '2300,16600,-14000:3300,1400,-6371:60', dict(n=38, ex=1.1, end=1.6))]),
]
def voice():
    o = {}
    for c in json.load(open(D + '/timing.json')):
        for s in c['scenes']: o[s['scene']] = (c['chapter'], s['start'], s['end'], [w for w in c['words'] if s['start'] - .02 <= w[1] < s['end']])
    import re; t = open(D + '/script.md').read()      # lines that have not been narrated yet: a guessed length, so that the pictures can be made already
    for ch in re.split(r'^## ', t, flags=re.M)[1:]:
        for n, x in re.findall(r'^\[(\w+)\] (.*)$', ch, flags=re.M):
            if n not in o: o[n] = (None, 0., len(x) / 15.5, []); GUESS.append(n)
    return o
GUESS = []; VO = voice()
def shots():
    o, t = [], 0.
    for nm, lead, S in SC:
        ch, a, b, w = VO[nm]; need = lead + b - a + .12 + S[-1][6].get('end', 0); have = sum(s[0] for s in S); S = [list(s) for s in S]; S[-1][0] += need - have; t0 = t
        for j, s in enumerate(S): i0 = round(t * FPS); n = round((t + s[0]) * FPS) - i0; o.append(dict(id=f'{nm}_{j}', scene=nm, t=i0 / FPS, i0=i0, n=n, set=s[1], f0=s[2], rate=s[3] / FPS, a=s[4], b=s[5], voice=t0 + lead, o=s[6])); t += s[0]
    return o
def cam(s, u):
    if s['o'].get('ease'): u = u * u * (3 - 2 * u)
    A, B = [[[float(v) for v in q.split(',')] for q in s[k].split(':')[:3]] for k in 'ab']; z = lambda p, q: p * (1 - u) + q * u
    if s['o'].get('ease'): z = lambda p, q: p * (1 - u) + q * u if p * q <= 0 else math.copysign(math.exp(math.log(abs(p)) * (1 - u) + math.log(abs(q)) * u), p)      # a pull-back through many sizes
    c = [[z(p, q) for p, q in zip(a, b)] for a, b in zip(A[:2], B[:2])]; return c[0], c[1], A[2][0] * (1 - u) + B[2][0] * u, False
def opt(s, k, u, d=0.): v = s['o'].get(k, d); return v if not isinstance(v, tuple) else v[0] + (v[1] - v[0]) * u
if __name__ == '__main__':
    L = shots(); k = {}
    for s in L: print(f"{s['t']:6.2f} {s['n'] / FPS:4.1f}s {s['id']:9s} {s['set']:10s} voice {s['voice']:6.2f} from {s['f0']:.2f} to {s['f0'] + s['rate'] * (s['n'] - 1):.2f}"); k[s['set']] = k.get(s['set'], 0) + s['n']
    print('film %.1f s, %d frames' % (L[-1]['t'] + L[-1]['n'] / FPS, sum(s['n'] for s in L)), k)
