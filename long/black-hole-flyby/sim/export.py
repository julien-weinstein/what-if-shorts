import numpy as np, json, sys
from scan import *
from scipy.integrate import solve_ivp
q,vk,inc,node,ph,T=0.9,20,0.3,0.0,5.498,30.0
names,m,pos,vel=setup2(q,vk,inc,node,ph); N=len(m)
def f(t,y):
    p=y[:3*N].reshape(N,3); dp=p[None,:,:]-p[:,None,:]; r3=(np.sum(dp**2,-1)+1e-10)**1.5; np.fill_diagonal(r3,np.inf)
    return np.concatenate([y[3*N:],(G*np.sum(dp*(m[None,:,None]/r3[:,:,None]),1)).ravel()])
s=solve_ivp(f,(0,T),np.concatenate([pos.ravel(),vel.ravel()]),method='DOP853',rtol=1e-10,atol=1e-12,dense_output=True)
I={n:i for i,n in enumerate(names)}; E,B=I['Earth'],1
tc=np.linspace(0,T,200001); Yc=s.sol(tc); Pc=Yc[:3*N].T.reshape(-1,N,3)
dEB=np.linalg.norm(Pc[:,E]-Pc[:,B],axis=1); dSB=np.linalg.norm(Pc[:,0]-Pc[:,B],axis=1); tS=tc[dSB.argmin()]
grid=set(np.round(np.arange(0,T,0.02),6))|set(np.round(np.arange(9,17,0.002),6))
close=tc[dEB<0.08]; grid|=set(np.round(close[::1],6))   # every 0.00015 y (~1.3 h) when Earth is within 0.08 AU of the hole
tg=np.array(sorted(grid)); P=s.sol(tg)[:3*N].T.reshape(-1,N,3)
dd=np.linalg.norm(P[:,E]-P[:,B],axis=1); print('samples',len(tg),'min Earth-BH in export',dd.min()*149.6,'M km; true',dEB.min()*149.6)
S0=0; d3=lambda a,b: [round(float(x),5) for x in np.linalg.norm(P[:,a]-P[:,b],axis=1)]
out={'d':{'EB':d3(E,B),'ES':d3(E,0),'SB':d3(0,B)},'names':names,'t':[round(float(x-tS),5) for x in tg],'p':[[[round(float(v),4) if abs(v)>=1 else round(float(v),5) for v in P[k,i,:2]] for i in range(N)] for k in range(len(tg))]}
js='// Auto-generated from the N-body simulation (long/black-hole-flyby/sim/export.py). t = years from the black hole\'s closest pass by the Sun; p = [x, y] in AU per body.\nconst TRAJ = '+json.dumps(out,separators=(',',':'))+';\n'
open('/home/user/what-if-shorts/long/black-hole-flyby/traj.js','w').write(js); print(len(js)//1024,'KB')
