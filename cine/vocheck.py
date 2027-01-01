"""Does the narration play every recorded second once, in order, and nothing twice?   python3 cine/vocheck.py gpu/oxpost.py | gpu/nbpost.py ..
   Catches the narration mixer's calls and compares them with the recordings (long-form #17 v1 looped the last line of every chapter)."""
import sys, os, importlib, subprocess, collections
sys.path[:0] = ['gpu', 'cine']; import realmix
dur = lambda p: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
got = []; 
def fake(C, T, out, **k): got.append((C, T))
realmix.mix = fake; m = sys.argv[1]; sys.argv = [m]; M = importlib.import_module(os.path.basename(m)[:-3])
if hasattr(M, 'mix'): M.mix = fake
M.make(); C, T = got[0]; V = sorted((c for c in C if c[3].get('voice')), key=lambda c: c[0]); by = collections.defaultdict(list); bad = 0
for t, p, g, o in V:
    a = o.get('at', 0); D = dur(p); over = a + o['len'] - D; by[p].append((a, a + o['len'], t)); f = over > .002
    print(f"{t:7.2f} s  {os.path.basename(p):12s} {a:6.2f}-{a + o['len']:6.2f} of {D:6.2f}", f'   RUNS {over:.2f} s PAST THE END' if f else ''); bad += f
for x, y in zip(V, V[1:]):
    if x[0] + x[3]['len'] > y[0] + .25: print('   two lines at once at', round(y[0], 2)); bad += 1
for p, L in by.items():
    L.sort()
    for a, b in zip(L, L[1:]):
        if b[0] < a[1] - .002: print('   PLAYED TWICE', p, b[0], a[1]); bad += 1
        if b[0] > a[1] + .05: print('   left out', p, a[1], b[0])
print('faults:', bad)
