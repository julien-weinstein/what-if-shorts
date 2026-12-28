# where the wreckage is: python nstat.py downtown|metro   (heights and distances in funnel radii)
import numpy as np,sys
for sc,fs in [a for a in (('downtown',(150,300)),('metro',(200,400,600))) if a[0] in sys.argv]:
    for f in fs:
        z=np.load(f'/w/v/nd/{sc}/{f:04d}.npz'); cx,cy,R=z['c'][:3]; d=z['d']; r=np.hypot(d[:,0]-cx,d[:,1]-cy)/R; h=d[:,2]/R; x=z['x']; rx=np.hypot(x[:,0]-cx,x[:,1]-cy)/R; hx=x[:,2]/R
        print('ST',sc,f,'chunks h>.1 %.2f h>.5 %.2f h>1 %.2f'%tuple((h>a).mean() for a in (.1,.5,1)),'r of high ones',np.percentile(r[h>.3],[10,50,90]).round(2) if (h>.3).any() else '','blocks h>.05 %.2f h>.2 %.2f'%((hx>.05).mean(),(hx>.2).mean()),'r',np.percentile(rx[hx>.1],[10,50,90]).round(2) if (hx>.1).any() else '')
