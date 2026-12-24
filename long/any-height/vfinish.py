# Text, captions, sound and encoding for the vertical Shorts.   python vfinish.py still NAME k1,k2,.. out.jpg | sound NAME | make NAME
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jfinish as J; from jfinish import *; from vfilm import SHORTS
W, H = J.W, J.H = 1080, 1920; J.IN = os.environ.get('IN', 'out/jv')
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); J.VIG = (1 - .16 * np.clip(np.hypot((xx / W - .5) * .95, (yy / H - .5) * 1.05) * 1.5 - .35, 0, 1) ** 1.6)[..., None]; J.SHADE = (.26 * np.exp(-((yy / H - .74) / .07) ** 2) + .16 * np.clip(1 - yy / H / .3, 0, 1))[..., None]
NAME = {53: ('GARY', 'crash test dummy'), 61: ('GARY', 'crash test dummy'), 83: ('LEO', 'your best friend')}
CTA = dict(land='', gary='', bag='', tower='NOW SAVE LEO')
def fit(txt, size, w, wt='Black'):
    while F(size, wt).getlength(txt) > w: size -= 2
    return size
def wrap(tx, ft, w):
    ws_ = tx.split()
    for n in (1, 2, 3):   # fewest lines, split as evenly as possible
        best = None
        def cuts(i, k):
            if k == 1: yield [ws_[i:]]; return
            for j in range(i + 1, len(ws_) - k + 2):
                for r in cuts(j, k - 1): yield [ws_[i:j]] + r
        if len(ws_) < n: break
        for c in cuts(0, n):
            m = max(ft.getlength(' '.join(l)) for l in c)
            if best is None or m < best[0]: best = (m, [' '.join(l) for l in c])
        if best[0] <= w: return best[1]
    return best[1]
def captions(q):   # film phrases that are spoken inside the cuts, in seconds of the Short
    out, t = [], 0.
    for a, b in q['cuts']:
        A, B = a / FPS_, b / FPS_
        for p0, p1, tx in TL['phrases']:
            if A - .06 <= p0 < B - .25: out.append((t + max(0, p0 - A), t + min(p1, B) - A, tx))
        t += B - A
    return out
def frame(nm, k):
    Q = SHORTS[nm]; f = Q['fr'][k]; t = k / FPS_; L = len(Q['fr']) / FPS_; i, u, s, n, first = FR[f]; q = S[i]; im = J.base(f, q, s); n = n / FPS_
    if nm == 'land' and q['sc'] == 'force': pass
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = fade(t, -1, 2.7, .3); hd = cl((t - 2.6) / .25); mid = W / 2
    if q.get('napkin'):
        im = Image.fromarray(cv2.convertScaleAbs(cv2.GaussianBlur(np.array(im), (0, 0), 16), alpha=.74)); n0 = paper().copy(); nd = ImageDraw.Draw(n0); ink = (28, 52, 130, 255); fi = F(74, 'BlackItalic'); t1, t2, t3 = ws(q, 'height'), ws(q, 'distance'), ws(q, 'hard')
        if s > t1: nd.text((450, 115), 'height you fell', font=fi, fill=ink, anchor='mm')
        if s > t2 - .4: nd.line((110, 200, 110 + 680 * cl((s - t2 + .4) / .3), 196), fill=ink, width=9)
        if s > t2: nd.text((450, 280), 'distance you stop in', font=fi, fill=ink, anchor='mm')
        if s > t3 - .3: nd.text((450, 425), '= how hard the', font=fi, fill=(200, 40, 30, 255), anchor='mm'); nd.text((450, 515), 'ground hits you', font=fi, fill=(200, 40, 30, 255), anchor='mm')
        n0 = n0.rotate(-3, expand=True, resample=Image.BICUBIC); sh = Image.new('RGBA', n0.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 110), mask=n0.split()[3]); p = ((W - n0.width) // 2, 480); lay.alpha_composite(sh, (p[0] + 12, p[1] + 16)); lay.alpha_composite(n0, p)
    if o > 0:
        a, b, c = Q['t']; z = fit(b, 290, 960); T(d, (mid, 262), a, fit(a, 84, 940), WH, 'mm', o); T(d, (mid, 430), b, z, YL, 'mm', o); T(d, (mid, 600), c, fit(c, 74, 940), WH, 'mm', o)
    if q.get('hud') and hd > 0 and i != 109:
        h = Image.new('RGBA', (W, H), (0, 0, 0, 0)); J.hud(ImageDraw.Draw(h), q, s, 1.); h = h.crop((0, 0, 500, 300)); h.putalpha(h.split()[3].point(lambda v: int(v * hd))); lay.alpha_composite(h, (0, 150))
    R = W - 64
    if i in NAME and t > 0:
        a, b = NAME[i]; g = fade(s if i != 53 else t, .3 if t > 3 else 2.75, n - .05); y = 960; T(d, (80, y), a, 120, YL, a=g); T(d, (84, y + 122), b, 52, WH, a=g, w='Bold')
    if q.get('force'):
        m, e = q['force']; c = RD if m > 20 else GR; t1 = .5 if q['sc'] != 'force' else ws(q, 'sixty') - .1; t1 = ws(q, 'hundred', -1) - .8 if q['sc'] == 'sensor' else t1; t1 = max(.4, min(t1, n - 1.6)); T(d, (mid, 250), e, 66, WH, 'mm', fade(s, .15), w='ExtraBold'); k_ = cl((s - t1) / .7)
        if k_ > 0: T(d, (mid, 425), f'{m * e3(k_):.0f}×', 280, c, 'mm'); T(d, (mid, 595), 'YOUR OWN WEIGHT' if q['sc'] != 'sensor' else 'HIS OWN WEIGHT', 66, WH, 'mm', cl((s - t1) / .2))
    if q.get('split'):
        xa, xb = 280, 800; T(d, (xa, 240), 'STRAIGHT', 76, RD, 'mm'); T(d, (xb, 240), 'BENT', 76, GR, 'mm')
        if q['split'] == 2: t1 = ws(q, 'half') - .3; t2 = ws(q, 'seven') - .05; T(d, (xa, 325), 'stops in 5 cm', 50, WH, 'mm', fade(s, .3), w='Bold'); T(d, (xb, 325), 'stops in 50 cm', 50, WH, 'mm', fade(s, t1), w='Bold'); stamp(d, (xa, 475), '60×', 210, s, .5, RD); stamp(d, (xb, 475), '7×', 210, s, t2, GR)
    if q.get('wind'): T(d, (mid, 260), 'LIGHT WIND', 104, WH, 'mm', fade(s, .1)); T(d, (mid, 375), '15 km/h', 104, YL, 'mm', fade(s, .1)); v = (s * .7) % 1; [d.line((300 + 180 * j + 70 * v, 475, 400 + 180 * j + 70 * v, 475), fill=(255, 255, 255, 190), width=9) for j in range(3)]
    if q.get('off'):
        C, V = take('drop'); x = C[min(len(C) - 1, int(q['tf'](s) * 120))][0]; T(d, (R, 206), 'PUSHED SIDEWAYS', 46, WH, 'ra', w='Bold'); T(d, (R, 256), f'{x:.1f} m', 140, RD if x > 7 else YL, 'ra'); T(d, (R, 410), 'edge of the bag: 7 m', 42, WH, 'ra', w='Bold')
    if q.get('alt'): T(d, (R, 210), q['alt'], 170, YL, 'ra', fade(s, .1) * hd)
    if q.get('left'):
        C, V = take('go'); r = 233 - (C[min(len(C) - 1, int(q['tf'](s) * 120))][2] - C[0][2]); T(d, (R, 206), 'TO THE ROOF', 48, WH, 'ra', w='Bold'); T(d, (R, 260), f'{r:.0f} m' if r > .5 else 'ABOVE IT', 150 if r > .5 else 104, YL if r > .5 else GR, 'ra')
    if CTA[nm] and t > L - 2.0: g = fade(t, L - 2.0, 1e9, .2); T(d, (mid, 1370), CTA[nm], 120, YL, 'mm', g); T(d, (mid, 1475), 'full video linked below', 58, WH, 'mm', g, w='Bold')
    ny = 1475
    for a0, b0, tx in Q.setdefault('cap', captions(Q)):
        if a0 - .04 <= t < b0:
            ft = F(80, 'Black'); ls = wrap(tx, ft, 850); ny = 1475 - 92 * len(ls) - 4
            for j, l in enumerate(ls): d.text((mid, 1475 - 92 * (len(ls) - 1 - j)), l, font=ft, fill=(255, 255, 255, 255), anchor='mm', stroke_width=8, stroke_fill=(*INK, 245))
            break
    if not CTA[nm] and t > L - 1.6: T(d, (mid, ny), 'full video linked below', 54, YL, 'mm', fade(t, L - 1.6, 1e9, .2), w='ExtraBold')
    im = im.convert('RGBA'); im.alpha_composite(lay); return im.convert('RGB')
def sound(nm):
    import jsound; from narrated import mix; Q = SHORTS[nm]; vo, cu, qt, t = [], [(0., 'boom', .8, 4)], [], 0.; L = len(Q['fr']) / FPS_
    for a, b in Q['cuts']:
        A, B = a / FPS_, b / FPS_
        for f, a0, a1, at_ in TL['voice']:
            lo, hi = max(A, at_), min(B, at_ + a1 - a0)
            if hi - lo > .05: vo.append((f, a0 + lo - at_, a0 + hi - at_, t + lo - A))
        for c, k, g, dd in jsound.C:
            long_ = k in ('wind', 'rumble')
            if long_ and c < B - .2 and c + dd > A + .3: x = max(c, A - .1); cu.append((max(0, t + x - A), k, g, min(c + dd, B + .3) - x))
            elif not long_ and A - .04 <= c < B - .05: cu.append((t + max(0, c - A), k, g, dd))
        for x, y in jsound.QUIET:
            if y > A and x < B: qt.append((t + max(x, A) - A, t + min(y, B) - A))
        t += B - A
    cu.sort(); print(nm, 'voice', [(round(v[3], 2), round(v[2] - v[1], 2)) for v in vo]); wav = f'out/v_{nm}_long.wav'; mix(D, dict(voice=vo, chapters=[('x', 0.)], total=L + 1.6), cu, wav, dict(x=Q['mus']), qt); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', f'atrim=0:{L},afade=t=out:st={L - .12}:d=0.12', f'out/v_{nm}.wav'], check=True); os.unlink(wav)
if __name__ == '__main__':
    nm = sys.argv[2]
    if sys.argv[1] == 'still':
        ks = [int(float(x) * len(SHORTS[nm]['fr'])) for x in sys.argv[3].split(',')]; c = 6; sh = Image.new('RGB', (400 * c, 711 * -(-len(ks) // c))); [sh.paste(frame(nm, k).resize((400, 711), Image.LANCZOS), ((j % c) * 400, (j // c) * 711)) for j, k in enumerate(ks)]; sh.save(sys.argv[4], quality=88)
    if sys.argv[1] == 'sound': sound(nm)
    if sys.argv[1] == 'make':
        out = f'videos/jump-short-{nm}.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS_), '-i', '-', '-i', f'out/v_{nm}.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-threads', '1', out], stdin=subprocess.PIPE)
        for k in range(len(SHORTS[nm]['fr'])): p.stdin.write(frame(nm, k).tobytes())
        p.stdin.close(); assert p.wait() == 0; print('made', out)
