# Things in the film: collision shapes and mass (physics), shared with the renderer (models.py draws the same kinds).
import math
def B(x, y, z, sx, sy, sz, e=(0, 0, 0)): return ('box', (x, y, z), (sx / 2, sy / 2, sz / 2), e)
def ring(n, r, h, th, z=0, a0=0, a1=360):   # a round wall made of slabs
    o = []
    for i in range(n): a = math.radians(a0 + (i + .5) * (a1 - a0) / n); w = 2 * (r + th / 2) * math.tan(math.radians((a1 - a0) / n / 2)) * 1.05; o.append(('box', (r * math.cos(a), r * math.sin(a), z), (th / 2, w / 2, h / 2), (0, 0, math.degrees(a))))
    return o
def bowl(R, d, n=16, m=3, th=.012):         # open bowl: tilted slabs in rings, flat bottom
    o = [('cylinder', (0, 0, th / 2), (R * .42, th / 2), (0, 0, 0))]
    for j in range(m):
        u0, u1 = j / m, (j + 1) / m; r0, r1 = R * (.40 + .60 * math.sin(u0 * math.pi / 2)), R * (.40 + .60 * math.sin(u1 * math.pi / 2)); z0, z1 = d * (1 - math.cos(u0 * math.pi / 2)), d * (1 - math.cos(u1 * math.pi / 2)); L = math.hypot(r1 - r0, z1 - z0); t = math.degrees(math.atan2(z1 - z0, r1 - r0))
        for i in range(n): a = 2 * math.pi * (i + .5) / n; r = (r0 + r1) / 2; o.append(('box', (r * math.cos(a), r * math.sin(a), (z0 + z1) / 2 + th / 2), (L / 2 * 1.08, r1 * math.tan(math.pi / n) * 1.06, th / 2), (0, -t, math.degrees(a)), 'zyx'))
    return o
K = dict(
 melon=(4., [('ellipsoid', (0, 0, 0), (.115, .15, .115), (0, 0, 0))]), orange=(.2, [('sphere', (0, 0, 0), (.04,), (0, 0, 0))]), bigorange=(.2, [('sphere', (0, 0, 0), (.09,), (0, 0, 0))]),
 ball=(.43, [('sphere', (0, 0, 0), (.11,), (0, 0, 0))]),
 mug=(.35, ring(12, .040, .095, .006) + [('cylinder', (0, 0, -.044), (.038, .004), (0, 0, 0))] + [B(.043 + .030 * math.cos(math.radians(a)), 0, .032 * math.sin(math.radians(a)), .009, .012, .020, (0, -a, 0)) for a in range(-80, 81, 32)]),
 bowl=(.9, bowl(.16, .085)), chair=(5., [B(0, 0, .45, .42, .42, .04), B(0, -.19, .72, .40, .03, .46)] + [B(x, y, .215, .035, .035, .43) for x in (-.18, .18) for y in (-.18, .18)]),
 vase=(.8, [('cylinder', (0, 0, .0), (.05, .12), (0, 0, 0))]), clock=(.6, [B(0, 0, 0, .18, .06, .20)]), frame=(.4, [B(0, 0, 0, .20, .025, .26, (-8, 0, 0))]), plant=(1.5, [('cylinder', (0, 0, -.06), (.07, .07), (0, 0, 0)), ('sphere', (0, 0, .12), (.10,), (0, 0, 0))]),
 bookA=(.6, [B(0, 0, 0, .04, .17, .24)]), bookB=(.5, [B(0, 0, 0, .03, .15, .21)]), bookC=(.8, [B(0, 0, 0, .055, .18, .26)]),
 car=(1300., [B(0, 0, -.13, 1.78, 4.35, .62), ('box', (0, -.25, .42), (.72, 1.15, .26), (0, 0, 0))] + [('sphere', (x, y, -.42), (.30,), (0, 0, 0)) for x in (-.70, .70) for y in (-1.35, 1.38)]),
 bus=(11000., [B(0, 0, .1, 2.5, 11.3, 2.7)] + [('sphere', (x, y, -1.15), (.45,), (0, 0, 0)) for x in (-.8, .8) for y in (-3.6, 3.8)]),
 sofa=(45., [B(0, 0, -.12, 2.0, .9, .36), B(0, -.36, .2, 2.0, .2, .5), B(-.92, 0, .1, .18, .9, .3), B(.92, 0, .1, .18, .9, .3)]), bin=(14., [('cylinder', (0, 0, 0), (.29, .5), (0, 0, 0))]), bed=(60., [B(0, 0, -.05, 1.5, 2.05, .45), B(0, 1.0, .3, 1.5, .08, .8)]), tub=(90., [B(0, 0, -.25, .7, 1.6, .06), B(-.36, 0, 0, .07, 1.6, .5), B(.36, 0, 0, .07, 1.6, .5), B(0, .8, 0, .75, .07, .5), B(0, -.8, 0, .75, .07, .5)]), piano=(250., [B(0, 0, 0, 1.5, .6, 1.2), B(0, .4, -.1, 1.45, .3, .2)]), fridge=(80., [B(0, 0, 0, .7, .7, 1.75)]))
def geoms(kind, cls=''):
    m, G = K[kind]; vol = lambda g: {'box': lambda s: 8 * s[0] * s[1] * s[2], 'sphere': lambda s: 4.19 * s[0] ** 3, 'cylinder': lambda s: 6.28 * s[0] ** 2 * s[1], 'ellipsoid': lambda s: 4.19 * s[0] * s[1] * s[2]}[g[0]](g[2]); T = sum(vol(g) for g in G); x = ''
    for g in G:
        e = g[3]
        if len(g) > 4: a, b = math.radians(e[2]), math.radians(e[1]); q = (math.cos(a/2) * math.cos(b/2), -math.sin(a/2) * math.sin(b/2), math.cos(a/2) * math.sin(b/2), math.sin(a/2) * math.cos(b/2)); o = 'quat="%.5f %.5f %.5f %.5f"' % q
        else: o = f'euler="{e[0]} {e[1]} {e[2]}"'
        x += f'<geom type="{g[0]}" pos="{g[1][0]:.4f} {g[1][1]:.4f} {g[1][2]:.4f}" size="{" ".join("%.4f" % s for s in g[2])}" {o} mass="{m * vol(g) / T:.5f}" {cls}/>'
    return x
def prop(name, kind, pos, euler=(0, 0, 0), free=True): return f'<body name="{name}|{kind}" pos="{pos[0]:.4f} {pos[1]:.4f} {pos[2]:.4f}" euler="{euler[0]} {euler[1]} {euler[2]}">' + ('<freejoint/>' if free else '') + geoms(kind) + '</body>'
