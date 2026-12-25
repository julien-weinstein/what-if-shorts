# python softbump_rough.py sim K   -> run attempt K;   draw -> rough clip out/rough/softbump.mp4 (constant real-time speed, no styling)
import sys, cv2, subprocess; sys.path.insert(0, 'blender')
from softcar import *
ATT = [('a', .15, 100, 1.7, .02), ('b', .3, 100, 4.6, .02), ('c', 1., 100, 5., .02), ('d', 3., 100, 5., .02), ('e', 12., 100, 7.5, .004), ('f', 12., 300, 10.5, .02)]; LEAD = [.25, .35, .35, .35, .5, .7]
if sys.argv[1] == 'sim':
    n, h, kmh, T, yaw = ATT[int(sys.argv[2])]; c, X, A, E, dt = go(h, kmh, T, fps=120, yaw=yaw); np.savez(f'out/bl/soft/{n}.npz', X=X, A=A, dt=dt, E=E); cm, fw, up = pose(c, X); v = np.gradient(cm, dt, axis=0); z = cm[:, 2] - cm[0, 2]
    L = [(round(i * dt, 1), round(float(v[i - 6, 2]), 1), round(float(v[i:i + 20, 2].max()), 1)) for i in range(20, len(z) - 20) if v[i - 6, 2] < -3 and v[i, 2] - v[i - 6, 2] > 2.5]; ke = [f'{t}s {np.linalg.norm(v[int(t / dt)]):.0f}' for t in np.arange(1, T, 1)]
    print(n, 'peak', round(z.max(), 1), 't', round(z.argmax() * dt, 2), 'landing (t, down, up)', L[::6][:4], 'speed m/s', ke[-5:], 'end up.z', round(float(up[-1, 2]), 2), 'x,y', cm[-1, :2].round(1), 'length/height left', [round(float(np.ptp((X[-1][:c['n']] - cm[-1]) @ q)), 2) for q in (fw[-1], up[-1])], 'torn wheels', [int(np.linalg.norm(X[-1, c['n'] + w] - cm[-1]) > 2.6) for w in range(4)])
else:
    W, H, FPS = 720, 1280, 30; c = build(); G = c['G']; n = c['n']; ID = {tuple(g): i for i, g in enumerate(G)}; F = {}
    for i in range(NX - 1):
        for j in range(NY - 1):
            for k in range(5):
                q = [ID.get((i + a, j + b, k + d)) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
                if None in q: continue
                for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): t = tuple(q[a] for a in f); F.setdefault(tuple(sorted(t)), []).append((t, k, f, i))
    S_ = [v[0] for v in F.values() if len(v) == 1]; Fq = np.array([s[0] for s in S_]); glass = np.array([s[1] >= 3 and 0 < 1 and not (s[2] == (1, 5, 7, 3)) and XS[s[3]] < 1.0 for s in S_]); col = np.where(glass[:, None], [70, 50, 38], [45, 40, 215]).astype(float); lt = np.array([.35, .25, .9]); lt /= np.linalg.norm(lt)
    P_ = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart out/rough/softbump.mp4'.split(), stdin=subprocess.PIPE); film = 0
    def txt(im, s, y, k, col):
        (w, _), _ = cv2.getTextSize(s, cv2.FONT_HERSHEY_DUPLEX, k, 4); k *= min(1, (W - 40) / w); (w, _), _ = cv2.getTextSize(s, cv2.FONT_HERSHEY_DUPLEX, k, 4)
        for c_, t in (((25, 25, 25), 16), (col, 4)): cv2.putText(im, s, ((W - w) // 2, y), cv2.FONT_HERSHEY_DUPLEX, k, c_, t, cv2.LINE_AA)
    for a, (nm, h, kmh, T, yaw) in enumerate(ATT):
        Z = np.load(f'out/bl/soft/{nm}.npz'); X, A, dt = Z['X'], Z['A'], float(Z['dt']); c = build(yaw=yaw); m = c['M'][:n]; cm = (X[:, :n] * m[None, :, None]).sum(1) / m.sum(); ws = np.exp(-(np.arange(-40, 41) / 18.) ** 2); ws /= ws.sum(); lead = LEAD[a]; v = kmh / 3.6; pre = np.arange(-int(lead / dt) - 60, 0) * dt * v; cs = np.concatenate([cm[0] + np.stack([pre, pre * 0, pre * 0], 1), cm]); cs = np.stack([np.convolve(np.pad(cs[:, q], 40, 'edge'), ws, 'valid') for q in range(3)], 1); np0 = len(pre); L = 4 * h
        for i in range(int((T + lead) * FPS) - 1):
            t = i / FPS - lead; s = t / dt; k0 = int(max(0, s)); fr = max(0, s) - k0; k1 = min(k0 + 1, len(X) - 1); Q = X[k0] * (1 - fr) + X[k1] * fr; an = A[k0] * (1 - fr) + A[k1] * fr
            if t < 0: Q = Q + [v * t, 0, 0]; an = an + v * t / WR
            ct = cs[int(min(len(cs) - 1, s + np0))]; D = (9, 11, 13, 15, 38, 13)[a]; D = D + (25 * max(0, 1 - max(0, t) / .8) if a == 5 else 0); eye = ct + [D * .42, -D, 1.4 + D * .10 + (.3 if a < 5 else .9) * ct[2]]; tg = ct * [1, 1, .85 if a < 5 else 1] + [.02 * D, 0, .07 * D]; f = tg - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); FL = H / 2 / math.tan(math.radians(25))
            def pr(p): q = np.atleast_2d(p) - eye; d = np.maximum(q @ f, .3); return np.stack([W / 2 + q @ r / d * FL, H / 2 - q @ u / d * FL], 1), d
            im = np.full((H, W, 3), (238, 208, 168), 'u1'); hz = int(H / 2 + f[2] / math.hypot(f[0], f[1]) * FL); cv2.rectangle(im, (0, max(0, hz)), (W, H), (95, 170, 120), -1)
            def poly(p, c_): q, d = pr(p); cv2.fillPoly(im, [np.clip(q, -8000, 8000).astype('i4')], c_, cv2.LINE_AA) if d.min() > .31 else None
            x0 = eye[0] - 120
            for y0 in (24,):
                for b in range(int(x0 // 12) * 12, int(x0) + 260, 12): g = np.random.default_rng(abs(b) + 7); hh = g.uniform(5, 12); poly([(b, y0, 0), (b + 11, y0, 0), (b + 11, y0, hh), (b, y0, hh)], tuple(int(q) for q in g.uniform(150, 225, 3)))
            for b in range(int(x0 // 5) * 5, int(x0) + 240, 5): poly([(b, 4.2, 0), (b + 5.1, 4.2, 0), (b + 5.1, -4.2, 0), (b, -4.2, 0)], (98, 98, 102))
            for b in range(int(x0 // 4) * 4, int(x0) + 240, 4): poly([(b, -.08, .0), (b + 2, -.08, .0), (b + 2, .08, .0), (b, .08, .0)], (225, 225, 225))
            xs = np.linspace(-L / 2, L / 2, 33); zs = h * np.cos(np.pi * xs / L); order = np.argsort(-abs(xs[:-1] - eye[0]))
            for b in order: poly([(xs[b], -4.2, zs[b]), (xs[b + 1], -4.2, zs[b + 1]), (xs[b + 1], 4.2, zs[b + 1]), (xs[b], 4.2, zs[b])], (30, 185, 245) if b % 4 < 2 else (45, 45, 50))
            poly([(x, -4.2, z) for x, z in zip(xs, zs)] + [(L / 2, -4.2, 0), (-L / 2, -4.2, 0)], (25, 165, 225))
            nd = Q[:n]; gz = np.where(abs(nd[:, 0]) < L / 2, h * np.cos(np.pi * np.clip(nd[:, 0], -L / 2, L / 2) / L), 0) + .01; sh = np.stack([nd[:, 0], nd[:, 1], gz], 1); hu = cv2.convexHull(np.clip(pr(sh)[0], -8000, 8000).astype('f4')).astype('i4'); ov = im.copy(); cv2.fillPoly(ov, [hu], (40, 40, 40)); im = cv2.addWeighted(ov, .45, im, .55, 0)
            q, d = pr(Q); V = Q[Fq]; N_ = np.cross(V[:, 2] - V[:, 0], V[:, 3] - V[:, 1]); N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-9; ce = V.mean(1); N_ *= np.sign((N_ * (ce - ct)).sum(1))[:, None]; br = np.clip(.62 + .42 * (N_ @ lt), .3, 1.1); items = [(d[Fq[b]].mean(), 0, b) for b in range(len(Fq))]
            cmn = nd.mean(0); lf = (nd[G[:, 1] > 4].mean(0) - nd[G[:, 1] < 2].mean(0)); lf /= np.linalg.norm(lf)
            for w in range(4): items.append((d[n + w] - .25, 1, w))
            for _, ty, b in sorted(items, key=lambda e: -e[0]):
                if ty == 0: cv2.fillPoly(im, [np.clip(q[Fq[b]], -8000, 8000).astype('i4')], tuple(float(z) for z in np.minimum(255, col[b] * br[b])), cv2.LINE_AA)
                else:
                    e1 = np.cross(lf, [0, 0, 1.]); e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > .1 else np.array([1., 0, 0]); e2 = np.cross(lf, e1); th = np.linspace(0, 2 * np.pi, 22); o = lf * (.08 if b % 2 == 0 else -.08)
                    for R, c_, oo in ((WR, (28, 28, 28), -o), (WR, (28, 28, 28), o), (.2, (195, 195, 195), o)): cv2.fillPoly(im, [np.clip(pr(Q[n + b] + oo + R * (np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2))[0], -8000, 8000).astype('i4')], c_, cv2.LINE_AA)
                    s1 = np.cos(an[b]) * e1 + np.sin(an[b]) * e2; l = np.clip(pr(np.stack([Q[n + b] + o - .19 * s1, Q[n + b] + o + .19 * s1]))[0], -8000, 8000).astype('i4'); cv2.line(im, tuple(int(z) for z in l[0]), tuple(int(z) for z in l[1]), (70, 70, 70), 2, cv2.LINE_AA)
            if a == 0: txt(im, 'What if speed bumps', 140, 1.6, (255, 255, 255)); txt(im, 'kept getting TALLER?', 225, 2., (60, 210, 255))
            else: txt(im, f'{h * 100:.0f} cm' if h < 1 else f'{h:.0f} m', 150, 3.2, (60, 210, 255)); txt(im, f'{kmh} km/h', 225, 1.3, (255, 255, 255))
            if a == 5 and t > .1: im[90:260] = im[90:260]; txt(im, f'{max(0, ct[2] - .5):.0f} m up', 310, 1.6, (255, 255, 255))
            P_.stdin.write(im.tobytes()); film += 1 / FPS
    P_.stdin.close(); P_.wait(); print('film', film)
