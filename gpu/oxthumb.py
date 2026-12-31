"""Pictures for the thumbnail of long-form #17: blender-env python gpu/oxthumb.py SET OUT PCT SPP EX 't|ex,ey,ez:tx,ty,tz:FOV' .."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]; import cv2, oxlook as O, oxout as T
w, out, pct, spp, ex = sys.argv[1:6]; S = T.Out(w, int(pct), int(spp)); X = [float(v) for v in ex.split(',')]
for j, a in enumerate(sys.argv[6:]): t, c = a.split('|'); e, g, f = c.split(':'); L = S.draw(float(t), .004, eval(e), eval(g), float(f), os.path.abspath(out)); x = O.film(O.bloom(L * X[min(j, len(X) - 1)])); cv2.imwrite(f'{out}{j}.jpg', (x[..., ::-1] * 255 + .5).clip(0, 255).astype('u1'), [1, 96]); print('SAVED', j, flush=True)
