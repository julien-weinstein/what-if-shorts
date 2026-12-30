# Thumbnail pictures of #15.   python3 (blender) gpu/t2thumb.py PCT SPP NAME=set,day,moment,cam ...   -> out/tt/th/NAME.jpg
import sys, os; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0]
import t2shoot as T
if __name__ == '__main__':
    os.makedirs('out/tt/th', exist_ok=True); D = T.Draw(int(sys.argv[1]), int(sys.argv[2]))
    for a in sys.argv[3:]: n, r = a.split('=', 1); q, day, f, c = r.split(';'); D.frame(dict(id=n, set=q, f0=float(f), rate=.15, n=1, a=c, b=c, o=dict(day=day), crash=1), 0, 'out/tt/th/' + n); print(n, flush=True)
