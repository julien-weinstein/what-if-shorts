import numpy as np, sys, json
from scan import *
from scipy.integrate import solve_ivp
q,vk,inc,node,ph=map(float,sys.argv[1:6]); T=float(sys.argv[6]) if len(sys.argv)>6 else 40
names,m,pos,vel=setup2(q,vk,inc,node,ph); N=len(m)
def f(t,y):
    p=y[:3*N].reshape(N,3); dp=p[None,:,:]-p[:,None,:]; r3=(np.sum(dp**2,-1)+1e-10)**1.5; np.fill_diagonal(r3,np.inf)
    return np.concatenate([y[3*N:],(G*np.sum(dp*(m[None,:,None]/r3[:,:,None]),1)).ravel()])
s=solve_ivp(f,(0,T),np.concatenate([pos.ravel(),vel.ravel()]),method='DOP853',rtol=1e-10,atol=1e-12,dense_output=True)
t=np.linspace(0,T,120000); Y=s.sol(t); P=Y[:3*N].T.reshape(-1,N,3); V=Y[3*N:].T.reshape(-1,N,3)
I={n:i for i,n in enumerate(names)}; E,S,B,Mo=I['Earth'],0,1,I['Moon']
dEB=np.linalg.norm(P[:,E]-P[:,B],axis=1); dES=np.linalg.norm(P[:,E]-P[:,S],axis=1); dSB=np.linalg.norm(P[:,S]-P[:,B],axis=1); dEM=np.linalg.norm(P[:,E]-P[:,Mo],axis=1)
AU=1.496e8
k=dEB.argmin(); ks=dSB.argmin(); print(f"Sun-BH closest {dSB[ks]:.3f} AU at t={t[ks]:.3f}y, rel speed {np.linalg.norm(V[ks,S]-V[ks,B])*4.74:.1f} km/s")
print(f"Earth-BH first-pass closest: ", end='')
# local minima of dEB
mins=[i for i in range(1,len(t)-1) if dEB[i]<dEB[i-1] and dEB[i]<dEB[i+1] and dEB[i]<0.6]
for i in mins[:12]: print(f"\n  t={t[i]:.3f}y d={dEB[i]:.4f} AU = {dEB[i]*AU/1e6:.2f} M km, speed {np.linalg.norm(V[i,E]-V[i,B])*4.74:.0f} km/s, tide×Sun {1/dEB[i]**3:.0f}, Earth-Sun {dES[i]:.2f} AU", end='')
print()
# when BH crosses 30 AU, 5.2 AU from Sun
for R in [100,50,30,10,5.2,2]:
    j=np.argmax(dSB<R) if (dSB<R).any() else None
    if j: print(f"BH within {R} AU of Sun at t={t[j]:.2f} (that's {t[ks]-t[j]:.2f} y before Sun closest)")
# Moon separation time
j=np.argmax(dEM>0.02); print('Moon > 0.02 AU from Earth at t=',t[j], 'Earth-BH then',dEB[j])
# Sun velocity change
vS0=V[0,S]; vS1=V[-1,S]; print('Sun dv km/s',np.linalg.norm(vS1-vS0)*4.74, 'BH final speed rel Sun', np.linalg.norm(V[-1,B]-V[-1,S])*4.74)
# Earth-Sun distance over time after
for tt in [t[ks]+x for x in [-1,-0.5,-0.1,0,0.1,0.25,0.5,1,2,5,10,20]]:
    i=np.searchsorted(t,tt); 
    if i<len(t): print(f"  t-tS={tt-t[ks]:+.2f}y Earth-Sun {dES[i]:.2f} AU (sunlight {100/dES[i]**2:.1f}%), Earth-BH {dEB[i]:.3f}")
for n in names[2:]:
    i=I[n]; print(n,'Sun',bound(names,m,P[-1],V[-1],i,S),'BH',bound(names,m,P[-1],V[-1],i,B), 'dist Sun %.1f'%np.linalg.norm(P[-1,i]-P[-1,S]))
np.savez('traj.npz',t=t[::12],P=P[::12],names=names,tS=t[ks])
