"""Shot list of long-form #17 (one more proton), timed to the narration.   python3 gpu/oxfilm.py  lists the shots, the big events and the gaps between them
Shot = (seconds, set, moment it starts at, speed, camera A, camera B, options). Moment 0 = the change; speed = seconds of the event per second of film. Cameras 'eye:target:view angle'.
Sets: atom | kitchen, house (metres) | glass, melon, you (metres from the middle of the blast) | table, picnic, street (metres, before the change) | pool | air (New York, km) | tower (Dubai, metres) | peak (Everest, metres from the summit, z above 4,800) | gburj, gpeak, glake, gseas (Earth from space, km, z up from the place).
Options: g = glow from..to; ex = lens opening from..to; anything else goes to the set."""
import json, os; H = os.path.dirname(os.path.abspath(__file__)); D = H + '/../long/oxygen'; FPS = 30
SC = [      # scene, seconds before the voice starts, shots
 ('title', .15, [(3.5, 'you', -.35, .8, '-1500,-1150,620:0,0,150:46', '-1380,-1060,560:0,0,190:46', dict(ex=(.9, .16), dim=.25))]),
 ('rule', .10, [(9.6, 'atom', 1.9, 1, '0,-15,4:1.2,0,0:40', '3.4,-11.5,2.6:0,0,0:40', dict(ex=(1.2, 1.2))), (1.75, 'kitchen', -9, 1, '-.95,-2.7,1.42:.12,.2,.90:50', '-.70,-2.3,1.36:.12,.1,.88:50', dict(ex=(1.05, 1.05)))]),
 ('drop', .05, [(2.75, 'kitchen', -9, 1, '.02,-.62,.80:.12,-.45,.752:24', '.045,-.585,.785:.12,-.45,.752:24', dict(ex=(1., 1.), g=(0, 1), from_=.80))]),
 ('dropb', .55, [(2.4, 'kitchen', 0, 1, '-.95,-2.7,1.42:.12,.1,1.2:62', '-.80,-2.5,1.40:.12,.1,1.3:62', dict(ex=(.5, .24), dim=.3)), (2.9, 'kitchen', 1.9, 1, '1.9,-3.4,1.25:0,.4,1.3:64', '1.75,-3.2,1.25:0,.4,1.3:64', dict(ex=(.24, .24)))]),
 ('house', .30, [(3.5, 'house', .6, 1, '-10,-21,2.0:0,0,4.6:56', '-8.6,-19.5,2.3:0,0,4.8:56', dict(ex=(1.2, 1.2)))]),
 ('glass', .10, [(1.9, 'table', 0, 1, '.50,-1.05,1.10:0,0,.80:34', '.36,-.78,1.0:0,0,.80:34', dict(ex=(1., 1.), g=(0, 1), from_=.86))]),
 ('glassb', .75, [(2.7, 'glass', -.03, .5, '-330,-150,60:0,0,40:58', '-310,-140,62:0,0,48:58', dict(ex=(.6, .24), dim=.35)), (2.9, 'glass', .5, .55, '-120,250,14:0,0,34:66', '-112,236,12:0,0,42:66', dict(ex=(.26, .26))), (3.6, 'glass', 1.6, .75, '380,-330,230:0,0,40:52', '420,-300,250:0,0,60:52', dict(ex=(.27, .3)))]),
 ('melon', .10, [(1.7, 'picnic', 0, 1, '-1.5,-1.9,.75:.15,.1,.30:46', '-1.2,-1.5,.62:.10,.05,.26:46', dict(ex=(1., 1.), g=(0, 1), from_=.86))]),
 ('melonb', .60, [(2.9, 'melon', -.03, .55, '900,-560,240:180,-60,130:50', '860,-540,250:180,-60,150:50', dict(ex=(.8, .20), dim=.3)), (3.0, 'melon', .7, .7, '700,-330,50:390,-150,150:62', '680,-310,46:400,-150,150:62', dict(ex=(.24, .26))), (3.2, 'melon', 1.9, .8, '760,280,210:300,-80,110:54', '720,300,220:300,-80,100:54', dict(ex=(.26, .3)))]),
 ('you', .10, [(2.85, 'street', 0, 1, '-1.6,-4.2,1.25:0,0,1.15:42', '-1.0,-2.9,1.45:0,0,1.40:42', dict(ex=(1., .8), g=(0, 1), from_=.72))]),
 ('youb', .70, [(2.6, 'you', -.03, .6, '-560,-700,330:0,0,130:56', '-590,-730,345:0,0,170:56', dict(ex=(.9, .16), dim=.25)), (2.9, 'you', .9, .7, '-420,-1050,120:60,-60,150:58', '-400,-1000,110:60,-60,190:58', dict(ex=(.17, .18))), (3.2, 'you', 2.0, .75, '1250,-900,560:0,0,170:50', '1330,-860,600:0,0,200:50', dict(ex=(.18, .20)))]),
 ('pool', .10, [(2.0, 'pool', 0, 1, '0,-34,38:0,0,0:60', '0,-27,31:0,0,0:60', dict(ex=(.5, .4), g=(0, 1), from_=.80))]),
 ('poolb', .55, [(2.6, 'air', -.02, 1, '-52,-78,38:0,0,10:54', '-56,-84,41:0,0,14:54', dict(ex=(1., .5), dim=.4)), (3.2, 'air', 1.6, 1, '-150,60,105:0,0,16:46', '-172,66,118:0,0,20:46', dict(ex=(.55, .6))), (2.8, 'air', 2.4, .9, '20,-44,7:0,0,17:62', '22,-49,7.5:0,0,22:62', dict(ex=(.5, .55)))]),
 ('burj', .15, [(3.6, 'tower', 0, 1, '-1050,-820,250:0,0,390:52', '-900,-700,270:0,0,400:52', dict(ex=(1., 1.))), (3.35, 'tower', 0, 1, '-620,-480,330:0,0,430:58', '-520,-400,330:0,0,440:58', dict(ex=(1., .6), g=(0, 6)))]),
 ('burjb', .60, [(4.4, 'gburj', 0, 1, '-900,-1500,900:0,0,60:42', '-1100,-1830,1080:0,0,90:42', dict(ex=(1., .6), front=1)), (2.8, 'gburj', 1.8, 1, '1500,-700,260:0,0,110:44', '1650,-770,300:0,0,130:44', dict(ex=(.6, .6), front=1))]),
 ('peak', .10, [(3.6, 'peak', 0, 1, '4300,-5200,3700:-300,200,3100:46', '3500,-4300,3560:-150,200,3080:46', dict(ex=(1.1, .7), g=(0, 1.35), from_=.45))]),
 ('peakb', .45, [(4.6, 'gpeak', 0, 1, '-2600,-4600,2500:0,0,150:46', '-3100,-5500,3000:0,0,300:46', dict(ex=(1., .6), front=2.4)), (2.8, 'gpeak', 2.0, 1, '4600,900,700:0,0,350:46', '5200,1000,850:0,0,450:46', dict(ex=(.6, .6), front=2.4))]),
 ('lake', .10, [(1.5, 'glake', -1.5, 1, '-300,-900,900:40,30,0:44', '-260,-760,760:40,30,0:44', dict(ex=(1., 1.), g=(0, 2.4), clear=.8))]),
 ('lakeb', .35, [(4.9, 'glake', 0, 1, '-5200,-9800,8200:0,0,-3300:46', '-6100,-11500,9500:0,0,-2600:46', dict(ex=(.9, .5), g=(2.4, 2.4), front=5)), (3.2, 'glake', 2.0, 1, '13500,-1500,3500:0,0,-1500:46', '16000,-1800,4200:0,0,-1200:46', dict(ex=(.5, .5), g=(2.4, 2.4), front=5))]),
 ('all', .35, [(6.9, 'gseas', -6.9, 1, '9000,-17000,2500:0,0,-6371:46', '3500,-17500,1200:0,0,-6371:44', dict(ex=(1., 1.), g=(0, 3.2), clear=.7, from_=.22))]),
 ('allb', .05, [(5.3, 'gseas', 0, 1, '2500,-29000,1000:0,0,-6371:46', '1500,-36000,2500:0,0,-6371:46', dict(ex=(.8, .5), g=(3.2, 3.2))), (3.0, 'gseas', 1.6, .8, '-9000,-15000,-2000:0,0,-5000:60', '-10500,-17500,-1500:0,0,-5000:60', dict(ex=(.5, .5), g=(3, 3)))]),
 ('twist', .10, [(4.0, 'atom', 0, 1, '3.4,-11.5,2.6:0,0,0:40', '1.2,-12.5,3.2:0,0,0:40', dict(ex=(1.2, 1.2), back=1)), (3.9, 'atom', 4.0, 1, '1.2,-12.5,3.2:0,0,0:40', '-1.,-19,4.:0,0,0:40', dict(ex=(1.2, 1.1), back=1)), (5.6, 'gseas', 4.2, .18, '-16000,-52000,9000:0,0,-6371:46', '-20000,-64000,12000:0,0,-6371:46', dict(ex=(.5, .42), g=(3, 3)))]),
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
        ch, a, b, w = VO[nm]; need = lead + b - a + .12; have = sum(s[0] for s in S); S = [list(s) for s in S]
        if have < need: S[-1][0] += need - have
        t0 = t
        for j, s in enumerate(S): i0 = round(t * FPS); n = round((t + s[0]) * FPS) - i0; o.append(dict(id=f'{nm}_{j}', scene=nm, t=i0 / FPS, i0=i0, n=n, set=s[1], f0=s[2], rate=s[3] / FPS, a=s[4], b=s[5], voice=t0 + lead, o=s[6])); t += s[0]
    return o
def cam(s, u):
    A, B = [[[float(v) for v in q.split(',')] for q in s[k].split(':')] for k in 'ab']; w = u; c = [[p * (1 - w) + q * w for p, q in zip(a, b)] for a, b in zip(A[:2], B[:2])]; return c[0], c[1], A[2][0] * (1 - w) + B[2][0] * w
def opt(s, k, u, d=0.):      # an option that runs from one value to another; from_ = where in the shot it starts
    v = s['o'].get(k, d)
    if not isinstance(v, tuple): return v
    if k == 'ex': dm = s['o'].get('dim', 0); w = 1. if not dm else min(1., max(0., (s['f0'] + s['rate'] * u * (s['n'] - 1)) / dm)); w = u if not dm else w ** .5; return v[0] * (v[1] / v[0]) ** w
    a = s['o'].get('from_', 0.); w = min(1., max(0., (u - a) / (1 - a))); return v[0] + (v[1] - v[0]) * w ** 1.6
EVENTS = ('title_0', 'dropb_0', 'house_0', 'glassb_0', 'melonb_0', 'youb_0', 'poolb_0', 'burjb_0', 'peakb_0', 'lakeb_0', 'allb_0')
if __name__ == '__main__':
    L = shots(); k = {}
    for s in L: print(f"{s['t']:6.2f} {s['n'] / FPS:4.1f}s {s['id']:9s} {s['set']:8s} voice {s['voice']:6.2f} from {s['f0']:g} to {s['f0'] + s['rate'] * (s['n'] - 1):.2f}"); k[s['set']] = k.get(s['set'], 0) + s['n']
    E = [(s['scene'], s['t']) for s in L if s['id'] in EVENTS]; print('film %.1f s, %d frames' % (L[-1]['t'] + L[-1]['n'] / FPS, sum(s['n'] for s in L)), k); print('gaps', [(b[0], round(b[1] - a[1], 1)) for a, b in zip(E, E[1:])])
