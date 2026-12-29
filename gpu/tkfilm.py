# Shots of long-form #12 (monster truck) and Short #199 (boulder). Camera eye/target in truck lengths of a real truck (k units: the truck is 3.4 high, 5.6 long) relative to the subject; for the landing in metres.
# python3 gpu/tkfilm.py list|rlist        python3 gpu/tkfilm.py cmd SHOT a b PCT SPP OUT  -> shell command for the rented card
import sys, json
FPS = 30
def cam(e, g, fov, e2=None, g2=None, fov2=None, follow=1., tf=1., shake=.010): return dict(e=e, g=g, fov=fov, e2=e2 or e, g2=g2 or g, fov2=fov2 or fov, follow=follow, tf=tf, shake=shake)
STAGE = dict(k1=('lot', 1, 'kf', 'x'), h4=('suburb', 4, 'h4g/s', 'h4g/L'), h12=('hood', 12, 'h12g/s', 'h12g/L'), fl=('flats', 22, 'fl/s', 'fl/L'), st=('stadium', 38, 'st/s', 'st/L'), pw=('power', 62, 'pw/s', 'pw/L'), dt=('downtown', 125, 'dt/s', 'dt/L'), mg=('mega', 300, 'mg/s', 'mg/L'), land=('', 0, 'g4/s', 'g4/L'),
    r1=('lot', 1, 'r1', 'x'), r2=('suburb', 14 / 3.4, 'r2g/s', 'r2g/L'), r3=('hood', 60 / 3.4, 'r3g/s', 'r3g/L'), r4=('stadium', 150 / 3.4, 'r4/s', 'r4/L'), r5=('downtown', 360 / 3.4, 'r5/s', 'r5/L'), r6=('mega', 900 / 3.4, 'r6/s', 'r6/L'))
S = [  # name, stage, first step, seconds, camera, narration [(line, at)], share of the picture height the truck fills
 ('title', 'pw', 105, 4.6, cam((-6.6, 8.8, 3.4), (0, .4, 1.5), 44, (-5.8, 8.2, 3.0)), [('title', .15)], .60),
 ('s1a', 'k1', 10, 2.4, cam((3.6, 11.0, 2.3), (0, .3, 3.7), 54, (3.2, 9.2, 2.0), (0, .3, 1.4), follow=.85, shake=.004), [('s1', .1)], .45),
 ('s1b', 'k1', 26, 2.1, cam((8.8, 1.8, 2.5), (0, .2, 1.6), 50, (8.2, 1.4, 2.2), follow=.9, shake=.006), [], .55),
 ('s2a', 'h4', 20, 4.0, cam((-6.2, 9.4, 4.6), (0, 1.0, 1.3), 48, (-5.6, 8.6, 4.1)), [('s2', .1)], .50),
 ('s2b', 'h4', 140, 3.0, cam((7.0, 8.8, 5.2), (0, .8, 1.1), 48, (6.6, 8.2, 4.6), follow=.9), [('s2b', 2.4)], .50),
 ('s2c', 'h4', 212, 1.8, cam((8.4, 3.2, 4.6), (0, .5, 1.1), 48, (7.9, 2.8, 4.2)), [], .50),
 ('s3a', 'h12', 40, 4.4, cam((-6.4, 8.2, 3.6), (0, .6, 1.3), 48, (-5.6, 7.2, 2.9)), [('s3', .1)], .52),
 ('s3b', 'h12', 172, 3.4, cam((6.4, 11.0, 2.4), (0, .4, 1.6), 46, (5.8, 9.8, 2.2), follow=.8), [], .55),
 ('s3c', 'h12', 274, 1.8, cam((8.6, .8, 3.2), (0, .3, 1.3), 48, (8.1, .4, 2.8)), [], .55),
 ('s4a', 'fl', 30, 3.4, cam((-7.2, 8.2, 6.6), (0, .4, 1.1), 44, (-6.4, 7.4, 5.8)), [('s4', .1)], .50),
 ('s4b', 'fl', 132, 3.0, cam((7.4, 7.8, 5.8), (0, .4, 1.1), 44, (6.8, 7.0, 5.0)), [], .50),
 ('s4c', 'fl', 222, 2.4, cam((5.6, -7.4, 5.4), (0, .4, 1.1), 48, (5.2, -6.8, 5.0)), [], .50),
 ('s5a', 'st', 110, 4.2, cam((-7.6, 8.8, 7.4), (0, .4, .9), 44, (-6.8, 7.8, 6.8)), [('s5', .1)], .50),
 ('s5b', 'st', 190, 3.6, cam((8.0, -5.6, 6.4), (0, .2, .9), 48, (7.4, -5.0, 5.8)), [], .50),
 ('s6a', 'pw', 30, 3.4, cam((-8.4, 9.4, 5.0), (0, 1.0, 1.0), 44, (-7.4, 8.2, 4.3)), [('s6', .1)], .48),
 ('s6b', 'pw', 225, 3.4, cam((7.8, 9.6, 4.0), (0, .8, 1.2), 46, (6.8, 8.6, 3.2), follow=.8), [], .50),
 ('s6c', 'pw', 327, 2.0, cam((8.4, 3.6, 3.0), (0, .4, 1.3), 48, (7.8, 3.2, 2.7)), [], .55),
 ('s7a', 'dt', 110, 4.6, cam((-7.6, 8.6, 5.6), (0, .2, 1.2), 44, (-6.8, 7.6, 5.0)), [('s7', .1), ('s7b', 2.7)], .50),
 ('s7b', 'dt', 248, 3.2, cam((5.2, -7.6, 4.6), (0, .4, 1.1), 50, (4.9, -7.0, 4.2)), [], .50),
 ('s7c', 'dt', 345, 3.4, cam((7.4, 7.6, 6.6), (0, .3, 1.1), 44, (6.6, 6.8, 5.8)), [], .50),
 ('s8a', 'mg', 60, 4.4, cam((-7.4, 8.6, 3.6), (0, .4, 1.2), 46, (-6.4, 7.4, 2.7)), [('s8', .1)], .55),
 ('s8b', 'mg', 215, 4.2, cam((6.2, 10.6, 1.5), (0, .2, 1.6), 48, (5.6, 9.8, 1.3), follow=.55), [], .58),
 ('s8c', 'mg', 345, 3.6, cam((6.8, -7.4, 5.6), (0, 0, .9), 48, (6.2, -6.6, 5.0)), [], .50),
 ('s9a', 'land', 0, 5.2, cam((8600, 7400, 2300), (0, -300, 2900), 50, (8300, 7100, 2100), (0, -100, 2300), shake=3.), [('s9', .1)], .50),
 ('s9b', 'land', 156, 3.0, cam((65, 4300, 14), (0, 0, 2500), 78, (65, 4240, 14), (0, 0, 2000), shake=1.2), [], .60),
 ('s9c', 'land', 246, 4.4, cam((8300, -8900, 950), (0, 0, 1500), 41, (7900, -8500, 1000), (0, 100, 1250), shake=6.), [('s9b', .1)], .55),
 ('s9d', 'land', 378, 6.5, cam((5200, -5500, 6200), (0, 200, 600), 47, (4500, -4700, 5400), (0, 300, 300), shake=8.), [('s9c', .2)], .55),
 ('end', 'land', 590, 5.3, cam((4600, 5400, 3600), (0, 500, 300), 50, (4000, 4700, 3000), (0, 500, 300), shake=4.), [('end', .3)], .35)]
R = [  # upright, 1080 x 1920: name, stage, first step, seconds, camera, words, share
 ('r0', 'r5', 212, 2.2, cam((-4.6, 7.2, 6.2), (0, 0, 1.3), 58, (-4.2, 6.6, 5.7)), '', .40),
 ('r1', 'r1', 17, 2.3, cam((5.0, 6.8, 2.8), (0, .4, 1.5), 56, (4.4, 6.0, 2.3), (0, .4, .95), follow=.92, shake=.006), '2 METRES', .3),
 ('r2', 'r2', 20, 4.0, cam((-3.6, 7.6, 6.0), (0, .3, 1.3), 58, (-3.2, 7.0, 5.4)), '14 METRES', .35),
 ('r3', 'r3', 50, 4.0, cam((3.6, 8.4, 3.4), (0, 0, 1.5), 62, (3.2, 7.4, 2.8)), '60 METRES', .38),
 ('r4', 'r4', 95, 4.6, cam((-4.6, 8.0, 6.0), (0, 0, 1.2), 60, (-4.0, 7.2, 5.6)), '150 METRES', .36),
 ('r5', 'r5', 120, 4.8, cam((4.2, 7.4, 7.0), (0, 0, 1.2), 58, (3.6, 6.6, 6.2)), '360 METRES', .40),
 ('r6', 'r6', 60, 6.2, cam((-3.2, 9.0, 2.0), (0, 0, 1.6), 62, (-2.7, 7.4, 1.7)), '900 METRES', .42),
 ('r7', 'r6', 345, 3.9, cam((.8, -8.6, 6.4), (0, -2.2, .2), 62, (.6, -9.4, 7.0)), '', .3)]
def table(L):
    t = 0
    for s in L: print(f'{s[0]:6} {s[1]:5} steps {s[2]}-{s[2] + round(s[3] * FPS) - 1}  {int(t // 60)}:{t % 60:04.1f}  {s[3]:.1f} s  subject {s[6]:.0%} of the height'); t += s[3]
    print(f'total {t:.1f} s, {round(t * FPS)} frames')
ALL = {s[0]: s for s in S + R}
def cmd(name, a, b, pct, spp, out, step=1):      # a..b count from the start of the shot
    s = ALL[name]; town, k, D, L = STAGE[s[1]]; n = round(s[3] * FPS); c = dict(s[4], f0=s[2], n=n); r = name[0] == 'r'; B = '/w/v/bt/'; env = f"GPU=1 VY=70 CAMJ='{json.dumps(c)}'" + (f' TOWN={town} KT={k}' if town else '') + (' PORT=1' if r else '') + {'fl': ' DK=.45', 'h4': ' DK=1.0', 'st': ' DK=1.0', 'pw': ' DK=1.1', 'dt': ' DK=1.1', 'h12': ' DK=1.2'}.get(s[1], '') + (' DK=.012' if name == 'r7' else ' DK=.16' if name == 'end' else ' DK=.45' if name in ('r0', 'r4', 'r5') else ' DK=.9' if r else '')
    return f"env {env} python gpu/landview.py {B}{L} {B}{D} {out} {','.join(str(s[2] + q) for q in range(a, b + 1, step))} {pct} {spp} film"
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'list': table(S)
    if m == 'rlist': table(R)
    if m == 'jobs':      # film (S or R), percent, samples, step, frames per job -> one line per job: outdir and command
        L, pct, spp, step, per = dict(S=S, R=R)[sys.argv[2]], *sys.argv[3:5], int(sys.argv[5]), int(sys.argv[6]); only = sys.argv[7].split(',') if len(sys.argv) > 7 else None; J, c, w = [], [], 0
        for s in L:
            n = round(s[3] * FPS); a = 0
            if only and s[0] not in only: continue
            while a < n:
                b = min(n, a + (per - w) * step); c.append(cmd(s[0], a, b - 1, pct, spp, '/w/OUT/' + s[0], step)); w += len(range(a, b, step)); a = b
                if w >= per: J.append(c); c, w = [], 0
        if c: J.append(c)
        for c in J: print(' ; '.join(c))
    if m == 'cmd': print(cmd(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6], sys.argv[7]))
