"""Compact copies of the simulations for helper machines.   python3 gpu/jpack.py pack STAGE [jfilm|tfilm]  -> out/jj/pk/STAGE.tar.xz      unpack STAGE  -> the files as jview.py reads them
Only moments the film shows; positions as 16-bit steps of the plane's own extent (1/65,000 of it); only pieces of the town that have moved."""
import sys, os, subprocess, shutil, numpy as np; R = os.environ.get('JROOT') or os.path.dirname(os.path.abspath(__file__)) + '/../out/jj'; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
def q16(x): a, b = x.min(0), x.max(0); s = np.maximum(b - a, 1e-6) / 65535; return np.round((x - a) / s).astype('u2'), a.astype('f8'), s.astype('f8')
def split(u): return np.stack([(u >> 8).astype('u1'), (u & 255).astype('u1')])      # high and low bytes apart: packs better
def need(st, film):
    F = __import__(film); e = {'k1000': ('k1000', 'orb')}.get(st, (st,)); n = len([q for q in os.listdir(f'{R}/{st}/s') if q[0].isdigit()]); S = set([0, 1])
    for q in F.S:
        if q['env'] in e:
            for s in range(q['n']): f = min(max(int(q['f0'] + s * q['rate']), 0), n - 1); S |= {f, min(f + 1, n - 1)}
    return sorted(S), n
def pack(st, film='jfilm'):
    T = f'{R}/pk/{st}'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T + '/s'); os.makedirs(T + '/L'); L, n = need(st, film); c = np.load(f'{R}/{st}/L/city.npz'); shutil.copy(f'{R}/{st}/s/mesh.npz', T + '/s'); open(T + '/n', 'w').write(str(n)); first = None; hit = set()
    np.savez(T + '/pose.npz', pose=np.array([np.load(f'{R}/{st}/s/{f:04d}.npz')['pose'] for f in range(n)]))
    if st == 'k1000':      # the orbit view asks for every fourth moment's scar
        L = sorted(set(L) | set(range(0, n, 4)))
    for f in L:
        z = np.load(f'{R}/{st}/s/{f:04d}.npz'); u, a, s = q16(z['full']); g = z['G']; np.savez(f'{T}/s/{f:04d}.npz', u=split(u), a=a, s=s, al=z['al'], pose=z['pose'], G=g.astype('f2') if abs(g).max() < 6e4 and abs(g).max() > 0 else g, SC=z['SC']); p = f'{R}/{st}/L/{f:04d}.npz'
        if not os.path.exists(p): continue
        z = np.load(p); x = z['x']
        if first is None: first = x; np.savez(T + '/L/x0.npz', x=x)
        mv = np.flatnonzero((np.abs(x - first).max(1) > 1e-4) | (np.abs(z['ang'] - c['A0'] if z['ang'].shape == c['A0'].shape else z['ang']).max(1) > 1e-4)); u, a, s = q16(x[mv]) if len(mv) else (np.zeros((0, 3), 'u2'), np.zeros(3), np.ones(3)); d = z['den']; o = {k: z[k] for k in z.files if k not in ('x', 'ang', 'off', 'den')}
        np.savez(f'{T}/L/{f:04d}.npz', mv=np.diff(mv, prepend=0).astype('i4'), u=split(u), a=a, s=s, ang=z['ang'][mv].astype('f2'), off=np.flatnonzero(z['off'] >= 0).astype('i4'), offv=z['off'][z['off'] >= 0].astype('f2'), den=np.where(d > 2e-5 * d.max(), d, 0).astype('f2'), **o)
    for q in ('city.npz', 'ej.npz'): os.path.exists(f'{R}/{st}/L/{q}') and shutil.copy(f'{R}/{st}/L/{q}', T + '/L')
    subprocess.run(f'cd {R}/pk && tar c {st} | xz -T1 -1 > {st}.tar.xz', shell=True, check=True); shutil.rmtree(T); print(st, len(L), 'moments', round(os.path.getsize(f'{R}/pk/{st}.tar.xz') / 1e6), 'MB')
def unpack(st):
    subprocess.run(f'cd {R}/pk && xz -dc {st}.tar.xz | tar x', shell=True, check=True); T = f'{R}/pk/{st}'; O = f'{R}/{st}'; [os.makedirs(O + q, exist_ok=True) for q in ('/s', '/L')]; j = lambda u: (u[0].astype('u2') << 8) | u[1]; n = int(open(T + '/n').read()); shutil.copy(T + '/s/mesh.npz', O + '/s'); P = np.load(T + '/pose.npz')['pose']
    for q in ('city.npz', 'ej.npz'): os.path.exists(f'{T}/L/{q}') and shutil.copy(f'{T}/L/{q}', O + '/L')
    c = np.load(O + '/L/city.npz'); x0 = np.load(T + '/L/x0.npz')['x'] if os.path.exists(T + '/L/x0.npz') else None
    for f in range(n):
        p = f'{T}/s/{f:04d}.npz'
        if not os.path.exists(p): np.savez(f'{O}/s/{f:04d}.npz', pose=P[f]); continue
        z = np.load(p); np.savez(f'{O}/s/{f:04d}.npz', full=(z['a'] + j(z['u']) * z['s']).astype('f4'), al=z['al'], pose=z['pose'], G=z['G'].astype('f4'), SC=z['SC']); p = f'{T}/L/{f:04d}.npz'
        if not os.path.exists(p): continue
        z = np.load(p); mv = np.cumsum(z['mv']); x = x0.copy(); x[mv] = (z['a'] + j(z['u']) * z['s']).astype('f4'); a = c['A0'].astype('f4').copy(); a[mv] = z['ang']; off = np.full(len(x0), -1., 'f4'); off[z['off']] = z['offv']; np.savez(f'{O}/L/{f:04d}.npz', x=x, ang=a, off=off, den=z['den'], **{k: z[k] for k in z.files if k not in ('mv', 'u', 'a', 's', 'ang', 'off', 'offv', 'den')})
    shutil.rmtree(T); print('unpacked', st, n)
if __name__ == '__main__':
    os.makedirs(R + '/pk', exist_ok=True); st = sys.argv[2]; pack(st, *sys.argv[3:4]) if sys.argv[1] == 'pack' else unpack(st)
