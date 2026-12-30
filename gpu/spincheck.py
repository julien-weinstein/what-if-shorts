# how fast the pieces of a simulated town turn, and whether they come to rest lying flat: python3 gpu/spincheck.py FOLDER_WITH_CITY_NPZ ..
import numpy as np, glob, sys
from scipy.spatial.transform import Rotation as R
for d in sys.argv[1:]:
    c=np.load(d+'/city.npz'); Z=c['Z']; FT=float(c['meta'][0] if 'meta' in c.files else c['FT']); f=sorted(glob.glob(d+'/[0-9]*.npz')); F=[np.load(q) for q in f]; A=[q['ang'] for q in F]; X=[q['x'] for q in F]; off=F[-1]['off']; L=Z.max(1); S=[];T=[]
    for k in range(len(f)-1):
        m=(off>=0)&(off<k*FT); g=(R.from_rotvec(A[k][m]).inv()*R.from_rotvec(A[k+1][m])).magnitude()/FT; S.append(g/6.283); T.append(g*L[m]/2)
    S=np.concatenate(S);T=np.concatenate(T); m=off>=0; e=np.eye(3)[Z.argmin(1)][m]; n=np.abs(R.from_rotvec(A[-1][m]).apply(e)[:,2]); low=(X[-1][m][:,2]<2)&(np.abs(X[-1][m]-X[-5][m]).max(1)<.05)
    print(d.split('/')[-1],len(f),'broken',m.sum(),'turns/s 50/95/99/max',np.round(np.percentile(S,[50,95,99,100]),2),'edge speed m/s 99/max',np.round(np.percentile(T,[99,100]),1),'resting',low.sum(),'lying flat',round(float((n[low]>.95).mean()),2) if low.any() else '-')
